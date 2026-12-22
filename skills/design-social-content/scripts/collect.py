#!/usr/bin/env python3
"""Collect traceable post counters. Use a new private output directory each time."""
import argparse
import csv
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import compare
from sources import FIELDS, discover, extract, need, pull, strict_json

EXTRA = {"comments", "stars", "forks", "subscribers"}
METRICS = compare.RAW | EXTRA
LABELS = set(compare.REQUIRED)


def utc(s):
    try:
        t = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("Check date format") from None
    need(t.tzinfo is not None, "Use a timestamp with UTC offset")
    need(t <= datetime.now(timezone.utc), "A capture date cannot be in the future")
    return t.astimezone(timezone.utc).isoformat()


def label(x):
    need(isinstance(x, (str, int)) and not isinstance(x, bool), "Invalid identifier")
    t = str(x).strip()
    need(t and len(t) <= 160 and not re.search(r"[\x00-\x1f]|://|@|[?&#=]", t)
         and not t.startswith(("+","-","\ufeff")), "Use a plain alias, not a URL, formula or account address")
    return t


def metric(key, raw):
    need(key in METRICS, "Unsupported metric")
    if raw is None:
        return None
    v = compare.parse_metric(key, str(raw))
    if v is not None:
        need(key not in EXTRA or v == int(v), "Use exact counts")
        return int(v) if v == int(v) else str(v)


def rows(path, mapping=None, text=None):
    if text is None:
        text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".json":
        objects = strict_json(text, parse_float=Decimal)
        need(isinstance(objects,list), "Use a JSON array, or replay a supported API response")
    else:
        first = text.splitlines()[0] if text else ""
        reader = csv.DictReader(io.StringIO(text), delimiter=max(",;\t", key=first.count), strict=True)
        keys = reader.fieldnames or []
        need(keys and len(set(keys)) == len(keys) and all(keys), "Invalid or duplicate header")
        objects = list(reader)
        need(all(None not in row.values() for row in objects), "Wrong number of CSV columns; leave an explicit empty field for missing data")
    need(objects and all(isinstance(r, dict) and None not in r for r in objects), "Empty or malformed export")
    names = mapping if mapping is not None else {k:k for k in objects[0]}
    need(isinstance(names,dict) and set(names) <= METRICS | LABELS and "post_id" in names and
         set(names).intersection(METRICS) and len(set(names.values())) == len(names), "Check canonical column map")
    for n, r in enumerate(objects,1):
        need(set(names.values()) <= set(r), f"Missing export column in record {n}")
        if mapping is None:
            need(set(r) == set(names), "Inconsistent columns. Supply a map.")
        values = {k:r[v] for k,v in names.items()}
        ident = values.pop("post_id")
        yield ident, {k:v for k,v in values.items() if k in METRICS}, {k:label(v) for k,v in values.items() if k in LABELS}


def build(a):
    context = {}
    if a.mode in ("import","replay"):
        stamp = utc(a.as_of)
        source_bytes = a.file.read_bytes()
        context["input_sha256"] = hashlib.sha256(source_bytes).hexdigest()
        text = source_bytes.decode("utf-8-sig")
        context["source_label"] = label(a.source)
        if a.mode == "replay":
            data = list(extract(a.provider, strict_json(text, parse_float=Decimal), a.media_id))
            origin = "captured_response"
        else:
            mapping = strict_json(a.map.read_text(encoding="utf-8-sig")) if a.map else None
            if mapping:
                context["columns"] = {k:label(v) for k,v in mapping.items()}
            data = list(rows(a.file,mapping,text))
            origin = a.origin
    else:
        if a.mode == "search":
            since = utc(a.since).replace("+00:00","Z") if a.since else None
            ids, data = discover(a.query,a.region,a.limit,since)
            context.update({"region":a.region,"query":a.query,"since":since,"order":"relevance","limit":a.limit})
        else:
            ids = a.ids
            data = pull(a.provider, ids, a.metrics)
        context["unavailable_ids"] = sorted(set(ids)-{k for k,_,_ in data}) if a.provider!="github" else []
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        origin = "api"
    provider = label(a.provider)
    meta = {"provider":provider,"origin":origin,"observed_at":stamp,"details":context}
    seen, result = set(), []
    for key, raw, detail in data:
        if provider.casefold()=="youtube" and isinstance(key,str) and re.fullmatch(r"[a-zA-Z0-9_-]{11}",key):
            pid = key
        else:
            pid = label(key)
        vals = {k:metric(k,v) for k,v in raw.items()}
        vals = {k:v for k,v in vals.items() if v is not None}
        need(vals, "No usable metric in a row. Do not infer hidden or missing counts.")
        if a.mode=="import":
            detail.setdefault("platform",provider)
            need(detail["platform"].casefold()==provider.casefold(), "Use one platform per import")
        unique = (detail.get("account"),pid,detail.get("window"))
        need(unique not in seen, "Duplicate observation. Separate windows or deduplicate.")
        seen.add(unique)
        result.append({"post_id":pid,"metrics":vals,"context":detail})
    need(result, "No usable records. Check access, identifiers and selected fields.")
    if provider.lower() == "youtube":
        for obs in result:
            if re.fullmatch(r"[a-zA-Z0-9_-]{11}", obs["post_id"]):
                obs["context"]["url"] = "https://www.youtube.com/watch?v="+obs["post_id"]
    fields = sorted({k for r in result for k in r["metrics"]})
    for obs in result:
        obs["absent_in_row"] = [k for k in fields if k not in obs["metrics"]]
    return {"schema":1, "source":meta, "observations":result}


def write_csv(path, columns, data):
    with path.open("x", encoding="utf-8-sig", newline="") as out:
        writer=csv.DictWriter(out,fieldnames=columns,extrasaction="ignore")
        writer.writeheader()
        for row in data:
            # Spreadsheet formula escaping for public IDs beginning with a minus.
            writer.writerow({k:("'"+v if isinstance(v,str) and v.startswith(("=","+","-","@")) else v)
                             for k,v in row.items()})


def write(doc,dest):
    need(not dest.exists(), "Use a new private output directory")
    obs = doc["observations"]
    source = doc["source"]
    measures = sorted({k for r in obs for k in r["metrics"]})
    tags = [k for k in compare.REQUIRED if k!="post_id" and any(k in r["context"] for r in obs)]
    flat = [{"provider":source["provider"], "origin":source["origin"],"observed_at":source["observed_at"],
             "post_id":r["post_id"],**r["metrics"],**{k:r["context"].get(k,"") for k in tags}} for r in obs]
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        tmp = Path(temp)/"report"
        tmp.mkdir(mode=0o700)
        write_csv(tmp/"counters.csv",["provider","origin","observed_at","post_id"]+tags+measures,flat)
        ready = (source["origin"] in {"export","connector","fixture"} and
                 all(all(r.get(k) for k in compare.REQUIRED) and set(r).intersection(compare.RAW-{"duration_s"})
                     for r in flat))
        if ready:
            columns = compare.REQUIRED + sorted(compare.RAW.intersection(measures))
            write_csv(tmp/"matched.csv",columns,flat)
            with (tmp/"matched.csv").open(newline="",encoding="utf-8-sig") as src:
                summary = compare.summarize(compare.read_posts(src))
            (tmp/"comparison.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2,default=compare.to_json),encoding="utf-8")
        (tmp/"evidence.json").write_text(json.dumps(doc,ensure_ascii=False,indent=2,allow_nan=False),encoding="utf-8")
        tmp.rename(dest)
    return {"observations":len(obs),"origin":source["origin"],"metrics":measures,"matched":ready,
            "unavailable_ids":source["details"].get("unavailable_ids",[]),"folder":str(dest)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode",required=True)
    for name in ("import","replay","pull","search"):
        p=modes.add_parser(name)
        p.add_argument("--out",required=True,type=Path)
        if name!="search":
            p.add_argument("provider",choices=list(FIELDS) if name!="import" else None)
        if name in ("import","replay"):
            p.add_argument("file",type=Path)
            p.add_argument("--as-of",required=True,help="Observation or indexed retrieval time with offset")
            p.add_argument("--source",required=True,help="Short non-secret source label")
        if name=="import":
            p.add_argument("--origin",choices=["export","connector","public_index","fixture"],required=True)
            p.add_argument("--map",type=Path,help="JSON: canonical name to source column")
        elif name=="replay":
            p.add_argument("--media-id",help="Required for Instagram")
        elif name=="pull":
            p.add_argument("ids",nargs="+")
            p.add_argument("--metrics",help="Optional Instagram metric names, comma separated")
        else:
            p.set_defaults(provider="youtube")
            p.add_argument("query")
            p.add_argument("--region",required=True)
            p.add_argument("--limit",type=int,default=10)
            p.add_argument("--since",help="ISO 8601 lower bound with UTC offset")
    args = parser.parse_args()
    need(not args.out.exists() and args.out.parent.is_dir(), "Use a new directory under an existing private parent")
    print(json.dumps(write(build(args),args.out),ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except json.JSONDecodeError:
        sys.exit("Invalid JSON. Check the input locally.")
    except (KeyError, TypeError, IndexError, AttributeError):
        sys.exit("Unexpected response structure. Check input schema, scopes and fields.")
    except (ValueError, OSError, csv.Error, OverflowError) as error:
        sys.exit(f"Collection stopped: {error}")
