"""Watch mode: save a search, re-run it, and report what is new or dropped in price since the last run."""
import json
import os
from datetime import datetime, timezone

PRICE_DROP_MIN = 500


def _key(r):
    return r.get("vin") or f"{r.get('dealer')}|{r.get('year')}|{r.get('model')}|{r.get('trim')}|{r.get('miles')}"


def diff(previous, current, price_drop_min=PRICE_DROP_MIN):
    prev = {_key(r): r for r in previous}
    new, drops = [], []
    for r in current:
        old = prev.get(_key(r))
        if old is None:
            new.append(r)
        elif old.get("price") and r.get("price") and old["price"] - r["price"] >= price_drop_min:
            drops.append({**r, "was": old["price"]})
    return {"new": new, "price_drops": drops}


def run_watch(name, current, state_dir="state/watches"):
    """Compare `current` to the saved snapshot for watch `name`, then save it. First run reports everything as new."""
    os.makedirs(state_dir, exist_ok=True)
    path = os.path.join(state_dir, f"{name}.json")
    previous = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            previous = json.load(f).get("listings", [])
    result = diff(previous, current)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "listings": current}, f, indent=1)
    return result
