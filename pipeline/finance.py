"""Finance models. Each takes the script's fact-block inputs and returns every
value the video may show. QA re-derives the same values with a separate,
month-by-month implementation (pipeline/qa_models.py)."""
from __future__ import annotations

MODELS = {}


def model(name):
    def wrap(fn):
        MODELS[name] = fn
        return fn
    return wrap


def _req(inputs: dict, *keys):
    missing = [k for k in keys if k not in inputs]
    if missing:
        raise ValueError(f"fact block is missing: {', '.join(missing)}")


@model("sip")
def sip(inputs: dict) -> dict:
    """Monthly SIP future value, closed form.

    Deposits at the start of each month (annuity-due) unless timing: end.
    FV = P * ((1+r)^n - 1) / r * (1+r)
    """
    if "monthly_amount" in inputs:
        monthly = float(inputs["monthly_amount"])
    else:
        _req(inputs, "daily_amount", "days_per_month")
        monthly = float(inputs["daily_amount"]) * float(inputs["days_per_month"])
    _req(inputs, "monthly_rate", "months")
    r = float(inputs["monthly_rate"])
    n = int(inputs["months"])
    if n % 12:
        raise ValueError("months must be a whole number of years for the yearly series")
    due = inputs.get("timing", "start") == "start"

    def fv(m: int) -> float:
        if r == 0:
            return monthly * m
        v = monthly * ((1 + r) ** m - 1) / r
        return v * (1 + r) if due else v

    years = n // 12
    half = years // 2
    out = dict(inputs)
    out.update(
        monthly_amount=monthly,
        years=years,
        half_years=half,
        invested=monthly * n,
        future_value=fv(n),
        value_at_half=fv(half * 12),
        annual_effective_rate=(1 + r) ** 12 - 1,
        series_year=list(range(0, years + 1)),
        series_value=[fv(12 * y) for y in range(years + 1)],
        series_invested=[monthly * 12 * y for y in range(years + 1)],
    )
    out["gain"] = out["future_value"] - out["invested"]
    out["gain_share"] = out["gain"] / out["future_value"]
    out["multiple"] = out["future_value"] / out["invested"]
    out["second_half_growth"] = out["future_value"] - out["value_at_half"]
    return out


@model("constants")
def constants(inputs: dict) -> dict:
    """Plain values (part numbers, counts) for scripts with no maths."""
    return dict(inputs)


def compute(fact_block: dict) -> dict:
    name = fact_block.get("model")
    if name not in MODELS:
        raise ValueError(f"unknown model '{name}' (known: {', '.join(MODELS)})")
    return MODELS[name](fact_block.get("inputs", {}))


# Values that depend on the assumed return. Any scene showing one gets the
# assumption label on screen (QA checks this with its own list).
RETURN_DEPENDENT = {
    "sip": {"future_value", "value_at_half", "gain", "gain_share", "multiple",
            "second_half_growth", "series_value", "annual_effective_rate", "monthly_rate"},
}
ASSUMPTION_LABEL = {
    "sip": "Assumed return: {monthly_rate:pct} a month (\u2248{annual_effective_rate:pct1} a year). Not guaranteed.",
}
ASSUMPTION_SHORT = {
    "sip": "*Assumes {monthly_rate:pct}/month return. Not guaranteed.",
}
