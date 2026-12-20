"""Read numbers back out of text, independently of the formatter in fmt.py.

Used by QA to (a) parse every on-screen figure and compare it with the
re-computed value, and (b) find figures in narration/captions and check each
one matches some computed fact at the precision it is written with.
"""
from __future__ import annotations

import re

UNIT = {"lakh": 1e5, "lakhs": 1e5, "crore": 1e7, "crores": 1e7}
INDIAN_GROUPING = re.compile(r"^\d{1,2}(,\d{2})*,\d{3}$|^\d{1,3}$")

NUM_RE = re.compile(
    r"(?P<cur>\u20b9\s?)?(?P<num>\d[\d,]*(?:\.\d+)?)\s?(?P<suf>%|\u00d7)?"
    r"(?:\s?(?P<unit>lakhs?|crores?)\b)?",
    re.I,
)

# What each computed key measures, per model. Independent of finance.py.
KINDS = {
    "sip": {
        "currency": ["daily_amount", "monthly_amount", "invested", "future_value",
                     "value_at_half", "gain", "second_half_growth"],
        "percent": ["monthly_rate", "annual_effective_rate", "gain_share"],
        "multiple": ["multiple"],
        "plain": ["years", "half_years", "months", "days_per_month"],
        # Keys whose value depends on the assumed return: must carry the label.
        "return_dependent": ["future_value", "value_at_half", "gain", "gain_share",
                             "multiple", "second_half_growth", "series_value",
                             "annual_effective_rate", "monthly_rate"],
    }
}


def parse(text: str) -> list[dict]:
    """All numbers in text as {raw, value, tol, kind, grouping_ok}."""
    found = []
    for m in NUM_RE.finditer(text):
        num = m.group("num").rstrip(",.")
        whole, _, frac = num.partition(".")
        grouping_ok = "," not in whole or bool(INDIAN_GROUPING.match(whole))
        value = float(whole.replace(",", "") + ("." + frac if frac else ""))
        dp = len(frac)
        unit = UNIT.get((m.group("unit") or "").lower(), 1.0)
        suf = m.group("suf")
        if suf == "%":
            kind, value, tol = "percent", value / 100, 0.5 * 10 ** -dp / 100
        elif suf == "\u00d7":
            kind, tol = "multiple", 0.5 * 10 ** -dp
        elif m.group("cur") or m.group("unit"):
            kind, value, tol = "currency", value * unit, 0.5 * 10 ** -dp * unit
        else:
            kind, tol = "plain", 0.5 * 10 ** -dp
        found.append({"raw": m.group(0).strip(), "value": value, "tol": tol,
                      "kind": kind, "grouping_ok": grouping_ok})
    return found


def matches(item: dict, value: float) -> bool:
    return abs(item["value"] - value) <= item["tol"] + 1e-9 * max(1.0, abs(value))


def match_any(item: dict, facts: dict, model: str) -> list[str]:
    """Keys of the facts that this number could be (same kind, within precision)."""
    if model not in KINDS:      # plain constants: any numeric key, any kind
        return [k for k, v in facts.items() if isinstance(v, (int, float)) and matches(item, float(v))]
    kinds = KINDS[model]
    pool = kinds.get(item["kind"], [])
    if item["kind"] == "plain":   # "20" may also be read as a bare amount
        pool = pool + kinds["currency"]
    return [k for k in pool if k in facts and matches(item, float(facts[k]))]
