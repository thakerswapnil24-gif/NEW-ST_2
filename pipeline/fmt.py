"""INR formatting: ₹ symbol, Indian digit grouping (₹1,49,905), lakh/crore wording, IST.

Every on-screen number goes through `render_template`, which records each
placeholder it filled so QA can re-check it independently.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal

IST = timezone(timedelta(hours=5, minutes=30), "IST")
RUPEE = "\u20b9"
LAKH = 100_000
CRORE = 10_000_000


def _round(x: float, dp: int) -> Decimal:
    q = Decimal(1).scaleb(-dp)
    return Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP)


def group_indian(int_digits: str) -> str:
    """'14940000' -> '1,49,40,000' (last 3 digits, then groups of 2)."""
    if len(int_digits) <= 3:
        return int_digits
    head, tail = int_digits[:-3], int_digits[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts + [tail])


def number_in(x: float, dp: int = 0) -> str:
    d = _round(x, dp)
    sign = "-" if d < 0 else ""
    s = f"{abs(d):.{dp}f}"
    whole, _, frac = s.partition(".")
    out = group_indian(whole)
    return sign + out + (("." + frac) if frac else "")


def inr(x: float, dp: int = 0) -> str:
    s = number_in(x, dp)
    return ("-" + RUPEE + s[1:]) if s.startswith("-") else RUPEE + s


def _trim(s: str) -> str:
    return s.rstrip("0").rstrip(".") if "." in s else s


def lakh(x: float, dp: int = 2, trim: bool = True) -> str:
    s = f"{_round(x / LAKH, dp):.{dp}f}"
    return f"{RUPEE}{_trim(s) if trim else s} lakh"


def crore(x: float, dp: int = 2, trim: bool = True) -> str:
    s = f"{_round(x / CRORE, dp):.{dp}f}"
    return f"{RUPEE}{_trim(s) if trim else s} crore"


def compact(x: float, dp: int = 2) -> str:
    if abs(x) >= CRORE:
        return crore(x, dp)
    if abs(x) >= LAKH:
        return lakh(x, dp)
    return inr(x, 0)


def pct(x: float, dp: int = 2) -> str:
    return _trim(f"{_round(x * 100, dp):.{dp}f}") + "%"


def multiple(x: float, dp: int = 1) -> str:
    return _trim(f"{_round(x, dp):.{dp}f}") + "\u00d7"


def plain(x: float, dp: int = 0) -> str:
    return _trim(number_in(x, dp)) if dp else number_in(x, 0)


# spec name -> (function, default dp). A spec may append digits: "lakh1", "pct2".
FORMATS = {
    "inr": (inr, 0),
    "lakh": (lakh, 2),
    "crore": (crore, 2),
    "compact": (compact, 2),
    "pct": (pct, 2),
    "multiple": (multiple, 1),
    "int": (plain, 0),
    "num": (plain, 2),
}


def format_value(x: float, spec: str) -> str:
    m = re.fullmatch(r"([a-z]+)(\d?)", spec)
    if not m or m.group(1) not in FORMATS:
        raise ValueError(f"unknown number format '{spec}' (known: {', '.join(FORMATS)})")
    fn, dp = FORMATS[m.group(1)]
    return fn(x, int(m.group(2)) if m.group(2) else dp)


_PLACEHOLDER = re.compile(r"\{([a-z_][a-z0-9_]*)(?::([a-z]+\d?))?\}")


def render_template(text: str, facts: dict) -> tuple[str, list[dict]]:
    """Fill '{key:spec}' placeholders from computed facts.

    Returns the display string and one record per placeholder. Literal
    digits outside placeholders are left as-is; QA rejects them on screen.
    """
    used: list[dict] = []

    def sub(m: re.Match) -> str:
        key, spec = m.group(1), m.group(2) or "int"
        if key not in facts:
            raise KeyError(f"'{{{key}}}' is not in the fact block or computed values")
        shown = format_value(facts[key], spec)
        used.append({"key": key, "spec": spec, "display": shown})
        return shown

    return _PLACEHOLDER.sub(sub, text), used


def literal_digits(text: str) -> list[str]:
    """Digits typed by hand: anything numeric left after removing placeholders."""
    return re.findall(r"\d[\d,.]*", _PLACEHOLDER.sub("", text))


def ist_now() -> datetime:
    return datetime.now(IST)


def ist_str(dt: datetime) -> str:
    dt = dt.astimezone(IST)
    return dt.strftime("%a, %d %b %Y, ") + dt.strftime("%I:%M %p").lstrip("0") + " IST"
