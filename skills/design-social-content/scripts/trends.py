#!/usr/bin/env python3
"""Measure dated trend candidates from like-for-like snapshots, one vote per creator."""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from statistics import median
import sys
from urllib.parse import urlsplit

GROUP = ["topic", "platform", "surface", "market", "cohort", "metric"]
CUMULATIVE = {"views", "uses"}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def stamp(raw):
    dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    require(dt.tzinfo is not None, "Include timezone offsets")
    return dt.astimezone(timezone.utc)


def number(n):
    return type(n) in (float, int) and math.isfinite(n) and n >= 0


def score(doc):
    now = stamp(doc["as_of"])
    age = doc["max_age_h"]
    require(number(age) and age > 0 and doc["series"], "Need a freshness policy and observations")
    seen, pages, groups, skipped = set(), set(), defaultdict(list), []
    for row in doc["series"]:
        require(all(isinstance(row[k], str) and row[k].strip() for k in GROUP + ["id","creator","source"]),
                "Missing series identity")
        key = tuple(row[k].strip() for k in GROUP)
        kind = key[-1]
        require(kind in CUMULATIVE | {"index", "period_count"}, "Unknown signal")
        ident = (key[0], key[1], key[2], key[3], kind, row["id"])
        url = urlsplit(row["source"])
        source = (ident[:-1], url.netloc.lower(), url.path.rstrip("/"), url.query)
        require(ident not in seen and source not in pages, "Deduplicate IDs and original source URLs")
        seen.add(ident)
        pages.add(source)
        points = sorted((stamp(t), n) for t, n in row["points"])
        check = {"id": row["id"], "creator": row["creator"], "source": row["source"], "topic": key[0]}
        require(points and len(set(t for t, _ in points)) == len(points), "Need unique times")
        require(all(t <= now and number(n) and (n <= 100 if kind == "index" else int(n) == n)
                    for t, n in points), "Future observation or invalid value")
        points = points[-3:]
        if (now - points[-1][0]).total_seconds() > age * 3600:
            skipped.append(dict(check, reason="stale"))
            continue
        if len(points) < 3:
            skipped.append(dict(check, reason="need_three_points"))
            continue
        step = [(b[0]-a[0]).total_seconds()/3600 for a,b in zip(points,points[1:])]
        if abs(step[0]-step[1]) > 1e-6:
            skipped.append(dict(check, reason="unequal_intervals"))
            continue
        vals = [p[1] for p in points]
        if kind in CUMULATIVE:
            if vals != sorted(vals):
                skipped.append(dict(check, reason="counter_reset_or_revision"))
                continue
            earlier, later = [(b-a)/step[0] for a,b in zip(vals, vals[1:])]
            direction = later - earlier
        else:
            earlier, later = vals[-2:]
            direction = 1 if vals[0] < earlier < later else -1 if vals[0] > earlier > later else 0
        dates = tuple(t.isoformat() for t, _ in points)
        groups[key, dates].append(dict(check, values=vals, earlier=earlier, later=later,
                                      vote=(direction > 0) - (direction < 0)))
    results = []
    for (key, dates), evidence in groups.items():
        by_creator = defaultdict(list)
        for item in evidence:
            by_creator[item["creator"]].append(item["vote"])
        votes = [median(v) for v in by_creator.values()]
        up, down = sum(v > 0 for v in votes), sum(v < 0 for v in votes)
        if up >= 2 and up > len(votes)/2:
            verdict = "accelerating_sample" if key[-1] in CUMULATIVE else "rising_sample"
        elif down >= 2 and down > len(votes)/2:
            verdict = "slowing_sample" if key[-1] in CUMULATIVE else "falling_sample"
        elif len(votes) < 2:
            verdict = "one_source_watch" if up else "one_source_no_confirmed_rise"
        else:
            verdict = "mixed_or_flat"
        results.append({**dict(zip(GROUP,key)), "timestamps_utc": dates, "creators": len(votes),
                        "up": up, "down": down, "status": verdict,
                        "units": key[-1] + ("/hour" if key[-1] in CUMULATIVE else ""),
                        "observations": evidence})
    return {"groups": results, "excluded": skipped}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("snapshot", type=Path)
    try:
        data = json.loads(cli.parse_args().snapshot.read_text(encoding="utf-8-sig"))
        print(json.dumps(score(data), ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, KeyError, TypeError, ValueError, AttributeError, OverflowError) as err:
        sys.exit(f"Input error: {err}")
