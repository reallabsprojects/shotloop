#!/usr/bin/env python3
"""Measure a local clip, propose replay windows or verify and repair an owned export."""
import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile

INPUT = ["-protocol_whitelist", "file", "-format_whitelist", "mov,matroska,webm,avi,mpegts"]
FF = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror", "-n"]


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if p.returncode:
        raise ValueError(f"{cmd[0]} failed: {p.stderr[-450:]}")
    return p


def check(ok, error):
    if not ok:
        raise ValueError(error)


def finite(v):
    try:
        f = float(v)
        return f if math.isfinite(f) else None
    except (ValueError, TypeError):
        return None


def spans(log, key, duration):
    start, times = None, []
    for edge, t in re.findall(key + r"_(start|end):\s*([0-9.]+)", log):
        if edge == "start":
            start = float(t)
        elif start is not None:
            times.append([round(start, 4), round(min(duration, float(t)), 4)])
            start = None
    if start is not None:
        times.append([round(start, 4), round(duration, 4)])
    return times


def candidate_shots(log, dur, fps):
    cuts = [(0., None)]
    for s, t in re.findall(r"scd.score:\s*([\d.]+), lavfi.scd.time:\s*([\d.]+)", log):
        now = float(t)
        if 0 < now < dur and now - cuts[-1][0] > 0.5/fps:
            cuts.append((now, float(s)))
    shots = []
    for (a, score), (b, _) in zip(cuts, cuts[1:] + [(dur, None)]):
        shots.append({"start": a, "end": b, "change_score": score,
                      "inspect": [round(max(0, a-0.18), 4), round(min(dur, a+0.18), 4)],
                      "mid": round((a+b)/2, 4)})
    return shots


def norm_filter(opts):
    target = opts.lufs if opts.lufs is not None else -16
    return f"loudnorm=I={target}:LRA=11:TP=-1.5"


def packet_span(src, index):
    """Estimate stream timing when container metadata omits per-track duration."""
    raw = run(["ffprobe", "-v", "error", *src, "-select_streams", str(index),
               "-show_packets", "-show_entries", "packet=pts_time,duration_time",
               "-of", "json"]).stdout
    packets = json.loads(raw).get("packets", [])
    timed = [(finite(p.get("pts_time")), finite(p.get("duration_time"))) for p in packets]
    if not timed or any(t is None or d is None or d <= 0 for t, d in timed):
        return None, None
    start = min(t for t, _ in timed)
    end = max(t + d for t, d in timed)
    return start, round(end - start, 6)


def inspect(path, opts):
    src = INPUT + ["-i", str(path.resolve(strict=True))]
    probe = json.loads(run(["ffprobe", "-v", "error", *src, "-show_streams", "-show_format", "-of", "json"]).stdout)
    streams = probe["streams"]
    vids = [s for s in streams if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")]
    aud = [s for s in streams if s["codec_type"] == "audio"]
    check(vids, "No moving video stream")
    v = vids[0]
    a = aud[0] if aud else {}
    dur = finite(v.get("duration"))
    vstart = finite(v.get("start_time"))
    if dur is None or dur <= 0:
        start, dur = packet_span(src, v["index"])
        if vstart is None:
            vstart = start
    video_duration_verified = dur is not None and dur > 0
    if not video_duration_verified:
        dur = finite(probe["format"].get("duration"))
    check(dur and dur > 0, "Unknown duration")
    rate = next((r for r in [v.get("avg_frame_rate"), v.get("r_frame_rate")] if r and r not in {"0/0","0/1"}), None)
    check(rate and Fraction(rate) > 0, "Unknown frame rate")
    fps = float(Fraction(rate))
    rotation = sum(float(s.get("rotation", 0)) for s in v.get("side_data_list", [])) % 360
    size = [v["width"], v["height"]]
    if rotation in (90, 270):
        size.reverse()
    vf = ("setpts=PTS-STARTPTS,scale=240:-2,scdet=threshold=" + str(opts.scene) +
          ",blackdetect=d=0.25:pix_th=0.05,freezedetect=n=-55dB:d=0.8,vfrdet")
    cmd = FF + src + ["-map", f"0:{v['index']}", "-vf", vf, "-fps_mode", "passthrough"]
    if aud:
        cmd += ["-map", "0:a:0", "-af", "asetpts=PTS-STARTPTS,silencedetect=n=-45dB:d=0.6," +
                norm_filter(opts) + ":print_format=json"]
    log = run(cmd + ["-f", "null", "-"]).stderr
    frames = re.findall(r"frame=\s*(\d+)", log)
    check(frames and int(frames[-1]) > 0, "Cannot verify decoded frame count")
    count = int(frames[-1])
    vfr = re.findall(r"VFR:\S+ \((\d+)/(\d+)\)", log)
    irregular = any(int(x) > 0 for x, _ in vfr)
    # A millisecond WebM clock has to alternate 33/34 ticks for 30 fps.
    # Only excuse quantization if the complete timeline stays on the ideal grid.
    tick = Fraction(v["time_base"])
    ticks_per_frame = 1 / (Fraction(rate) * tick)
    if irregular and tick > 0 and ticks_per_frame.denominator != 1 and ticks_per_frame > 4:
        raw = run(["ffprobe", "-v", "error", *src, "-select_streams", str(v["index"]),
                   "-show_entries", "frame=best_effort_timestamp", "-of", "csv=p=0"]).stdout
        pts = [int(x) for x in re.findall(r"^(-?\d+)(?:,|$)", raw, re.M)]
        irregular = len(pts) != count or any(abs(t-pts[0]-i*ticks_per_frame) > 1 for i,t in enumerate(pts))
    meter = re.findall(r'\{\s*"input_i".*?\}', log, re.S)
    values = {k: finite(x) for k, x in json.loads(meter[-1]).items()} if meter else {}
    lufs, peak = values.get("input_i"), values.get("input_tp")
    adur = finite(a.get("duration"))
    astart = finite(a.get("start_time"))
    if aud and (adur is None or adur <= 0):
        start, adur = packet_span(src, a["index"])
        if astart is None:
            astart = start
    av = [astart, vstart]
    gap = round(av[0] - av[1], 4) if None not in av else None
    ranges = {name: spans(log, name, dur) for name in ("black", "freeze", "silence")}
    repair, source, flags = [], [], []
    near_repeat_share = None
    if opts.motion:
        filtered = run(FF + src + ["-map", f"0:{v['index']}", "-an", "-vf", "scale=240:-2,mpdecimate",
                                 "-fps_mode", "passthrough", "-f", "null", "-"]).stderr
        retained = re.findall(r"frame=\s*(\d+)", filtered)
        if retained:
            near_repeat_share = round(1 - int(retained[-1])/count, 4)
            if near_repeat_share >= .25:
                flags.append("review_near_duplicates")
        else:
            flags.append("motion_measurement_missing")
    if len(vids) != 1 or len(aud) > 1 or len(streams) > len(vids)+len(aud):
        flags.append("multiple_or_extra_streams")
    if rotation not in (0, 90, 180, 270) or v.get("sample_aspect_ratio") not in (None, "1:1", "N/A"):
        flags.append("geometry_needs_review")
    if v.get("color_transfer") in {"smpte2084", "arib-std-b67"} or "10" in v.get("pix_fmt", "") or "yuva" in v.get("pix_fmt",""):
        flags.append("special_colour_or_alpha")
    if opts.size and size != opts.size:
        repair.append("size")
    if opts.mp4 and (path.suffix.lower() != ".mp4" or "mp4" not in probe["format"]["format_name"]
                     or v.get("codec_name") != "h264" or v.get("pix_fmt") != "yuv420p"
                     or (a and a.get("codec_name") != "aac")):
        repair.append("delivery_format")
    if opts.fps and (abs(fps-float(opts.fps)) > .001 or irregular or not vfr):
        source.append("fps_or_cadence")
    if not video_duration_verified:
        source.append("video_duration_unverified")
    if opts.duration and abs(dur - opts.duration) > .51/fps:
        source.append("runtime")
    if opts.duration and opts.fps and count != round(opts.duration * float(opts.fps)):
        source.append("frame_count")
    if not irregular and abs(count - fps*dur) > 1:
        flags.append("timing_discrepancy")
    if opts.sound == "silent" and aud:
        source.append("unexpected_audio")
    if (opts.sound == "required" or opts.lufs is not None) and not aud:
        source.append("missing_audio")
    if aud:
        if adur is None or adur <= 0:
            source.append("audio_duration_unverified")
        elif abs(adur-dur) > max(.08, 2/fps):
            source.append("audio_length")
        if gap is not None and abs(gap) > max(.05, 1/fps):
            source.append("audio_start_offset")
        if lufs is None or peak is None:
            flags.append("silence_or_unmetered_mix")
            if opts.lufs is not None or opts.sound == "required":
                source.append("check_original_mix")
        elif opts.lufs is not None and (abs(lufs-opts.lufs) > 1 or peak > -1):
            repair.append("mix_level")
        if peak is not None and peak >= 0:
            flags.append("peak_risk_check_original")
    flags += [f"review_{key}" for key, entries in ranges.items() if entries]
    details = {"size": size, "fps": rate, "irregular_frame_times": irregular if vfr else None,
               "seconds": dur, "decoded_frames": count, "near_repeat_share": near_repeat_share, "audio_tracks": len(aud), "audio_seconds": adur,
               "audio_offset_s": gap, "integrated_lufs": lufs, "true_peak_dbtp": peak,
               "candidate_shots_s": candidate_shots(log, dur, fps), "review_intervals_s": ranges,
               "repairable": repair, "requires_source_review": source, "flags": flags,
               "contract_met": not (source or repair), "human_or_visual_review_required": True}
    return details, values


def repair(path, opts, before, meter):
    dst = opts.fix.absolute()
    check(dst.suffix.lower() == ".mp4" and not dst.exists(), "Use a new MP4 destination")
    check(not before["requires_source_review"], "Fix the indicated source problem before re-export")
    check(not {"multiple_or_extra_streams", "geometry_needs_review", "special_colour_or_alpha"}.intersection(before["flags"]),
          "Handle extra streams, colour or aspect ratio in the project editor")
    changes = before["repairable"]
    cmd = FF + INPUT + ["-i", str(path.resolve()), "-map", "0:v:0", "-map", "0:a:0?"]
    if "size" in changes:
        w, h = opts.size
        cmd += ["-vf", f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                       f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1"]
    if "size" in changes or "delivery_format" in changes:
        cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-fps_mode", "passthrough"]
    else:
        cmd += ["-c:v", "copy"]
    if "mix_level" in changes:
        keys = ["input_i", "input_lra", "input_tp", "input_thresh", "target_offset"]
        check(all(meter.get(k) is not None for k in keys), "No reliable first-pass loudness measurements")
        af = (norm_filter(opts) + ":linear=true:measured_I={input_i}:measured_LRA={input_lra}:"
              "measured_TP={input_tp}:measured_thresh={input_thresh}:offset={target_offset}").format(**meter)
        cmd += ["-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k"]
    elif "delivery_format" in changes and before["audio_tracks"]:
        cmd += ["-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-c:a", "copy"]
    with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
        edited = Path(tmp) / "checked.mp4"
        run(cmd + ["-movflags", "+faststart", str(edited)])
        after, _ = inspect(edited, opts)
        check(after["contract_met"], f"Recheck failed: {after['requires_source_review'] + after['repairable']}")
        check(before["decoded_frames"] == after["decoded_frames"] and
              before["audio_tracks"] == after["audio_tracks"] and
              abs(before["seconds"] - after["seconds"]) < .51 / float(Fraction(before["fps"])),
              "Timing or tracks changed during repair")
        import shutil
        with edited.open("rb") as src, dst.open("xb") as output:
            try:
                shutil.copyfileobj(src, output)
                output.flush()
            except OSError:
                output.close()
                dst.unlink(missing_ok=True)
                raise
    return after


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("--scene", type=float, default=8, help="Change sensitivity threshold, 0-100")
    cli.add_argument("--size", help="Target display width x height")
    cli.add_argument("--fps", type=Fraction)
    cli.add_argument("--duration", type=float)
    cli.add_argument("--sound", choices=["any", "required", "silent"], default="any")
    cli.add_argument("--lufs", type=float, help="Optional integrated loudness brief")
    cli.add_argument("--motion", action="store_true", help="Estimate near-repeated frames in motion shots")
    cli.add_argument("--mp4", action="store_true", help="Check H.264 / yuv420p / AAC delivery")
    cli.add_argument("--fix", type=Path, help="Save a new verified MP4 if safe and needed")
    a = cli.parse_args()
    if a.size:
        a.size = [int(i) for i in a.size.lower().split("x")]
        check(len(a.size) == 2 and all(0 < i <= 16384 and i % 2 == 0 for i in a.size), "Use even dimensions")
    check(0 < a.scene <= 100 and (a.duration is None or finite(a.duration) and a.duration > 0)
          and (a.fps is None or 0 < a.fps <= 1000), "Invalid target or sensitivity")
    check(a.lufs is None or (-50 <= a.lufs <= -6 and a.sound != "silent"), "Invalid loudness target")
    a.mp4 = a.mp4 or bool(a.fix)
    before, meter = inspect(a.input, a)
    report = {"before": before}
    if a.fix and not before["contract_met"]:
        try:
            report["after"] = repair(a.input, a, before, meter)
            report["new_file"] = str(a.fix)
        except (OSError, ValueError) as err:
            report["blocked"] = str(err)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report.get("after", before)["contract_met"]:
        sys.exit(2)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ZeroDivisionError, KeyError) as err:
        sys.exit(f"Screening error: {err}")
