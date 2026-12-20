#!/usr/bin/env python3
"""Print an edit grid for a verified constant-tempo section. Beat 1 is the anchor.
Example: python3 beat_grid.py --fps 60 --bpm 128 --anchor 0.125 --duration 15 --every 4
"""
import argparse
import csv
import sys
from fractions import Fraction


def grid(fps, bpm, anchor, duration, every):
    if not (0 < fps <= 1000 and 0 < bpm <= 2000 and 0 <= anchor < duration and every > 0):
        raise ValueError("use positive fps, bpm, duration and stride, with 0 <= anchor < duration")
    step = Fraction(60, 1) / bpm * every
    if (duration - anchor) / step > 100000:
        raise ValueError("choose a shorter section or a larger stride")
    previous = None
    for i in range(100001):
        ideal = anchor + step * i
        if ideal >= duration:
            break
        position = ideal * fps + Fraction(1, 2)
        frame = position.numerator // position.denominator
        if frame == previous:
            raise ValueError("multiple markers on one frame, increase --every")
        previous = frame
        actual = frame / fps
        if actual >= duration:
            break
        yield [1 + i * every, f"{float(ideal):.6f}", frame, f"{float(actual):.6f}",
               f"{float((actual - ideal) * 1000):+.3f}"]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("fps", "bpm", "anchor", "duration"):
        cli.add_argument("--" + key, type=Fraction, required=True)
    cli.add_argument("--every", type=int, default=1)
    args = cli.parse_args()
    try:
        markers = list(grid(**vars(args)))
        if not markers:
            raise ValueError("no aligned frames in section")
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(["beat", "ideal_s", "frame_0based", "actual_s", "error_ms"])
        writer.writerows(markers)
    except ValueError as exc:
        cli.error(str(exc))
