#!/usr/bin/env python3
"""Merge the status and numbers files from the per-account jobs into autopost/status.

Usage: python autopost/merge_status.py <folder with one sub-folder per account: status-<id>/>
Each job only changes its own account's entries, so those are copied over the repo's copy.
"""
import json
import sys
from pathlib import Path

STATUS = Path(__file__).resolve().parent / "status"


def load(p, default):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return default


METRICS = Path(__file__).resolve().parent / "metrics"
for d in sorted(Path(sys.argv[1]).glob("status-*")):
    aid = d.name[len("status-"):]
    m = d / "metrics" / f"{aid}.json"
    if m.exists():
        METRICS.mkdir(parents=True, exist_ok=True)
        (METRICS / m.name).write_bytes(m.read_bytes())
        print("saved numbers", aid)
    lg = d / "seo" / f"{aid}.json"
    if lg.exists():
        (METRICS.parent / "seo" / "log").mkdir(parents=True, exist_ok=True)
        (METRICS.parent / "seo" / "log" / lg.name).write_bytes(lg.read_bytes())
        print("saved SEO log", aid)
    for f in (d / "status").glob("*.json"):
        new, dst = load(f, {}), STATUS / f.name
        base = load(dst, {})
        if f.name == "_check.json":
            rec = (new.get("accounts") or {}).get(aid)
            if rec is None:
                continue
            base.setdefault("accounts", {})[aid] = rec
            base["checked_at"] = max(base.get("checked_at", ""), new.get("checked_at", ""))
        else:
            rec = (new.get("targets") or {}).get(aid)
            if rec is None or (base.get("targets") or {}).get(aid) == rec:
                continue
            base.setdefault("id", new.get("id", f.stem))
            base.setdefault("targets", {})[aid] = rec
        STATUS.mkdir(parents=True, exist_ok=True)
        dst.write_text(json.dumps(base, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("merged", f.name, aid)
