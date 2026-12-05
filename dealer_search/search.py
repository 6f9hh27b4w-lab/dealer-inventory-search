"""End-to-end search: eligible stores -> read feeds -> normalize -> validate VIN -> match -> dedupe -> rank."""
import os

from .normalize import normalize_listing
from .query import Query
from .rank import dedupe_by_vin, rank
from .readers import read_json_feed
from .stores import eligible_stores
from .vin import vin_ok


def run_search(stores, query: Query, tiers=("local",), max_miles=None, target_price=None, base_dir=".", reader=read_json_feed):
    matches, coverage = [], []
    for s in eligible_stores(stores, tiers, max_miles):
        try:
            raw = reader(s["feed"], base_dir)
        except (OSError, ValueError) as e:  # unreadable store: report it, never silently skip
            coverage.append({"dealer": s["dealer"], "status": "unread", "reason": str(e)[:120], "found": 0})
            continue
        found = 0
        for row in raw:
            r = normalize_listing(row, dealer=s["dealer"])
            if r["vin"] and not vin_ok(r["vin"]):
                r["vin"] = None  # keep the car, drop the bad VIN
            ok, note = query.match(r)
            if ok:
                r["note"] = note
                matches.append(r)
                found += 1
        coverage.append({"dealer": s["dealer"], "status": "read", "reason": "", "found": found})
    return rank(dedupe_by_vin(matches), target_price), coverage
