"""Turn heterogeneous dealer feed rows into one flat listing schema."""
import re

LISTING_FIELDS = ("dealer", "year", "make", "model", "trim", "condition", "miles", "price", "vin", "url")

# Common alternate key names seen across dealer feeds -> canonical name.
ALIASES = {
    "dealer": ("dealer", "dealerName", "seller", "store"),
    "year": ("year", "modelYear", "yr"),
    "make": ("make", "brand"),
    "model": ("model",),
    "trim": ("trim", "trimLevel"),
    "condition": ("condition", "type", "inventoryType"),
    "miles": ("miles", "mileage", "odometer"),
    "price": ("price", "internetPrice", "askingPrice", "salePrice"),
    "vin": ("vin", "VIN"),
    "url": ("url", "vehicle_url", "link", "detailUrl"),
}


def to_int(value):
    """'$31,995' -> 31995, '42,100 mi' -> 42100, junk -> None."""
    if value in (None, ""):
        return None
    m = re.search(r"\d[\d,]*(?:\.\d+)?", str(value))
    return int(float(m.group(0).replace(",", ""))) if m else None


def _pick(raw, names):
    for n in names:
        if raw.get(n) not in (None, ""):
            return raw[n]
    return None


def normalize_listing(raw, dealer=None):
    out = {f: _pick(raw, ALIASES[f]) for f in LISTING_FIELDS}
    out["dealer"] = out["dealer"] or dealer
    for f in ("year", "miles", "price"):
        out[f] = to_int(out[f])
    out["vin"] = (out["vin"] or "").strip().upper() or None
    for f in ("make", "model", "trim"):
        out[f] = str(out[f]).strip() if out[f] else None
    cond = str(out["condition"] or "").strip().lower()
    out["condition"] = "new" if cond.startswith("new") else ("used" if cond else None)
    return out
