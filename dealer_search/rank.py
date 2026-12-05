"""Rank matching listings: closer to target price first, then lower miles, then newer year."""


def score(r, target_price=None):
    price = r.get("price")
    price_gap = abs(price - target_price) if (price and target_price) else (10**9 if target_price else 0)
    miles = r.get("miles") if r.get("miles") is not None else 10**9
    return (price_gap, miles, -(r.get("year") or 0))


def rank(listings, target_price=None):
    ordered = [(score(r, target_price), i, r) for i, r in enumerate(listings)]
    ordered.sort()  # (score, index) is unique, so the dicts are never compared
    return [t[2] for t in ordered]


def dedupe_by_vin(listings):
    """Keep one row per valid VIN (first seen wins); rows without a VIN are kept as-is."""
    seen, out = set(), []
    for r in listings:
        v = r.get("vin")
        if v and v in seen:
            continue
        if v:
            seen.add(v)
        out.append(r)
    return out
