#!/usr/bin/env python3
"""Reproduce current illustrations and independently check owner cash identities.

No web access or mutation of published files. Checks arithmetic, not forecast
accuracy, source truth, investment skill or the availability of future funding.
"""
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text())


def close(actual, expected, label):
    if not math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-6):
        raise AssertionError(f"{label}: {actual} != {expected}")


def investor_identity(price, dividends, terminal, rate):
    assert rate is not None and rate > -1
    value = sum(dividend / (1 + rate) ** year
                for year, dividend in enumerate(dividends, 1))
    value += terminal / (1 + rate) ** len(dividends)
    close(value, price, "Discounted investor cash flow")


def prudent(packet, prices):
    result = read(packet / "prudent/results.json")
    inputs = read(packet / "prudent/assumptions.json")["base"]
    close(result["price_inr"], prices["PRUDENT"], "Prudent NSE close")
    rows = result["annual_rows"]
    for row in rows:
        close(row["closing_aum_cr"], row["opening_aum_cr"]
              + row["net_external_flows_cr"] + row["market_movement_cr"], "AUM bridge")
        close(row["closing_eligible_cash_cr"], row["opening_eligible_cash_cr"]
              + row["free_cash_after_all_investment_cr"]
              + row["treasury_after_tax_income_cr"] + row["option_proceeds_cr"]
              - row["dividends_cr"], "Prudent cash bridge")
        close(row["ending_shares"], row["beginning_shares"] + row["option_new_shares"],
              "Prudent option ownership")
        close(row["dividend_per_share_inr"], row["dividends_cr"] * 1e7 / row["ending_shares"],
              "Prudent owner dividend")
        assert row["closing_eligible_cash_cr"] >= row["operating_cash_reserve_cr"]
        assert row["ordinary_debt_cr"] == 0 and row["nci_cr"] == 0
    for case in result["scenario_summaries"]:
        selected = [r for r in rows if r["scenario"] == case["scenario"]][:case["horizon_years"]]
        dividends = [r["dividend_per_share_inr"] for r in selected]
        last = selected[-1]
        terminal = (max(0, last["cash_owner_earnings_cr"]) * case["exit_multiple"]
                    + max(0, last["closing_eligible_cash_cr"] - last["operating_cash_reserve_cr"]))
        close(case["terminal_share_value_inr"], terminal * 1e7 / last["ending_shares"],
              "Prudent terminal owner value")
        investor_identity(inputs["price_inr"], dividends, case["terminal_share_value_inr"], case["owner_irr"])
        for rate, entry in case["entry_prices_by_illustrative_return"].items():
            investor_identity(entry, dividends, case["terminal_share_value_inr"], float(rate))
    return len(rows)


def control_print(packet, prices):
    result = read(packet / "discovery/control_print/results.json")
    inputs = read(packet / "discovery/control_print/assumptions.json")
    close(inputs["price"], prices["CONTROLPR"], "Control Print NSE close")
    count = 0
    for scenario in result["scenarios"].values():
        cash = result["opening_bridge"]["opening_spendable_cash"]
        debt = 0.0
        shares = inputs["issued_shares"]
        for row in scenario["annual"]:
            close(row["closing_cash"], cash + row["owner_fcf_before_funding"]
                  + row["new_bank_debt"] - row["bank_debt_repaid"]
                  + row["new_equity_gross"] - row["equity_issue_fees"]
                  - row["dividend_total"], "Control Print cash bridge")
            close(row["closing_bank_debt"], debt + row["new_bank_debt"] - row["bank_debt_repaid"],
                  "Control Print debt bridge")
            close(row["closing_shares"], shares + row["new_shares"], "Control Print funding dilution")
            close(row["dividend_per_share"], row["dividend_total"] * 1e7 / row["closing_shares"],
                  "Control Print owner dividend")
            assert row["closing_cash"] >= row["operating_cash_reserve"] - 1e-7
            cash, debt, shares = row["closing_cash"], row["closing_bank_debt"], row["closing_shares"]
            count += 1
        for horizon, value in scenario["horizons"].items():
            selected = scenario["annual"][:int(horizon)]
            last = selected[-1]
            terminal = max(0, last["core_exit_ev"] + last["incremental_exit_ev"]
                           + last["closing_cash"] - last["operating_cash_reserve"]
                           - last["closing_bank_debt"] - last["future_loss_reserve_at_exit"])
            close(value["terminal_price"], terminal * 1e7 / last["closing_shares"],
                  "Control Print terminal owner value")
            dividends = [r["dividend_per_share"] for r in selected]
            investor_identity(inputs["price"], dividends, value["terminal_price"], value["irr"])
            investor_identity(inputs["price"], dividends, last["constant_starting_multiple_price"],
                              value["constant_starting_multiple_irr"])
            for rate, entry in value["fair_price_by_required_return"].items():
                investor_identity(entry, dividends, value["terminal_price"], float(rate))
    return count


def garware(packet, prices):
    inputs = read(packet / "garware/price_inputs.json")
    result = read(packet / "garware/price_results.json")
    close(inputs["new_price"], prices["GRWRHITECH"], "Garware NSE close")
    for name, scenarios in result["scenarios"].items():
        for horizon, case in scenarios.items():
            dividends = inputs["scenarios"][name]["dividends_per_share"][:int(horizon)]
            investor_identity(inputs["new_price"], dividends, case["exit_price_per_share"], case["annualized_return"])
            investor_identity(inputs["old_price"], dividends, case["exit_price_per_share"], case["previous_annual_return"])
    return 8


def rainbow(packet, prices):
    result = read(packet / "rainbow/results.json")
    inputs = read(packet / "rainbow/assumptions.json")
    close(result["price"], prices["RAINBOW"], "Rainbow NSE close")
    close(sum(x["cwip_credit"] for x in inputs["projects"]),
          inputs["reference"]["group_cwip"], "Existing CWIP credited once")
    count = 0
    for model in result["models"].values():
        previous_debt = 0.0
        for row in model["annual"]:
            # An unfinanced requirement marks a failed path. It is not proceeds.
            cash = (row["cash_begin"] + row["owner_operating_cash"]
                    + row["cash_interest_after_tax"] - row["debt_interest_after_tax"]
                    - row["owner_maintenance_capex"] - row["owner_growth_capex"]
                    - row["put_buyout_cash"] - row["contingent_acquisition_cash"]
                    + row["stock_unit_exercise_cash"] + row["debt_borrowed"]
                    + row["equity_raised"] - row.get("equity_issuance_cost", 0)
                    - row["debt_repaid"] - row["dividends"])
            close(row["cash_end"], cash + row["unfinanced_requirement"], "Rainbow cash or recorded funding gap")
            close(row["financial_debt"], previous_debt + row["debt_borrowed"] - row["debt_repaid"],
                  "Rainbow debt bridge")
            previous_debt = row["financial_debt"]
            close(row["dividend_per_share"], row["dividends"] * 1e7 / row["shares"],
                  "Rainbow owner dividend")
            if row["unfinanced_requirement"] > 1e-6:
                assert row["funding_failed"]
            if not row["funding_failed"]:
                close(row["surplus_cash"], max(0, row["cash_end"] - row["minimum_operating_cash"]),
                      "Rainbow distributable surplus")
                cohorts = [c for c in model["cohorts"] if c["year"] == row["year"]]
                close(sum(c["revenue"] for c in cohorts), row["group_revenue"], "Rainbow revenue cohorts")
                close(sum(c["owner_nopat"] for c in cohorts), row["owner_operating_earnings"],
                      "Rainbow ownership economics")
            count += 1
    for value in result["summaries"]:
        model = result["models"][value["scenario"]]
        selected = model["annual"][:value["horizon"]]
        last = selected[-1]
        terminal = 0 if last["funding_failed"] else max(0,
            last["owner_operating_earnings"] * value["terminal_multiple"]
            + last["surplus_cash"] - last["financial_debt"] - last["put_liability_remaining_proxy"])
        close(value["terminal_price"], terminal * 1e7 / last["shares"], "Rainbow terminal owner value")
        dividends = [row["dividend_per_share"] for row in selected]
        investor_identity(result["price"], dividends, value["terminal_price"], value["annualized_shareholder_return"])
        for rate, entry in value["entry_values_by_return_percent"].items():
            investor_identity(entry, dividends, value["terminal_price"], float(rate) / 100)
    return count


def reproduce(packet, script, outputs):
    with tempfile.TemporaryDirectory(prefix="cohort-reproduction-") as directory:
        destination = Path(directory) / "packet"
        shutil.copytree(packet, destination)
        subprocess.run([sys.executable, str(destination / script)], check=True,
                       capture_output=True, text=True)
        for output in outputs:
            assert (destination / output).read_bytes() == (packet / output).read_bytes(), output


def main():
    assert sys.version_info[:3] == (3, 12, 14), sys.version
    prices = {r["TckrSymb"]: float(r["ClsPric"])
              for r in read(ROOT / "market/selected_prices_20261130.json")["rows"]}
    for script, outputs in [
        ("prudent/calculator.py", ["prudent/results.json", "prudent/annual_paths.csv"]),
        ("discovery/control_print/calculate.py", ["discovery/control_print/results.json", "discovery/control_print/annual_paths.csv"]),
        ("garware/reprice_garware.py", ["garware/price_results.json"]),
        ("rainbow/calculator.py", ["rainbow/results.json", "rainbow/annual_paths.csv", "rainbow/cohort_paths.csv"]),
    ]:
        reproduce(ROOT, script, outputs)
    counts = {"prudent_annual_rows": prudent(ROOT, prices),
              "control_print_annual_rows": control_print(ROOT, prices),
              "rainbow_annual_rows": rainbow(ROOT, prices),
              "garware_price_comparisons": garware(ROOT, prices)}
    print(json.dumps({"arithmetic_checks": counts,
                      "meaning": "Numerical reproduction only, no investment validation."}, sort_keys=True))


if __name__ == "__main__":
    main()
