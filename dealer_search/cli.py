"""Command line: python -m dealer_search --config examples/config.example.json --model Cayenne"""
import argparse
import json
import os
import sys

from .query import Query
from .search import run_search
from .stores import load_stores
from .watch import run_watch


def main(argv=None):
    p = argparse.ArgumentParser(prog="dealer_search", description="Search a network of dealer inventories.")
    p.add_argument("--config", default=os.environ.get("DEALER_SEARCH_CONFIG", "examples/config.example.json"))
    p.add_argument("--make", default="")
    p.add_argument("--model", required=True)
    p.add_argument("--year-min", type=int)
    p.add_argument("--year-max", type=int)
    p.add_argument("--max-miles", type=int)
    p.add_argument("--max-price", type=int)
    p.add_argument("--target-price", type=int)
    p.add_argument("--condition", choices=("new", "used"))
    p.add_argument("--trim", action="append", default=[])
    p.add_argument("--watch", metavar="NAME", help="save/compare a snapshot under this name and print only changes")
    p.add_argument("--json", action="store_true", help="print JSON instead of a table")
    a = p.parse_args(argv)

    cfg_path = os.path.abspath(a.config)
    with open(cfg_path, encoding="utf-8") as f:
        cfg = json.load(f)
    base = os.path.dirname(cfg_path)
    stores = load_stores(os.path.join(base, cfg["store_list"]))
    q = Query(a.make, a.model, a.year_min, a.year_max, a.max_miles, a.max_price, a.condition, a.trim)
    results, coverage = run_search(stores, q, tuple(cfg.get("tiers", ["local"])), cfg.get("max_distance_miles"),
                                   a.target_price, base)
    out = {"results": results, "coverage": coverage}
    if a.watch:
        out = {"changes": run_watch(a.watch, results, cfg.get("watch_dir", "state/watches")), "coverage": coverage}
    if a.json:
        print(json.dumps(out, indent=1))
        return 0
    rows = out.get("results") or (out["changes"]["new"] + out["changes"]["price_drops"] if a.watch else [])
    for r in rows:
        print(f"{r['year'] or '?'} {r['make']} {r['model']} {r['trim'] or ''} | {r['miles'] if r['miles'] is not None else '?'} mi | "
              f"${r['price'] if r['price'] else '?'} | {r['dealer']} | {r['vin'] or 'no VIN'} {('(' + r['note'] + ')') if r.get('note') else ''}")
    unread = [c for c in coverage if c["status"] != "read"]
    print(f"\ncoverage: {len(coverage) - len(unread)} stores read, {len(unread)} unread, {len(rows)} listings shown", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
