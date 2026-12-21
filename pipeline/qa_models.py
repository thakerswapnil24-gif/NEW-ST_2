"""Independent re-computation for QA.

Deliberately written differently from pipeline/finance.py (month-by-month
simulation, no closed-form formula) so a bug in one is caught by the other.
"""
from __future__ import annotations


def sip(inputs: dict) -> dict:
    if "monthly_amount" in inputs:
        p = float(inputs["monthly_amount"])
    else:
        p = float(inputs["daily_amount"]) * float(inputs["days_per_month"])
    r = float(inputs["monthly_rate"])
    n = int(inputs["months"])
    start = inputs.get("timing", "start") == "start"
    bal, paid = 0.0, 0.0
    yearly_val, yearly_paid = [0.0], [0.0]
    for m in range(1, n + 1):
        if start:
            bal = (bal + p) * (1 + r)
        else:
            bal = bal * (1 + r) + p
        paid += p
        if m % 12 == 0:
            yearly_val.append(bal)
            yearly_paid.append(paid)
    years = n // 12
    half = years // 2
    annual = 1.0
    for _ in range(12):
        annual *= 1 + r
    out = dict(inputs)
    out.update(
        monthly_amount=p,
        years=years,
        half_years=half,
        invested=paid,
        future_value=bal,
        value_at_half=yearly_val[half],
        annual_effective_rate=annual - 1,
        series_year=list(range(years + 1)),
        series_value=yearly_val,
        series_invested=yearly_paid,
        gain=bal - paid,
        gain_share=(bal - paid) / bal,
        multiple=bal / paid,
        second_half_growth=bal - yearly_val[half],
    )
    return out


def constants(inputs: dict) -> dict:
    return {k: v for k, v in inputs.items()}


MODELS = {"sip": sip, "constants": constants}
