"""Dependent growth/margin challenge of the reviewed RateGain working cash path.

The source model is imported without running its writer. Prior artifacts remain
unchanged. Run under Python 3.12.14. Optional --output-dir permits clean replay.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
INTEGRATED = HERE.parents[1]


def build():
    inputs = json.loads((HERE / "inputs.json").read_text())
    option = INTEGRATED / "option-economics-2026-12-01/rategain"
    customer = INTEGRATED / "customer-returns-and-discovery-2026-12-01/rategain"
    for pin, expected in inputs["source_pins"].items():
        lane, filename = pin.split("/", 1)
        path = (option if lane == "option" else customer) / filename
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, path
    spec = importlib.util.spec_from_file_location("reviewed_rategain_model", option / "model.py")
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    model.COMMON["price"] = inputs["price"]
    reference = json.loads((customer / "refresh-results.json").read_text())
    old_results = json.loads((option / "model-results.json").read_text())

    def run(margin, growth, multiple=None):
        result = model.run_case("working", {
            "margin_y1": margin,
            "margin_y5": margin,
            "growth_y2_y5": growth,
            "growth_y6_y10": inputs["growth_y6_y10"],
            "exit_multiple_5": multiple or inputs["exit_multiple"],
            "exit_multiple_10": multiple or inputs["exit_multiple"],
        })
        # These are operating sensitivities. None is allowed to hide a rescue.
        assert result["total_equity_funding"] == 0.0
        assert all(row["ending_debt"] >= -1e-8 for row in result["annual"])
        return result

    cases = {}
    for margin in inputs["margins"]:
        for growth in inputs["growth_y2_y5"]:
            key = f"margin_{margin:.0%}_growth_{growth:.0%}"
            cases[key] = run(margin, growth)

    original = cases["margin_23%_growth_12%"]
    for n in ("5", "10"):
        assert abs(original["horizons"][n]["cagr"] - reference["cases"]["working"][n]["cagr"]) < 1e-12
    for actual, expected in zip(original["annual"], old_results["cases"]["working"]["annual"]):
        for key, value in expected.items():
            # An unused hypothetical issue price moves with the reference quote.
            if key != "funding_issue_price":
                assert actual[key] == value, (actual["year"], key)

    required = []
    for margin in (0.20, 0.23):
        for years in (5, 10):
            for target in inputs["targets"]:
                low, high = inputs["solver_bounds"]
                assert run(margin, low)["horizons"][str(years)]["cagr"] <= target
                assert run(margin, high)["horizons"][str(years)]["cagr"] >= target
                for _ in range(inputs["solver_iterations"]):
                    mid = (low + high) / 2
                    if run(margin, mid)["horizons"][str(years)]["cagr"] < target:
                        low = mid
                    else:
                        high = mid
                growth = (low + high) / 2
                result = run(margin, growth)
                horizon = result["horizons"][str(years)]
                assert abs(horizon["cagr"] - target) < 1e-10
                required.append({
                    "margin": margin,
                    "years": years,
                    "target_return": target,
                    "required_growth_y2_y5": growth,
                    "growth_y6_y10": inputs["growth_y6_y10"],
                    "year5_revenue_cr": result["annual"][4]["revenue"],
                    "equity_funding_cr": result["total_equity_funding"],
                    "realized_model_return": horizon["cagr"],
                })

    current_multiple = reference["entry"]["current_entry_owner_cash_multiple"]
    alternative_exits = {}
    for margin in (0.20, 0.23):
        for multiple in (15.0, current_multiple, 18.0, 22.0):
            key = f"margin_{margin:.0%}_exit_{multiple:.8f}"
            alternative_exits[key] = run(margin, 0.12, multiple)["horizons"]

    output = {
        "assessment_date_ist": inputs["assessment_date_ist"],
        "price_date": inputs["price_date"],
        "price": inputs["price"],
        "source_pins": inputs["source_pins"],
        "classification": "DEPENDENT_SCENARIO_SENSITIVITY_NOT_NEW_FORECAST_OR_VALIDATION",
        "assumption_contract": inputs["method"],
        "current_entry_multiple": current_multiple,
        "cases": cases,
        "required_growth": required,
        "alternative_exits": alternative_exits,
        "margin_reinvestment_scale": {
            "year1_revenue_cr": 3100.0,
            "margin_reduction": 0.03,
            "additional_annual_pre_tax_operating_spend_cr": 93.0,
            "additional_annual_after_tax_spend_cr": 93.0 * 0.74,
            "classification": "Illustration of spending scale, not identified actual incremental marketing expense or guaranteed growth benefit",
        },
        "limitations": [
            "The 18x terminal convention remains an assumption. Alternative exits isolate this effect.",
            "The first modeled year stays at INR3100cr. Solved growth applies only in years two through five. Years six through ten remain at 8%.",
            "Higher spending does not guarantee faster growth. No customer retention estimate is inferred from the grid.",
            "All sensitivity paths fund inherited employee claims, debt, capex, leases, NWC and operating reserves without rescue equity. Financial survival is not protection from share-price loss.",
            "Prices predate the late-evening 1 December senior-management appointment disclosure. No later executable quote is claimed.",
        ],
    }
    annual = []
    for case, result in cases.items():
        for row in result["annual"]:
            annual.append({"case": case, **row})
    return output, annual


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=HERE)
    args = parser.parse_args()
    output, annual = build()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "results.json").write_text(json.dumps(output, indent=2) + "\n")
    with (args.output_dir / "annual.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(annual[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(annual)
    for key in ("margin_23%_growth_12%", "margin_20%_growth_12%", "margin_20%_growth_15%"):
        print(key, {n: round(h["cagr"] * 100, 4) for n, h in output["cases"][key]["horizons"].items()})
    print("checked annual rows", len(annual))


if __name__ == "__main__":
    main()
