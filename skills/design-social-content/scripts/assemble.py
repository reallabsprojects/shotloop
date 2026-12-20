#!/usr/bin/env python3
"""Cut approved local footage to a JSON shot list. See references/viral.md."""
import argparse
import json
import math
import shutil
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(n, what):
    require(type(n) is int and n > 0, f"{what} must be a positive integer")
    return n


def local_input(base, src):
    require(isinstance(src, str) and src and "://" not in src, "Expected a local media path")
    path = (base / src).resolve(strict=True)
    require(path.is_file() and path.suffix.lower() in
            {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg"},
            f"Unsupported input: {src}")
    return ["-protocol_whitelist", "file", "-format_whitelist",
            "mov,matroska,webm,wav,mp3,aac,flac,ogg", "-i", str(path)]


def assemble(manifest, output, folder):
    data = json.loads(manifest.read_text(encoding="utf-8-sig"))
    require(isinstance(data, dict) and not set(data) - {"width", "height", "fps", "audio", "silent", "clips"},
            "Check manifest fields")
    w, h, fps = (number(data.get(k), k) for k in ("width", "height", "fps"))
    require(w % 2 == h % 2 == 0, "Use even dimensions")
    clips = data.get("clips")
    require(isinstance(clips, list) and clips, "Supply at least one clip")
    audio = "audio" in data
    require((audio and "silent" not in data) or (not audio and data.get("silent") is True),
            "Provide a finished audio mix or explicitly set silent to true")
    args = ["ffmpeg", "-nostdin", "-v", "error", "-n", "-filter_complex_threads", "2"]
    filters, total = [], 0
    for i, shot in enumerate(clips):
        label = f"clip {i+1}"
        require(isinstance(shot, dict) and not set(shot) - {"src", "start", "frames", "fit", "caption"},
                f"Check fields in {label}")
        count = number(shot.get("frames"), f"{label} frames")
        start = shot.get("start", 0)
        require(type(start) in (float, int) and math.isfinite(start) and start >= 0, f"Bad start in {label}")
        fit = shot.get("fit", "contain")
        require(fit in ("contain", "cover"), f"Bad fit in {label}")
        offset = math.floor(start * fps + 0.5)
        args += local_input(manifest.parent, shot.get("src"))
        size = (f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2") if fit == "contain" else (
                f"scale={w}:{h}:force_original_aspect_ratio=increase:force_divisible_by=2,crop={w}:{h}")
        stage = (f"[{i}:v:0]setpts=PTS-STARTPTS,fps={fps},"
                 f"trim=start_frame={offset}:end_frame={offset+count},setpts=PTS-STARTPTS,"
                 f"scale=trunc(iw*sar/2+0.5)*2:ih,setsar=1,{size},setsar=1,format=yuv420p")
        caption = shot.get("caption", "")
        require(isinstance(caption, str) and len(caption.splitlines()) <= 1 and "\0" not in caption,
                f"Use a short single-line caption in {label}")
        if caption.strip():
            (folder / f"text{i}.txt").write_text(caption, encoding="utf-8")
            font = max(12, round(min(w, h) * .056))
            stage += (f",drawtext=textfile=text{i}.txt:expansion=none:text_shaping=1:font='DejaVu Sans':"
                      f"fontsize={font}:fontcolor=white:x=(w-text_w)/2:y=h*0.72-text_h/2:"
                      f"box=1:boxcolor=black@0.74:boxborderw={max(4, font//3)}")
        filters.append(stage + f"[v{i}]")
        total += count
    length = total / fps
    n = len(clips)
    filters.append("".join(f"[v{i}]" for i in range(n)) +
                   f"concat=n={n}:v=1:a=0,settb=expr=1/{fps},setpts=N[out]")
    if audio:
        args += local_input(manifest.parent, data["audio"])
        filters.append(f"[{n}:a:0]asetpts=PTS-STARTPTS,atrim=duration={length:.9f}[mix]")
    args += ["-filter_complex", ";".join(filters), "-map", "[out]", "-r", str(fps),
             "-fps_mode", "cfr", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17"]
    if audio:
        args += ["-map", "[mix]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    rendered = folder / "render.mp4"
    subprocess.run(args + ["-movflags", "+faststart", str(rendered)], cwd=folder, check=True)
    raw = subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-show_entries",
                                   "stream=codec_type,width,height,nb_read_frames,duration", "-of", "json",
                                   str(rendered)])
    streams = {s["codec_type"]: s for s in json.loads(raw)["streams"]}
    v = streams.get("video", {})
    require((v.get("width"), v.get("height")) == (w, h) and int(v.get("nb_read_frames", 0)) == total
            and abs(float(v.get("duration", -1)) - length) < 0.51/fps,
            f"Expected {total} frames. Check shot lengths, dimensions and source offsets.")
    require(("audio" in streams) == audio and
            (not audio or abs(float(streams["audio"].get("duration", -1)) - length) < 0.05),
            "Finished audio must cover the entire edit")
    with rendered.open("rb") as src, output.open("xb") as dst:
        try:
            shutil.copyfileobj(src, dst)
            dst.flush()
        except OSError:
            dst.close()
            output.unlink(missing_ok=True)
            raise
    print(json.dumps({"file": str(output), "frames": total, "seconds": length,
                      "fps": fps, "width": w, "height": h, "audio": audio}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    opts = parser.parse_args()
    try:
        dest = opts.output.absolute()
        require(dest.suffix.lower() == ".mp4" and not dest.exists(), "Use a new MP4 output path")
        with TemporaryDirectory(dir=dest.parent) as tmp:
            assemble(opts.manifest.resolve(strict=True), dest, Path(tmp))
    except subprocess.CalledProcessError as err:
        parser.exit(1, f"{err.cmd[0]} failed. Check the media and the diagnostic above.\n")
    except (OSError, ValueError, OverflowError) as err:
        parser.exit(1, f"Cannot assemble edit: {err}\n")
