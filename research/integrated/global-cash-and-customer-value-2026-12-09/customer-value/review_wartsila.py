"""Independent cash-ledger reconstruction, without importing the author's code.

Run under CPython 3.12.14 with --case-dir PATH --output NEW_PATH.
The output is dependent arithmetic review, not independent investment validation.
"""

import argparse
import copy
import csv
import hashlib
import json
import math
import platform
from pathlib import Path


def root_of_cash_flows(flows):
    def value(rate):
        return sum(amount * (1 + rate) ** (-i) for i, amount in enumerate(flows))
    left, right = -0.999, 10.0
    assert value(left) > 0 and value(right) < 0
    for _ in range(160):
        middle = (left + right) / 2
        if value(middle) > 0:
            left = middle
        else:
            right = middle
    return (left + right) / 2


def reconstruct(data, case, overrides, label):
    assumptions = dict(data["shared_assumptions"], **overrides)
    reference, reported = data["reference"], data["reported"]
    base_sales = reported["marine_ttm_revenue"] + reported["energy_ttm_revenue"]
    core_ebit = (
        reported["marine_ttm_revenue"] * reported["marine_indicative_post_ifrs18_margin"]
        + reported["energy_ttm_revenue"] * reported["energy_indicative_post_ifrs18_margin"]
    )
    cash_ebit = core_ebit + assumptions["rou_depreciation_base"] - assumptions["cash_lease_base"]
    initial_equity = reference["price"] * reference["shares_million"]
    multiple = (initial_equity + reported["nonlease_financial_debt_september30"]) / cash_ebit

    def capital_spend(sales, increment, program):
        maintenance = sales * assumptions["maintenance_capex_floor_revenue_ratio"]
        return max(
            sales * case["capex_revenue_ratio"],
            maintenance + program,
            maintenance + max(0, increment) / assumptions["incremental_fixed_asset_sales_productivity"],
        )

    records = []
    marine, energy = reported["marine_ttm_revenue"], reported["energy_ttm_revenue"]
    cash = reported["cash_excluding_held_for_sale_september30"]
    shares = reference["shares_million"]
    failure = None
    for period in range(1, 11):
        i = period - 1
        prior_sales = marine + energy
        marine = marine * (1 + case["marine_growth"][i])
        energy = energy * (1 + case["energy_growth"][i])
        sales = marine + energy
        increment = sales - prior_sales
        op = marine * case["marine_margin"][i] + energy * case["energy_margin"][i]
        rou = assumptions["rou_depreciation_base"] * (1 + assumptions["lease_growth_rate"]) ** period
        rent = assumptions["cash_lease_base"] * (1 + assumptions["lease_growth_rate"]) ** period
        adjusted_op = op + rou - rent
        interest = reported["nonlease_financial_debt_september30"] * assumptions["debt_interest_rate_year1"] if period == 1 else 0
        taxable = adjusted_op - interest
        tax = max(0, taxable) * assumptions["tax_rate"]
        minority = max(0, taxable - tax) * assumptions["noncontrolling_cash_share_rate"]
        profit = taxable - tax - minority
        da = sales * assumptions["nonlease_depreciation_revenue_ratio"]
        investment = capital_spend(sales, increment, assumptions["strategic_capex_floor"][i])
        working_capital = max(0, increment) * assumptions["incremental_working_capital_rate"]
        ordinary_cash = profit + da - investment - working_capital
        principal = assumptions["all_nonlease_debt_repayment_year1"] if period == 1 else 0
        fee = principal * assumptions["debt_early_retirement_fee_rate"]
        available_flow = ordinary_cash - case["advance_runoff"][i] - case["warranty_cash_above_normal"][i] - case["valo_cash_support"][i] - principal - fee
        before_payout = cash + available_flow
        reserve = max(assumptions["minimum_cash_floor_absolute"], sales * assumptions["minimum_cash_floor_revenue_ratio"])
        target_dividend = max(0, profit) * assumptions["ordinary_payout_rate"]
        dividend = max(0, min(target_dividend, before_payout - reserve))
        closing = before_payout - dividend
        shares *= 1 + assumptions["future_share_dilution_rate"]
        row = {
            "scenario": label, "year": period,
            "marine_revenue": marine, "energy_revenue": energy, "revenue": sales,
            "revenue_increment": increment, "marine_ebit_margin": case["marine_margin"][i],
            "energy_ebit_margin": case["energy_margin"][i], "post_ifrs18_ebit": op,
            "rou_depreciation_addback": rou, "cash_lease_principal_and_interest": rent,
            "ebit_after_cash_rent": adjusted_op, "nonlease_interest": interest,
            "cash_tax": tax, "noncontrolling_cash_claim": minority,
            "normalized_owner_profit": profit, "nonlease_depreciation_addback": da,
            "total_cash_capex": investment, "growth_working_capital": working_capital,
            "advance_runoff": case["advance_runoff"][i], "additional_warranty_cash": case["warranty_cash_above_normal"][i],
            "valo_cash_support": case["valo_cash_support"][i], "nonlease_debt_repaid": principal,
            "debt_fee": fee, "recurring_owner_cash_before_opening_claims": ordinary_cash,
            "owner_cash_after_all_modeled_uses": available_flow,
            "opening_cash": cash, "cash_before_dividend": before_payout,
            "minimum_operating_cash": reserve, "desired_dividend": target_dividend,
            "dividend_paid": dividend, "dividend_shortfall": target_dividend - dividend,
            "closing_cash": closing, "shares_million": shares,
            "dividend_per_share": dividend / shares,
            "reserve_gap_before_payout": max(0, reserve - before_payout),
            "cash_identity_residual": closing - cash - available_flow + dividend,
        }
        records.append(row)
        if before_payout < reserve - 1e-8:
            failure = {"year": period, "additional_cash_required": reserve - before_payout}
            break
        cash = closing
    horizons = {}
    for horizon in (5, 10):
        if len(records) < horizon or (failure and failure["year"] <= horizon):
            horizons[str(horizon)] = {"cash_irr": None, "alternative_irr": None}
            continue
        final = records[horizon - 1]
        growth = assumptions["terminal_growth_rate"]
        revenue = final["revenue"] * (1 + growth)
        increment = revenue - final["revenue"]
        ebit = final["post_ifrs18_ebit"] * (1 + growth)
        rou = final["rou_depreciation_addback"] * (1 + assumptions["lease_growth_rate"])
        rent = final["cash_lease_principal_and_interest"] * (1 + assumptions["lease_growth_rate"])
        profit = (ebit + rou - rent) * (1 - assumptions["tax_rate"]) * (1 - assumptions["noncontrolling_cash_share_rate"])
        da = revenue * assumptions["nonlease_depreciation_revenue_ratio"]
        capex = capital_spend(revenue, increment, 0)
        wc = increment * assumptions["incremental_working_capital_rate"]
        floor = max(assumptions["minimum_cash_floor_absolute"], revenue * assumptions["minimum_cash_floor_revenue_ratio"])
        reserve_increment = max(0, floor - final["minimum_operating_cash"])
        owner_cash = profit + da - capex - wc - reserve_increment
        surplus = max(0, final["closing_cash"] - final["minimum_operating_cash"])
        equity = owner_cash * assumptions["terminal_owner_cash_multiple"] + surplus
        alternative_equity = final["ebit_after_cash_rent"] * multiple + surplus
        dividends = [row["dividend_per_share"] for row in records[:horizon]]
        exit_factor = (1 - reference["exit_cost_rate"]) / final["shares_million"]
        initial = -reference["price"] * (1 + reference["entry_cost_rate"])
        flows = [initial] + dividends[:]
        alternative = [initial] + dividends[:]
        flows[-1] += equity * exit_factor
        alternative[-1] += alternative_equity * exit_factor
        cash_irr = root_of_cash_flows(flows)
        entries = {
            str(rate): sum(amount / (1 + rate) ** t for t, amount in enumerate(flows[1:], 1)) / (1 + reference["entry_cost_rate"])
            for rate in (0.10, 0.12, 0.15)
        }
        grid = {}
        for terminal_multiple in (16.0, 20.0, 24.0):
            variant = [initial] + dividends[:]
            variant[-1] += (owner_cash * terminal_multiple + surplus) * exit_factor
            grid[str(terminal_multiple)] = root_of_cash_flows(variant)
        horizons[str(horizon)] = {
            "cash_irr": cash_irr, "alternative_irr": root_of_cash_flows(alternative),
            "terminal_growth": growth, "next_year_revenue": revenue,
            "next_year_owner_profit": profit, "next_year_nonlease_depreciation": da,
            "next_year_total_cash_capex": capex, "next_year_growth_working_capital": wc,
            "next_year_operating_cash_increment": reserve_increment,
            "sustainable_next_year_owner_cash": owner_cash,
            "sustainable_next_year_owner_cash_per_share": owner_cash / final["shares_million"],
            "terminal_equity_value": equity, "terminal_excess_cash": surplus,
            "terminal_equity_per_share_before_cost": equity / final["shares_million"],
            "cash_receipts_per_initial_share": flows,
            "alternative_cash_receipts_per_initial_share": alternative,
            "entry_references_for_illustrative_returns": entries,
            "cash_multiple_grid_irr": grid,
            "terminal_share_of_undiscounted_receipts": equity * exit_factor / sum(flows[1:]),
            "usd_irr_constant_fx": cash_irr,
            "usd_irr_if_eur_depreciates_2pct_annually": (1 + cash_irr) * 0.98 - 1,
            "usd_irr_if_eur_appreciates_2pct_annually": (1 + cash_irr) * 1.02 - 1,
        }
    return {"funded": failure is None, "failure": failure, "annual": records, "horizons": horizons}


def run(case_dir):
    inputs = json.loads((case_dir / "inputs.json").read_text())
    author = json.loads((case_dir / "results.json").read_text())
    definitions = {name: (case, {}) for name, case in inputs["scenarios"].items()}
    working = inputs["scenarios"]["working"]
    flat = copy.deepcopy(working)
    flat["marine_margin"] = [inputs["reported"]["marine_indicative_post_ifrs18_margin"]] * 10
    flat["energy_margin"] = [inputs["reported"]["energy_indicative_post_ifrs18_margin"]] * 10
    capital = copy.deepcopy(working)
    capital["capex_revenue_ratio"] = 0.05
    advances = copy.deepcopy(working)
    advances["advance_runoff"] = [700, 400, 300] + [0] * 7
    shock = copy.deepcopy(inputs["scenarios"]["adverse"])
    shock["advance_runoff"] = [1900] + [0] * 9
    shock["warranty_cash_above_normal"] = [300] + [0] * 9
    shock["valo_cash_support"] = [150] + [0] * 9
    definitions.update({
        "working_flat_margins": (flat, {}),
        "working_capex_5pct_and_productivity_4": (capital, {"incremental_fixed_asset_sales_productivity": 4.0}),
        "working_full_280m_program_remaining": (working, {"strategic_capex_floor": [130, 100, 50] + [0] * 7}),
        "working_additional_uncompensated_dilution_025pct": (working, {"future_share_dilution_rate": 0.0025}),
        "working_advance_runoff_1400m": (advances, {}),
        "capital_cycle_funding_shock": (shock, {}),
    })
    expected = {**author["core"], **author["dependent_sensitivities"]}
    assert definitions.keys() == expected.keys()
    cases = {name: reconstruct(inputs, scenario, overrides, name) for name, (scenario, overrides) in definitions.items()}
    errors, comparisons = [], []

    def compare(want, got, path):
        if isinstance(want, dict):
            for key, value in want.items():
                if key not in got:
                    errors.append({"path": path + "/" + key, "error": "missing"})
                else:
                    compare(value, got[key], path + "/" + key)
        elif isinstance(want, list):
            if len(want) != len(got):
                errors.append({"path": path, "error": "length"})
            for i, (a, b) in enumerate(zip(want, got)):
                compare(a, b, f"{path}/{i}")
        elif isinstance(want, (float, int)) and not isinstance(want, bool):
            difference = abs(want - got)
            comparisons.append(difference)
            if not math.isclose(want, got, rel_tol=1e-11, abs_tol=1e-8):
                errors.append({"path": path, "rebuilt": want, "author": got})
        elif want != got:
            errors.append({"path": path, "rebuilt": want, "author": got})

    for name, rebuilt in cases.items():
        compare(rebuilt, expected[name], name)
    with (case_dir / "annual_ledger.csv").open() as source:
        csv_rows = list(csv.DictReader(source))
    rebuilt_rows = [row for case in cases.values() for row in case["annual"]]
    assert len(csv_rows) == len(rebuilt_rows)
    for i, (row, saved) in enumerate(zip(rebuilt_rows, csv_rows)):
        converted = {key: (value if key == "scenario" else float(value)) for key, value in saved.items()}
        compare(row, converted, f"annual_csv/{i}")
    hashes = {name: hashlib.sha256((case_dir / name).read_bytes()).hexdigest() for name in ("inputs.json", "calculate.py", "results.json", "annual_ledger.csv")}
    return {
        "assessment_date": "2026-12-09", "runtime": platform.python_version(),
        "scope": "Independent reconstruction of one author's three conditional cases and six dependent sensitivities. No independent market trials or validation evidence.",
        "author_file_sha256": hashes,
        "review_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "passed": not errors, "numeric_comparisons": len(comparisons),
        "maximum_absolute_numeric_difference": max(comparisons), "errors": errors,
        "core_annual_rows": sum(len(cases[name]["annual"]) for name in inputs["scenarios"]),
        "dependent_annual_rows_including_failure": sum(len(cases[name]["annual"]) for name in cases if name not in inputs["scenarios"]),
        "independent_market_trials": 0, "independent_validation_evidence_increment": 0,
        "rebuilt_cases": cases,
    }


if __name__ == "__main__":
    assert platform.python_version() == "3.12.14", platform.python_version()
    parser = argparse.ArgumentParser()
    parser.add_argument("--case-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists(), "Preserve prior review executions, choose a new output path"
    result = run(args.case_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("rebuilt_cases", "author_file_sha256", "review_script_sha256")}, indent=2))
    if not result["passed"]:
        raise SystemExit(1)
