#!/usr/bin/env python3
"""Reproduce explicitly illustrative FX and valuation arithmetic, offline."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def calculate(inputs):
    fx = inputs["illustrative_currency"]
    multiple = inputs["illustrative_multiple"]
    return {
        "assessment_date_ist": inputs["assessment_date_ist"],
        "scope": inputs["scope"],
        "index_snapshot_date": inputs["index_snapshot_date"],
        "indices": inputs["indices"],
        "currency_illustrations": [
            {
                "annual_usd_asset_return": fx["annual_usd_asset_return"],
                "annual_change_in_inr_per_usd": change,
                "annual_inr_asset_return": (1 + fx["annual_usd_asset_return"]) * (1 + change) - 1,
            }
            for change in fx["annual_change_in_inr_per_usd"]
        ],
        "multiple_illustrations": [
            {
                "annual_eps_growth": multiple["annual_eps_growth"],
                "years": multiple["years"],
                "entry_pe": multiple["entry_pe"],
                "exit_pe": exit_pe,
                "price_cagr_excluding_dividends": (1 + multiple["annual_eps_growth"])
                * (exit_pe / multiple["entry_pe"]) ** (1 / multiple["years"]) - 1,
            }
            for exit_pe in multiple["exit_pe_cases"]
        ],
        "interpretation": "Arithmetic identities. No source supplies these scenario assumptions or their probability. Index data are displayed, not converted into return forecasts.",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    inputs = json.loads((ROOT / "inputs.json").read_text())
    output = json.dumps(calculate(inputs), indent=2, ensure_ascii=False) + "\n"
    path = ROOT / "results.json"
    if args.check:
        assert path.read_text() == output, "Outlook arithmetic differs from committed output"
        print("Outlook: dated index panel and six illustrative FX/multiple calculations reproduced")
    else:
        path.write_text(output)
        print(path)


if __name__ == "__main__":
    main()
