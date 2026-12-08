"""Dependent RateGain repricing. CPython 3.12.14, standard library only.

The inherited calculator is imported without invoking its writer. Every source
artifact is pinned. This file does not claim a current consolidated balance sheet.
Use --output-dir for a clean replay without overwriting the dated execution.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import platform
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build():
    assert platform.python_version() == "3.12.14", platform.python_version()
    inputs = json.loads((HERE / "inputs.json").read_text())
    for relative, pin in inputs["source_pins"].items():
        assert hashlib.sha256((HERE / relative).read_bytes()).hexdigest() == pin["sha256"], relative
    spec = importlib.util.spec_from_file_location("inherited_rategain", HERE / "inherited/model.py")
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    original_inputs = json.loads((HERE / "inherited/model-inputs.json").read_text())
    old = json.loads((HERE / "inherited/model-results.json").read_text())
    prior = json.loads((HERE / "inherited/prior-capability-results.json").read_text())
    assert model.COMMON == original_inputs["common"]
    assert model.CASES == original_inputs["cases"]

    # Validate the import at the exact old price before repricing it.
    for name in model.CASES:
        assert model.run_case(name) == old["cases"][name], name
    model.COMMON["price"] = inputs["price"]
    model.COMMON["price_date"] = inputs["price_date"]
    cases = {name: model.run_case(name) for name in model.CASES}
    working = cases["working"]
    for actual, expected in zip(working["annual"], old["cases"]["working"]["annual"]):
        for key in expected:
            if key != "funding_issue_price":
                assert actual[key] == expected[key], (actual["year"], key)
    assert working["total_equity_funding"] == 0.0
    opening_buffer = working["opening_operating_cash_buffer"]
    excess_cash = max(model.COMMON["opening_cash"] - opening_buffer, 0.0)
    entry_ev = inputs["price"] * model.COMMON["shares_cr"] + model.COMMON["opening_debt"] - excess_cash
    entry_multiple = entry_ev / working["annual"][0]["normalized_unlevered_owner_cash"]
    sensitivities = {name: model.run_case("working", overrides)
                     for name, overrides in inputs["sensitivities"].items()}
    sensitivities["working_retained_current_multiple"] = model.run_case("working", {
        "exit_multiple_5": entry_multiple, "exit_multiple_10": entry_multiple})
    sensitivities["reinvestment_20pct_margin_retained_current_multiple"] = model.run_case("working", {
        "margin_y1": 0.20, "margin_y5": 0.20,
        "exit_multiple_5": entry_multiple, "exit_multiple_10": entry_multiple})
    # These operating sensitivities require no rescue capital at this quote.
    assert all(case["total_equity_funding"] == 0.0 for case in sensitivities.values())
    prior_working = prior["cases"]["margin_23%_growth_12%"]
    for years in ("5", "10"):
        n = int(years)
        implied = (1 + prior_working["horizons"][years]["cagr"]) * (prior["price"] / inputs["price"]) ** (1 / n) - 1
        assert abs(implied - working["horizons"][years]["cagr"]) < 1e-12
    result = {
        "assessment_date_ist": inputs["assessment_date_ist"],
        "price_date": inputs["price_date"], "price": inputs["price"],
        "runtime": platform.python_version(), "classification": inputs["classification"],
        "change_contract": inputs["change_contract"], "source_pins": inputs["source_pins"],
        "common": model.COMMON,
        "entry": {"market_cap_cr": inputs["price"] * model.COMMON["shares_cr"],
                  "operating_cash_buffer_cr": opening_buffer,
                  "excess_cash_cr": excess_cash, "analytical_ev_cr": entry_ev,
                  "current_entry_owner_cash_multiple": entry_multiple,
                  "convention": "Inherited September balance quantities, only excess cash above required operating reserve deducted. This is a sensitivity denominator, not a December balance-sheet assertion."},
        "prior_price_comparison": {"date": prior["price_date"], "price": prior["price"],
                  "prior_working_returns": prior_working["horizons"],
                  "price_change_fraction": inputs["price"] / prior["price"] - 1},
        "cases": cases, "sensitivities": sensitivities,
        "scenario_probabilities": None,
        "limitations": [
            "The 7 December completed close precedes the 18:20:10 IST closure disclosure. No claim that the new information was tradable at this price.",
            "No new interest-saving, net-debt, consolidated cash or HDFC drawdown assumption. September balances fund inherited paths. December economic balances require the full cash/debt bridge.",
            "The 18x owner-cash exit and retained-current multiple are distinct valuation conventions, neither a verified fair multiple.",
            "20% margins and 15% growth are sensitivities, not guidance or empirically calibrated forecasts.",
            "Stress and severe-funding cases depend on obtaining their explicitly modeled rescue equity. Failure to obtain capital causes debt service failure.",
            "Annual rows cannot establish intra-quarter liquidity, legal cash mobility or covenant compliance.",
            "Existing ordinary dilution covers an assumed ongoing compensation burden. The 1 December SAR grant does not establish a new issued share count and is not added one-for-one.",
            "No unannounced acquisition or unfunded billion-dollar revenue ambition is credited."
        ]}
    annual = []
    for family, collection in (("case", cases), ("sensitivity", sensitivities)):
        for name, case in collection.items():
            annual.extend({"family": family, "case": name, **row} for row in case["annual"])
    return result, annual


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=HERE)
    args = parser.parse_args()
    result, annual = build()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    with (args.output_dir / "annual.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(annual[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(annual)
    for family in ("cases", "sensitivities"):
        for name, case in result[family].items():
            print(name, {y: round(100 * h["cagr"], 4) for y, h in case["horizons"].items()},
                  "funding_cr", round(case["total_equity_funding"], 4))
    print("entry_multiple", result["entry"]["current_entry_owner_cash_multiple"])
    print("annual_rows", len(annual))


if __name__ == "__main__":
    main()
