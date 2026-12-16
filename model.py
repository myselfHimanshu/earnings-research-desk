"""Point-in-time selection for one company, fiscal year and metric."""
from datetime import date
from decimal import Decimal
import json
from pathlib import Path


def read_events():
    return json.loads((Path(__file__).parent / "data" / "infosys.json").read_text())


def compare(value, low, high):
    if low > high:
        raise ValueError("Reversed range")
    if value < low:
        return "Below", low - value
    if value > high:
        return "Above", value - high
    return "Within", Decimal(0)


def review(events, cutoff, results_cutoff=None):
    """Only the explicitly retrospective path can select actuals."""
    if results_cutoff is not None and results_cutoff < cutoff:
        raise ValueError("Results cutoff precedes forecast date")
    ordered = sorted(events, key=lambda event: event["published"])
    forecasts = [
        e for e in ordered
        if "low" in e and date.fromisoformat(e["published"]) <= cutoff
    ]
    answer = {"forecasts": forecasts}
    if not forecasts or results_cutoff is None:
        return answer
    outcomes = [
        e for e in ordered
        if "actual" in e and date.fromisoformat(e["published"]) <= results_cutoff
    ]
    if outcomes:
        f, result = forecasts[-1], outcomes[-1]
        verdict, gap = compare(Decimal(result["actual"]), Decimal(f["low"]), Decimal(f["high"]))
        answer.update(outcome=result, verdict=verdict, gap=gap)
    return answer
