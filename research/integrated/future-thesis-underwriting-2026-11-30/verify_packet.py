#!/usr/bin/env python3
"""Reproduce the published illustrations and check owner-cash identities.

This checks arithmetic, funding identities and artifact consistency. It does
not validate operating assumptions, probabilities or investment performance.
Published numerical artifacts use Python 3.12.14. Originals are never mutated.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def close(observed, expected, label):
    if not math.isclose(observed, expected, rel_tol=1e-9, abs_tol=1e-6):
        raise AssertionError(f"{label}: {observed} != {expected}")


def check_irr(price, dividends, terminal, rate):
    residual = -price + sum(value / (1 + rate) ** year
                            for year, value in enumerate(dividends, 1))
    residual += terminal / (1 + rate) ** len(dividends)
    close(residual, 0.0, "Investor cash-flow present value")


def check_industrial(packet, prices):
    inputs = read(packet / "industrial/assumptions.json")
    output = read(packet / "industrial/scenario_results.json")
    count = 0
    for symbol, company in output["companies"].items():
        spec = inputs["companies"][symbol]
        close(company["reference_price"], prices[symbol], "NSE price identity")
        shares = spec["model_diluted_shares"] / 10_000_000
        for scenario in company["scenarios"].values():
            rows = scenario["annual_paths"]
            prior_cash = spec["opening_liquid_assets_after_known_actions_cr"]
            prior_debt = spec.get("opening_financial_debt_cr", 0.0)
            for row in rows:
                close(row["cash_cr"], prior_cash + row["free_cash_after_reinvestment_cr"]
                      - row["dividend_cr"] + row["new_debt_cr"] - row["debt_repaid_cr"],
                      "Industrial annual cash")
                close(row["financial_debt_cr"], prior_debt + row["new_debt_cr"]
                      - row["debt_repaid_cr"], "Industrial annual debt")
                assert row["cash_cr"] >= row["operating_cash_reserve_cr"] - 1e-6
                close(row["dividend_per_share"], row["dividend_cr"] / shares,
                      "Industrial owner dividend")
                prior_cash, prior_debt = row["cash_cr"], row["financial_debt_cr"]
                count += 1
            for value in scenario["comparisons"]:
                horizon = value["horizon_years"]
                row = rows[horizon - 1]
                terminal = max(0.0, max(0.0, row["operating_nopat_cr"])
                               * value["exit_ev_to_operating_nopat"] + row["cash_cr"]
                               - row["operating_cash_reserve_cr"] - row["financial_debt_cr"])
                close(value["terminal_price"], terminal / shares, "Industrial terminal owner value")
                dividends = [x["dividend_per_share"] for x in rows[:horizon]]
                check_irr(spec["reference_price"], dividends, value["terminal_price"],
                          value["annualized_total_return"])
                for target, entry in value["entry_price_for_return_sensitivity"].items():
                    check_irr(entry, dividends, value["terminal_price"], float(target) / 100)
    return count


def check_specialist(packet, prices):
    inputs = read(packet / "specialist/scenario_assumptions.json")
    output = read(packet / "specialist/scenario_results.json")
    with (packet / "specialist/scenario_cashflows.csv").open(newline="") as stream:
        raw = list(csv.DictReader(stream))
    count = 0
    for symbol, company in output["companies"].items():
        spec = inputs["companies"][symbol]
        close(company["reference_price"], prices[symbol], "NSE price identity")
        for name, comparisons in company["scenarios"].items():
            rows = [{k: float(v) for k, v in row.items()
                     if k not in {"symbol", "scenario"} and v != ""}
                    for row in raw if row["symbol"] == symbol and row["scenario"] == name]
            assert len(rows) == 10
            shares = spec["shares_crore"]
            for row in rows:
                close(row["cash_end"], row["cash_start"] + row["free_cash_before_financing"]
                      + row["debt_draw"] + row["equity_net"] - row["debt_repayment"]
                      - row["dividend"], "Specialist annual cash")
                close(row["debt_end"], row["debt_start"] + row["debt_draw"]
                      - row["debt_repayment"], "Specialist annual debt")
                close(row["shares_end_crore"], shares + row["new_shares_crore"],
                      "Specialist new shareholder claims")
                shares = row["shares_end_crore"]
                assert row["cash_end"] >= row["minimum_cash"] - 1e-6
                count += 1
            for horizon, value in comparisons.items():
                n = int(horizon)
                row = rows[n - 1]
                terminal = max(0.0, row["nopat"] * value["exit_nopat_multiple"]
                               + max(0.0, row["cash_end"] - row["minimum_cash"])
                               - row["debt_end"]) / row["shares_end_crore"]
                close(value["exit_price_per_share"], terminal, "Specialist terminal owner value")
                dividends = [r["dividend_per_share"] for r in rows[:n]]
                check_irr(spec["reference_price"], dividends, terminal, value["annualized_return"])
                for target, entry in value["price_for_annual_return"].items():
                    check_irr(entry, dividends, terminal, float(target) / 100)
    return count


def check_netweb(packet, prices):
    inputs = read(packet / "technology/netweb_assumptions.json")
    output = read(packet / "technology/netweb_scenario_results.json")
    ref = inputs["reference"]
    close(output["reference_price"], prices["NETWEB"], "NSE price identity")
    count = 0
    for scenario in output["scenarios"].values():
        cash, debt, shares = ref["available_cash"], ref["initial_debt_including_leases"], ref["diluted_shares_crore"]
        rows = scenario["annual_cash_bridge"]
        for row in rows:
            net_raise = row["gross_equity_raise"] - row["equity_issue_fees"]
            close(row["cash"], cash + row["cash_generated"] + row["debt_draw"]
                  + net_raise - row["debt_repaid"], "Netweb annual cash")
            close(row["debt"], debt + row["debt_draw"] - row["debt_repaid"], "Netweb annual debt")
            close(row["shares_crore"], shares + row["new_shares_crore"], "Netweb new shareholder claims")
            assert row["cash"] >= row["minimum_cash"] - 1e-6
            cash, debt, shares = row["cash"], row["debt"], row["shares_crore"]
            count += 1
        for value in scenario["exit_valuation"]:
            n = value["year"]
            row = rows[n - 1]
            terminal = max(0.0, row["nopat"] * value["operating_earnings_multiple"]
                           + max(0.0, row["cash"] - row["minimum_cash"]) - row["debt"])
            close(value["terminal_share_price"], terminal / row["shares_crore"], "Netweb terminal owner value")
            check_irr(ref["price"], [0.0] * n, value["terminal_share_price"],
                      value["annualized_shareholder_return"])
    for value in output["reverse_valuation"]:
        if value.get("status") == "solved":
            close(value["achieved_annual_return"], value["selected_annual_return"], "Netweb reverse growth")
    return count


def main():
    assert sys.version_info[:3] == (3, 12, 14), sys.version
    prices = {row["TckrSymb"]: float(row["ClsPric"])
              for row in read(ROOT / "market/official_prices_20261127.json")["selected_rows"]}
    groups = [
        ("industrial", "calculate_scenarios.py", ["scenario_results.json", "annual_paths.csv", "scenario_comparison.csv"]),
        ("specialist", "calculate_scenarios.py", ["scenario_results.json", "scenario_cashflows.csv", "scenario_tables.md"]),
        ("technology", "calculate_netweb.py", ["netweb_scenario_results.json", "netweb_annual_cash_bridge.csv", "netweb_scenario_table.md"]),
    ]
    with tempfile.TemporaryDirectory(prefix="future-underwriting-check-") as folder:
        packet = Path(folder) / "packet"
        shutil.copytree(ROOT, packet, ignore=shutil.ignore_patterns("__pycache__"))
        for lane, script, artifacts in groups:
            subprocess.run([sys.executable, str(packet / lane / script)],
                           check=True, capture_output=True, text=True)
            for artifact in artifacts:
                expected, actual = ROOT / lane / artifact, packet / lane / artifact
                if artifact.endswith(".json"):
                    assert read(expected) == read(actual), artifact
                else:
                    assert expected.read_bytes() == actual.read_bytes(), artifact
        rows = check_industrial(packet, prices) + check_specialist(packet, prices) + check_netweb(packet, prices)
    print(f"Five company models reproduced. {rows} annual funding rows and shareholder value identities checked.")
    print("Numerical consistency only. No independent investment-validation evidence created.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
