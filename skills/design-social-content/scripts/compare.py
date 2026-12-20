#!/usr/bin/env python3
"""Compare normalized post metrics with medians of explicit, matched baselines.
See references/measurement.md. Standard library only, input is never executed.
"""
import argparse
import csv
import json
import re
import sys
import unicodedata
from collections import defaultdict
from decimal import Decimal
from statistics import median

KEYS = "account platform surface distribution window cohort".split()
REQUIRED = KEYS + ["post_id", "role"]
COUNTS = set("views engaged_views reach impressions shares sends saves likes forwards replies "
             "clicks conversions follows nonfollower_reach completions eligible_starts".split())
PCT = {"stayed_pct", "avg_viewed_pct", "ctr_pct", "completion_pct", "hold_pct"}
TIMES = {"duration_s", "avg_watch_s"}
RAW = COUNTS | PCT | TIMES
RATES = {
    **{f"{n}_per_1k_reach": (n, "reach", 1000)
       for n in ("sends", "shares", "saves", "likes", "replies", "clicks", "follows")},
    "forwards_per_1k_views": ("forwards", "views", 1000),
    "shares_per_1k_views": ("shares", "views", 1000),
    "replies_per_1k_impressions": ("replies", "impressions", 1000),
    "clicks_per_1k_impressions": ("clicks", "impressions", 1000),
    "conversions_per_100_clicks": ("conversions", "clicks", 100),
    "nonfollower_reach_pct": ("nonfollower_reach", "reach", 100),
    "completed_per_100_starts": ("completions", "eligible_starts", 100),
}
MISSING = {"", "-", "—", "–", "na", "n/a", "null", "none", "نامعلوم"}
TRANSLATE = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫٬٪", "01234567890123456789.,%")


def parse_metric(key, raw):
    item = unicodedata.normalize("NFKC", raw).strip().lower().translate(TRANSLATE)
    if item in MISSING:
        return None
    if key in PCT:
        item = item.removesuffix("%").strip()
    if not re.fullmatch(r"(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?", item):
        raise ValueError(f"{key} requires a nonnegative decimal with dot separator")
    value = Decimal(item.replace(",", ""))
    if value > 10**18:
        raise ValueError(f"{key} value out of range")
    if key in COUNTS and value != int(value):
        raise ValueError(f"{key} must be a count")
    if key in PCT - {"avg_viewed_pct"} and value > 100:
        raise ValueError(f"{key} exceeds 100")
    if key == "duration_s" and not value:
        raise ValueError("use a blank for unknown duration_s")
    return value


def enrich(row, keys):
    result = {}
    warnings = []
    for key in keys:
        v = parse_metric(key, row[key])
        if v is not None:
            result[key] = v
    for name, (num, den, scale) in RATES.items():
        if num not in result or den not in result:
            continue
        if not result[den]:
            warnings.append(name + " omitted (zero denominator)")
        elif num in ("nonfollower_reach", "completions") and result[num] > result[den]:
            warnings.append(name + " omitted (inconsistent populations)")
        else:
            result[name] = result[num] * scale / result[den]
    if not any(k != "duration_s" for k in result):
        warnings.append("no measured outcomes")
    return result, warnings


def read_posts(stream):
    first = stream.readline()
    stream.seek(0)
    delim = max(",\t;", key=first.count)
    reader = csv.DictReader(stream, delimiter=delim, strict=True)
    names = [h.strip().lower() for h in reader.fieldnames or []]
    if not names or "" in names or len(set(names)) != len(names):
        raise ValueError("empty or duplicate header")
    reader.fieldnames = names
    missing = set(REQUIRED) - set(names)
    unknown = set(names) - set(REQUIRED) - RAW
    if missing or unknown or not RAW.intersection(names):
        raise ValueError(f"map input headers first. Missing {sorted(missing)}, unknown {sorted(unknown)}. Include metrics.")
    groups = defaultdict(list)
    seen = set()
    for row in reader:
        n = reader.line_num
        if None in row or None in row.values():
            raise ValueError(f"row {n} has the wrong number of columns")
        row = {k: v.strip() for k, v in row.items()}
        if any(not row[k] for k in REQUIRED) or row["role"] not in ("baseline", "target"):
            raise ValueError(f"row {n} needs all identifiers and role baseline or target")
        ident = tuple(row[k] for k in KEYS)
        pid = row["post_id"]
        if (ident, pid) in seen:
            raise ValueError(f"duplicate post within a group on row {n}")
        seen.add((ident, pid))
        try:
            values, issues = enrich(row, sorted(RAW.intersection(names)))
        except ValueError as exc:
            raise ValueError(f"row {n} {exc}") from exc
        groups[ident].append((pid, row["role"], values, issues))
    if not groups:
        raise ValueError("no records")
    return groups


def summarize(groups):
    output = []
    for ident, rows in groups.items():
        base = [data for _, role, data, _ in rows if role == "baseline"]
        targets = [(pid, data) for pid, role, data, _ in rows if role == "target"]
        notes = [f"{pid} - {w}" for pid, _, _, warnings in rows for w in warnings]
        if not base:
            notes.append("no matched baseline")
        if not targets:
            notes.append("baseline only")
        stats = {}
        for k in sorted({k for d in base for k in d}):
            vals = [d[k] for d in base if k in d]
            stats[k] = {"n": len(vals), "median": median(vals), "min": min(vals), "max": max(vals)}
        comparisons = []
        for pid, data in targets:
            differences = {k: v - stats[k]["median"] for k, v in data.items() if k in stats}
            comparisons.append({"post_id": pid, "values": data, "delta_in_same_units": differences})
        output.append({"match": dict(zip(KEYS, ident)), "baseline_posts": len(base),
                       "baseline": stats, "targets": comparisons, "notes": notes})
    return output


def to_json(x):
    if isinstance(x, Decimal):
        return int(x) if x == int(x) else float(format(x, ".10g"))
    raise TypeError(type(x).__name__)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("csv_file")
    args = cli.parse_args()
    try:
        with open(args.csv_file, newline="", encoding="utf-8-sig") as src:
            result = summarize(read_posts(src))
        print(json.dumps(result, ensure_ascii=False, indent=2, default=to_json))
    except (OSError, ValueError, csv.Error) as err:
        sys.exit(f"Input error - {err}")
