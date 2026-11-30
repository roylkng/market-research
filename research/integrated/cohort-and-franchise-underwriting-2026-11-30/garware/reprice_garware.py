#!/usr/bin/env python3
"""Reprice previously published Garware cash flows without changing the business case.

All inputs are unweighted scenario assumptions or dated source facts. This is
dependent arithmetic, not independent evidence or a new frozen forecast.
"""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent


def irr(flows):
    def value(rate):
        return sum(cash / (1 + rate) ** year for year, cash in enumerate(flows))
    low, high = -0.99, 5.0
    if value(low) * value(high) >= 0:
        raise ValueError("Cash-flow IRR is not bracketed")
    for _ in range(160):
        middle = (low + high) / 2
        if value(middle) > 0:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def calculate(inputs):
    result = {
        "classification": "dependent_price_only_sensitivity",
        "as_of": inputs["new_price_date"],
        "reference_price": inputs["new_price"],
        "previous_price": inputs["old_price"],
        "scope": inputs["scope"],
        "probabilities": None,
        "scenarios": {},
    }
    for name, case in inputs["scenarios"].items():
        result["scenarios"][name] = {}
        for horizon, terminal in case["terminal"].items():
            years = int(horizon)
            flows = case["dividends_per_share"][:years].copy()
            flows[-1] += terminal["exit_price_per_share"]
            old_return = irr([-inputs["old_price"], *flows])
            if abs(old_return - terminal["annualized_return"]) > 1e-12:
                raise ValueError(f"Published source result does not reconcile: {name} {horizon}")
            result["scenarios"][name][horizon] = {
                **{k: v for k, v in terminal.items() if k != "annualized_return"},
                "previous_annual_return": old_return,
                "annualized_return": irr([-inputs["new_price"], *flows]),
                "prices_for_returns": {
                    str(int(rate * 100)): sum(cash / (1 + rate) ** year
                                             for year, cash in enumerate(flows, 1))
                    for rate in [0.08, 0.10, 0.12]
                },
            }
    return result


def main():
    inputs = json.loads((ROOT / "price_inputs.json").read_text())
    result = calculate(inputs)
    (ROOT / "price_results.json").write_text(json.dumps(result, indent=2) + "\n")
    for name, case in result["scenarios"].items():
        print(name, {n: round(v["annualized_return"] * 100, 3) for n, v in case.items()})


if __name__ == "__main__":
    main()
