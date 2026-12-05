"""Store list loading and eligibility (status + tier + distance)."""
import csv

REQUIRED = ("dealer", "city", "tier", "status", "feed")


def load_stores(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = [dict(r) for r in csv.DictReader(line for line in f if not line.startswith("#"))]
    for r in rows:
        missing = [c for c in REQUIRED if c not in r]
        if missing:
            raise ValueError(f"store list missing columns: {missing}")
    return rows


def eligible(store, tiers=("local",), max_miles=None):
    """A store is searchable when status is 'in', its tier is allowed, and (if given) it is close enough."""
    if (store.get("status") or "").strip().lower() != "in":
        return False, "status"
    if (store.get("tier") or "").strip().lower() not in {t.lower() for t in tiers}:
        return False, "tier"
    if max_miles is not None:
        try:
            if float(store.get("distance_miles") or 0) > max_miles:
                return False, "distance"
        except ValueError:
            return False, "distance"
    return True, ""


def eligible_stores(stores, tiers=("local",), max_miles=None):
    return [s for s in stores if eligible(s, tiers, max_miles)[0]]
