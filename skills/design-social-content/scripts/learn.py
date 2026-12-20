#!/usr/bin/env python3
"""Compare matched posts, store bounded, revisable observations and recall by cohort."""
import argparse
import csv
from datetime import datetime
import json
import math
from statistics import median
import sys
import brand
from brand import require, string
from compare import KEYS, RAW, RATES, read_posts, to_json


def validate_match(spec):
    require(set(spec) == set(KEYS) and all(string(v) for v in spec.values()), "Provide exact matching fields")
    return tuple(spec[k] for k in KEYS)


def validate_policy(plan):
    required = ("test", "change", "evidence", "as_of", "brand", "data")
    require(all(string(plan.get(k)) for k in required), "Missing test, change, provenance, date, data or brand")
    require(plan["data"] in ("measured", "example"), "Specify measured or example")
    require(datetime.fromisoformat(plan["as_of"].replace("Z","+00:00")).tzinfo, "Date requires timezone")
    require(plan["primary"] != plan["guard"], "Choose a separate guardrail")
    for k in ("primary", "guard"):
        require(plan[k] in (RAW | set(RATES)) - {"duration_s"}, "Check metric name")
        require(plan[k + "_direction"] in ("higher", "lower"), "Specify direction of improvement")
    for k in ("min_gain", "max_loss"):
        v = plan[k]
        require(type(v) in (float, int) and math.isfinite(v) and v >= 0, "Use finite non-negative thresholds")
    require(plan["min_gain"] > 0, "Choose a positive meaningful gain")
    floor = plan["min_exposure"]
    require(isinstance(floor, dict) and floor and all(k in {"reach", "views", "eligible_starts", "impressions",
            "engaged_views", "clicks"} and type(v) is int and v > 0 for k,v in floor.items()),
            "Specify minimum relevant denominators per post")
    for k in ("primary", "guard"):
        if plan[k] in RATES:
            require(RATES[plan[k]][1] in floor, "Set a floor for each rate denominator")
    return {k: plan[k] for k in ("change", "match", "primary", "guard", "primary_direction",
                                   "guard_direction", "min_gain", "max_loss", "min_exposure")}


def analysis(groups, plan, db):
    ident = validate_match(plan["match"])
    policy = validate_policy(plan)
    require(ident in groups, "No exact cohort in this export")
    history = db["experiments"].get(plan["test"], [])
    past = history[-1] if history else None
    if past:
        require(past["policy"] == policy, "A new condition needs a distinct test ID")
        require(datetime.fromisoformat(plan["as_of"].replace("Z","+00:00")) >=
                datetime.fromisoformat(past["as_of"].replace("Z","+00:00")), "Out-of-order update")
    p, g = (plan[k] for k in ("primary", "guard"))
    # Carry only anonymized, matched rows and the required measurements between runs.
    fields = sorted(set([p,g] + list(plan["min_exposure"])))
    pool = dict(past["posts"]) if past else {}
    for pid, role, values, issues in groups[ident]:
        entry = {"role": role, "values": {k: float(values[k]) for k in fields if k in values}}
        if pid in pool:
            prior = pool[pid]
            require(prior["role"] == role, "Same post cannot change roles")
            require(all(entry["values"].get(k, v) == v for k,v in prior["values"].items()),
                    "Conflicting observation. Check time windows or supersede this test explicitly.")
            entry["values"] = {**prior["values"], **entry["values"]}
        elif past and role == "baseline":
            raise ValueError("Keep the registered control set fixed across repetitions")
        pool[pid] = entry
    controls, targets, excluded = [], [], []
    for pid, row in pool.items():
        vals = row["values"]
        if p not in vals or g not in vals or any(vals.get(k, 0) < v for k, v in plan["min_exposure"].items()):
            excluded.append(pid)
            continue
        if row["role"] == "baseline":
            controls.append(vals)
        else:
            targets.append((pid, vals))
    require(any(x["role"] == "baseline" for x in pool.values()), "Include the matched control set")
    require(any(x["role"] == "target" for x in pool.values()), "Include target observations")
    outcomes = []
    baseline = {k: median(v[k] for v in controls) for k in (p,g)} if controls else {}
    if controls:
        for pid, values in targets:
            gain = round((values[p]-baseline[p]) * (1 if plan["primary_direction"]=="higher" else -1), 9)
            loss = round((baseline[g]-values[g]) * (1 if plan["guard_direction"]=="higher" else -1), 9)
            outcomes.append({"post": pid, "primary_gain":gain, "guardrail_loss":loss,
                             "benefit": gain >= plan["min_gain"], "harm": loss > plan["max_loss"]})
    if len(controls) < 3 or not outcomes:
        verdict = "insufficient"
    elif any(x["harm"] for x in outcomes):
        verdict = "hold_guardrail"
    elif len(outcomes) < 2:
        verdict = "repeat"
    elif all(x["benefit"] for x in outcomes) and not excluded:
        verdict = "retain_for_similar_content"
    elif all(x["primary_gain"] <= -plan["min_gain"] for x in outcomes):
        verdict = "revise"
    else:
        verdict = "inconclusive"
    return {"policy":policy, "evidence":plan["evidence"], "as_of":plan["as_of"], "baseline":baseline,
            "controls":len(controls), "evaluated":len(outcomes), "excluded_ids":excluded,
            "outcomes":outcomes, "verdict":verdict, "posts":pool}


def recall(db, match):
    validate_match(match)
    items = []
    for key, history in db["experiments"].items():
        row = history[-1]
        if row["policy"]["match"] == match:
            items.append({"test":key, **{k:v for k,v in row.items() if k != "posts"}})
    return sorted(items, key=lambda x:datetime.fromisoformat(x["as_of"].replace("Z","+00:00")), reverse=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="action",required=True)
    m = modes.add_parser("measure")
    m.add_argument("csv")
    m.add_argument("plan")
    m.add_argument("--base")
    m.add_argument("--out")
    c = modes.add_parser("recall")
    c.add_argument("base")
    c.add_argument("plan")
    a = parser.parse_args()
    plan = brand.read(a.plan)
    db = brand.state_for(a.base, plan["brand"])
    if a.action == "recall":
        result = recall(db, plan["match"])
    else:
        with open(a.csv, encoding="utf-8-sig", newline="") as src:
            groups = read_posts(src)
        if plan.get("data") != "measured":
            require(not (a.base or a.out), "Do not mix examples with project memory")
        row = analysis(groups, plan, db)
        result = {"data":plan["data"], "test":plan["test"], "other_groups_omitted":len(groups)-1,
                  **{k:v for k,v in row.items() if k!="posts"}}
        if a.out:
            history = db["experiments"].setdefault(plan["test"], [])
            if not history or history[-1]["posts"] != row["posts"]:
                history.append(row)
                brand.save(db, a.out)
                result["change"] = "new_revision"
            else:
                result["change"] = "unchanged_no_file"
    print(json.dumps(result,ensure_ascii=False,indent=2,default=to_json,allow_nan=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, csv.Error, OverflowError) as err:
        sys.exit(f"Input error: {err}")
