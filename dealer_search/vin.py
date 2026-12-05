"""VIN validation (ISO 3779 check digit), used to drop malformed or placeholder VINs."""
import re

_TRANSLIT = {**{str(i): i for i in range(10)}, **dict(zip("ABCDEFGH", range(1, 9))),
             **dict(zip("JKLMN", range(1, 6))), "P": 7, "R": 9, **dict(zip("STUVWXYZ", range(2, 10)))}
_WEIGHTS = [8, 7, 6, 5, 4, 3, 2, 10, 0, 9, 8, 7, 6, 5, 4, 3, 2]


def vin_ok(vin):
    v = (vin or "").upper()
    if not re.fullmatch(r"[A-HJ-NPR-Z0-9]{17}", v):
        return False
    # Reject obvious placeholders: all-hex strings or no digit in the last four characters.
    if re.fullmatch(r"[0-9A-F]{17}", v) or not re.search(r"\d", v[-4:]):
        return False
    c = sum(_TRANSLIT[ch] * w for ch, w in zip(v, _WEIGHTS)) % 11
    return v[8] == ("X" if c == 10 else str(c))
