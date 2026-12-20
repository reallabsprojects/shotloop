#!/usr/bin/env python3
"""Versioned project memory. Project JSON stays outside the skill. Python 3.9+."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def string(s):
    return isinstance(s, str) and bool(s.strip())


def read(path):
    item = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    require(isinstance(item, dict) and string(item.get("brand")), "Specify a brand key")
    return item


def state_for(path, key):
    state = read(path) if path else {"schema": 2, "brand": key, "revision": 0, "profile": {},
                                    "assets": {}, "history": [], "experiments": {}}
    require(state.get("schema") == 2 and state["brand"] == key, "Brand or schema mismatch")
    return state


def save(state, dest):
    state["revision"] += 1
    data = json.dumps(state, ensure_ascii=False, indent=2, allow_nan=False)
    with Path(dest).open("x", encoding="utf-8") as output:
        output.write(data + "\n")


def digest(file):
    require(file.is_file(), f"Not a file: {file.name}")
    h = hashlib.sha256()
    with file.open("rb") as src:
        for chunk in iter(lambda: src.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def revision(s):
    require(isinstance(s, str) and re.fullmatch(r"[0-9]+(?:\.[0-9]+){0,5}", s),
            "Use a documented numeric release, or an order-preserving revision from the source")
    parts = list(map(int, s.split(".")))
    return tuple(parts + [0] * (6 - len(parts)))


def update(patch, out, base=None):
    change = read(patch)
    state = state_for(base, change["brand"])
    require(set(change) <= {"brand", "profile", "assets", "evidence"}, "Unknown patch field")
    profile = change.get("profile", {})
    assets = change.get("assets", [])
    require(isinstance(profile, dict) and isinstance(assets, list) and (profile or assets),
            "Supply profile fields or assets")
    require(string(change.get("evidence")), "Provide dated evidence for this change")
    event = {"evidence": change["evidence"], "profile": profile, "assets": {}}
    for key, value in profile.items():
        require(string(key) and (string(value) or value is None), "Use text profile fields or null to remove")
        if value is None:
            state["profile"].pop(key, None)
        else:
            state["profile"][key] = value
    for row in assets:
        require(isinstance(row, dict) and set(row) <= {"id", "role", "rev", "status", "source", "path"},
                "Invalid asset fields")
        key = row.get("id")
        require(string(key) and key not in event["assets"], "Use one stable ID per asset revision")
        old = state["assets"].get(key, {})
        item = {**old, **{k: row[k] for k in ("role", "rev", "status", "source") if k in row}}
        require(all(string(item.get(k)) for k in ("role", "source", "status")), "Missing role/source/status")
        revision(item.get("rev"))
        require(item["status"] in {"approved", "pending", "rejected", "retired"}, "Invalid status")
        if old:
            require(all(old[k] == item[k] for k in ("role", "rev", "source")), "New source or release needs a new ID")
        if "path" in row:
            checksum = digest(Path(patch).parent / row["path"])
            require(old.get("sha256", checksum) == checksum, "File changed. Register a separate candidate ID.")
            item["sha256"] = checksum
        if item["status"] == "approved":
            require("sha256" in item, "Bind approval to the verified original file")
        item["evidence"] = change["evidence"]
        state["assets"][key] = item
        event["assets"][key] = item["status"]
    state["history"].append(event)
    save(state, out)
    return {"brand": state["brand"], "revision": state["revision"], "assets": len(state["assets"])}


def check(state, inventory, latest=True):
    request = read(inventory)
    db = state_for(state, request["brand"])
    needed, available = request.get("need"), request.get("files", {})
    require(isinstance(needed, list) and needed and all(map(string, needed)) and isinstance(available, dict),
            "Use need:[roles] and files:{id:path}")
    assets = db["assets"]
    require(not set(available).difference(assets), "Register unrecognized files as candidates first")
    result = {}
    for role in needed:
        pool = {k: v for k, v in assets.items() if v["role"] == role and v["status"] in ("approved", "pending")}
        approved = {k: v for k, v in pool.items() if v["status"] == "approved"}
        top = max((revision(v["rev"]) for v in approved.values()), default=())
        ids = sorted(k for k, v in approved.items() if revision(v["rev"]) == top)
        unresolved = sorted(k for k, v in pool.items() if v["status"] == "pending" and revision(v["rev"]) >= top)
        info = {"approved_candidates": ids, "unresolved": unresolved}
        if not ids:
            reason = "no_approved_source"
        elif len(ids) != 1:
            reason = "conflicting_approvals"
        elif latest and unresolved:
            reason = "newer_or_tied_unconfirmed"
        else:
            key = ids[0]
            info.update({k: assets[key][k] for k in ("rev", "source", "evidence")})
            path = available.get(key)
            source = Path(inventory).parent / path if path else None
            if not source or not source.is_file():
                reason = "approved_file_missing"
            elif digest(source) != assets[key]["sha256"]:
                reason = "content_changed"
            else:
                reason = "verified"
                info["selected_id"] = key
        result[role] = dict(info, status=reason)
    return {"brand": db["brand"], "profile": db["profile"], "roles": result,
            "ready": all(row["status"] == "verified" for row in result.values())}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="action", required=True)
    u = sub.add_parser("update")
    u.add_argument("patch")
    u.add_argument("out")
    u.add_argument("--base")
    c = sub.add_parser("check")
    c.add_argument("state")
    c.add_argument("inventory")
    c.add_argument("--approved-only", action="store_true", help="Only when latest approved is explicitly sufficient")
    a = cli.parse_args()
    try:
        if a.action == "update":
            result = update(a.patch, a.out, a.base)
        else:
            result = check(a.state, a.inventory, not a.approved_only)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if not result.get("ready", True):
            sys.exit(2)
    except (OSError, ValueError, TypeError, KeyError) as err:
        cli.error(str(err))
