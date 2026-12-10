"""Price-only RateGain receipt sensitivity. Standard library, CPython 3.12.14.

No operating calculator is imported or executed. Inherited terminal receipts,
funding, dilution, valuation conventions and model-year timing remain fixed.
"""
import argparse
import csv
import hashlib
import json
import platform
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build():
    assert platform.python_version() == "3.12.14", platform.python_version()
    inputs = json.loads((HERE / "inputs.json").read_text())
    payload = (HERE / inputs["inherited_results_path"]).read_bytes()
    assert hashlib.sha256(payload).hexdigest() == inputs["inherited_sha256"]
    prior = json.loads(payload)
    assert inputs["price_row"]["TckrSymb"] == inputs["security"]
    assert inputs["price_row"]["ISIN"] == inputs["isin"]
    assert inputs["price_row"]["SctySrs"] == "EQ"
    assert inputs["price_row"]["TradDt"] == inputs["price_date"]
    assert float(inputs["price_row"]["ClsPric"]) == inputs["price"]
    assert inputs["entry_cost_rate"] == prior["common"]["entry_cost_rate"]
    entry_cash = inputs["price"] * (1 + inputs["entry_cost_rate"])
    rows = []
    for family in ("cases", "sensitivities"):
        for name, case in prior[family].items():
            for horizon, values in case["horizons"].items():
                years = int(horizon)
                # The prior exit receipt already includes exit dealing costs.
                receipt = values["net_exit_cash_per_share"]
                cagr = (receipt / entry_cash) ** (1 / years) - 1
                prior_cagr_check = (
                    receipt / values["entry_cash_per_share"]
                ) ** (1 / years) - 1
                assert abs(prior_cagr_check - values["cagr"]) < 1e-14
                scalar_check = (1 + values["cagr"]) * (
                    prior["price"] / inputs["price"]
                ) ** (1 / years) - 1
                assert abs(cagr - scalar_check) < 1e-14
                rows.append({
                    "family": family,
                    "case": name,
                    "years": years,
                    "exit_owner_cash_multiple": values["exit_owner_cash_multiple"],
                    "old_price": prior["price"],
                    "new_price": inputs["price"],
                    "entry_cash_per_share": entry_cash,
                    "unchanged_net_exit_cash_per_share": receipt,
                    "old_cagr": values["cagr"],
                    "new_cagr": cagr,
                    "unchanged_funding_equity_cr": values["funding_equity_total"],
                    "fixed_share_count_including_hypothetical_rescue_cr": case[
                        "annual"
                    ][years - 1]["ending_shares_cr"],
                    "reverse_price_10pct": values["reverse_price_10pct"],
                    "reverse_price_12pct": values["reverse_price_12pct"],
                    "reverse_price_15pct": values["reverse_price_15pct"],
                    "price_cushion_to_12pct_reference_inr": (
                        values["reverse_price_12pct"] - inputs["price"]
                    ),
                    "price_cushion_to_12pct_reference_fraction": (
                        values["reverse_price_12pct"] / inputs["price"] - 1
                    ),
                })
    assert len(rows) == 24
    return {
        "assessment_date_ist": inputs["assessment_date_ist"],
        "price": inputs["price"],
        "price_date": inputs["price_date"],
        "security": inputs["security"],
        "isin": inputs["isin"],
        "runtime": platform.python_version(),
        "classification": "DEPENDENT_FIXED_RECEIPT_PRICE_SENSITIVITY",
        "change_contract": inputs["change_contract"],
        "inherited_result_sha256": inputs["inherited_sha256"],
        "old_reference_date": prior["price_date"],
        "old_reference_price": prior["price"],
        "prior_fixed_analytical_multiple": prior["entry"][
            "current_entry_owner_cash_multiple"
        ],
        "scenario_probabilities": None,
        "new_operating_paths_executed": 0,
        "fixed_cash_paths_repriced": 12,
        "horizon_rows": rows,
        "limitations": [
            "No rolled-forward cash or debt balance, new operating forecast or calendar aging.",
            "The earlier 16.19129883x terminal convention is fixed, not the multiple recalculated at 650.20.",
            "Stress receipts retain old hypothetical rescue issuance prices and share counts. Funding availability is unproven.",
            "Both dealing costs are included. Personal taxes are excluded.",
            "No annual investor distribution is modeled. Surplus cash accumulates at zero yield and is valued at exit.",
            "A very small excess over a chosen return comparison is not robust valuation headroom.",
        ],
    }, rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=HERE)
    args = parser.parse_args()
    result, rows = build()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    with (args.output_dir / "receipt-sensitivity.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(row["case"], row["years"], round(100 * row["new_cagr"], 4),
              "funding_cr", round(row["unchanged_funding_equity_cr"], 4))


if __name__ == "__main__":
    main()
