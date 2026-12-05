"""Search criteria and per-listing matching."""
import re
from dataclasses import dataclass, field

# VIN-decided words are not expected in listing text, so a missing keyword for them is not a rejection.
VIN_DECIDED = {"sportback", "unlimited"}


@dataclass
class Query:
    make: str
    model: str
    year_min: int | None = None
    year_max: int | None = None
    max_miles: int | None = None
    max_price: int | None = None
    condition: str | None = None  # "new" | "used" | None for either
    trims: list = field(default_factory=list)
    keywords: list = field(default_factory=list)

    def match(self, r):
        """Return (ok, reason). Missing miles/price never reject a car; they are flagged for a human to confirm."""
        text = " ".join(str(r.get(k) or "") for k in ("make", "model", "trim")).lower()
        if self.make and self.make.lower() not in text:
            return False, "make"
        if self.model.lower().replace("-", " ") not in text.replace("-", " "):
            return False, "model"
        if self.condition and r.get("condition") and r["condition"] != self.condition:
            return False, "condition"
        y = r.get("year")
        if y and self.year_min and y < self.year_min:
            return False, "year"
        if y and self.year_max and y > self.year_max:
            return False, "year"
        if r.get("miles") is not None and self.max_miles and r["miles"] > self.max_miles:
            return False, "miles"
        if r.get("price") and self.max_price and r["price"] > self.max_price:
            return False, "price"
        if self.trims and not any(t.lower() in text for t in self.trims):
            return False, "trim"
        for k in self.keywords:
            if k.lower() not in text and k.lower() not in VIN_DECIDED:
                return False, f"keyword:{k}"
        notes = [n for n, v in (("miles unknown", r.get("miles")), ("price unknown", r.get("price"))) if v is None]
        return True, "; ".join(notes)
