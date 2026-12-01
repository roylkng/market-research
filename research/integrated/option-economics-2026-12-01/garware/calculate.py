#!/usr/bin/env python3
"""Dated Garware capacity sensitivity. Never rewrites the inherited model."""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent


def calculate() -> dict:
    spec = json.loads((ROOT / "assumptions.json").read_text())
    inherited = ROOT.parents[1] / spec["inherited_directory"]
    for name, expected in spec["inherited_sha256"].items():
        actual = hashlib.sha256((inherited / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Inherited artifact changed: {name}")
    loader = importlib.util.spec_from_file_location(
        "garware_prior_model", inherited / "calculate_scenarios.py"
    )
    if loader is None or loader.loader is None:
        raise ValueError("Cannot load the pinned inherited calculator")
    model = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(model)
    old = json.loads((inherited / "scenario_assumptions.json").read_text())["companies"]["GRWRHITECH"]
    prior_results = json.loads((inherited / "scenario_results.json").read_text())["companies"]["GRWRHITECH"]
    checked = 0
    for name, scenario in old["scenarios"].items():
        annual = model.simulate(old, scenario)
        for horizon in (5, 10):
            found = model.valuation(old, annual, horizon, scenario["exit_nopat_multiples"][str(horizon)])
            expected = prior_results["scenarios"][name][str(horizon)]
            if abs(found["annualized_return"] - expected["annualized_return"]) > 1e-12:
                raise ValueError(f"Published IRR did not reproduce: {name}/{horizon}")
            checked += 1

    company = copy.deepcopy(old)
    company["reference_price"] = spec["reference_price"]
    working = company["scenarios"]["working"]
    reserve = company["minimum_cash_pct_sales"] * company["ltm_sales"]
    current_multiple = (
        company["reference_price"] * company["shares_crore"]
        - max(0, company["usable_cash"] - reserve)
        + company["debt_including_leases"]
    ) / (company["normalized_ltm_ebit"] * (1 - company["tax_rate"]))

    def wrap(rows, exits):
        values = {}
        for horizon in (5, 10):
            standard = model.valuation(company, rows, horizon, exits[str(horizon)])
            lighter = model.valuation(company, rows, horizon, spec["less_compressed_exit_multiples"][str(horizon)])
            constant = model.valuation(company, rows, horizon, current_multiple)
            flows = [-company["reference_price"]] + [r["dividend_per_share"] for r in rows[:horizon]]
            flows[-1] += standard["exit_price_per_share"]
            residual = sum(c / (1 + standard["annualized_return"]) ** i for i, c in enumerate(flows))
            if abs(residual) > 1e-7:
                raise ValueError("IRR discounted-cash reconciliation failed")
            values[str(horizon)] = {
                "published_exit_multiple": standard,
                "less_compressed_exit_multiple": lighter,
                "constant_entry_multiple": constant,
                "irr_npv_residual_rupees": residual,
            }
        return {"annual_rows": rows, "horizons": values}

    paths = {}
    for name in ("working", "underwriting_guardrail"):
        scenario = company["scenarios"][name]
        paths["inherited_" + name] = wrap(model.simulate(company, scenario), scenario["exit_nopat_multiples"])

    for path in spec["envelope_paths"]:
        sales = company["ltm_sales"]
        cash, debt, shares = company["usable_cash"], company["debt_including_leases"], company["shares_crore"]
        wc = company["starting_core_working_capital"]
        rows = []
        for i in range(10):
            last_sales = sales
            revenue_envelope = spec["announced_project_revenue_envelope_cr_at_reference_mix"] * (1 + path["annual_price_mix_change"]) ** (i + 1)
            sales = min(last_sales * (1 + working["sales_growth"][i]), revenue_envelope)
            ebit = sales * working["ebit_margin"][i]
            depreciation = sales * working["depreciation_pct_sales"]
            wc_end = sales * working["core_working_capital_pct_sales"][i]
            delta_wc = wc_end - wc
            project_cash = spec["forward_growth_project_cash_cr"][i]
            total_capex = depreciation + project_cash
            financing = model.finance_year(cash, debt, shares, ebit, depreciation, total_capex, delta_wc, sales, company, working)
            rows.append({
                "year": i + 1,
                "sales": sales,
                "sales_growth": sales / last_sales - 1,
                "revenue_envelope": revenue_envelope,
                "price_mix_assumption": path["annual_price_mix_change"],
                "ebit_margin": working["ebit_margin"][i],
                "ebit": ebit,
                "depreciation": depreciation,
                "maintenance_capex": depreciation,
                "growth_project_cash": project_cash,
                "total_capex": total_capex,
                "core_working_capital": wc_end,
                "delta_working_capital": delta_wc,
                **financing,
            })
            cash, debt, shares, wc = financing["cash_end"], financing["debt_end"], financing["shares_end_crore"], wc_end
        if abs(sum(r["growth_project_cash"] for r in rows) - 330) > 1e-10:
            raise ValueError("Project cash allowance did not reconcile")
        paths[path["name"]] = wrap(rows, working["exit_nopat_multiples"])

    delta = {}
    for horizon in (5, 10):
        reference = paths["inherited_working"]["horizons"][str(horizon)]["published_exit_multiple"]["price_for_annual_return"]["10"]
        envelope = paths["announced_envelope_three_percent_price_mix"]["horizons"][str(horizon)]["published_exit_multiple"]["price_for_annual_return"]["10"]
        delta[str(horizon)] = {
            "working_pv_at_10pct": reference,
            "three_percent_envelope_pv_at_10pct": envelope,
            "difference_rupees": reference - envelope,
            "difference_as_fraction_of_working_pv": (reference - envelope) / reference,
            "meaning": "Difference between complete dependent counterfactuals, including changed sales, growth investment, distributions and terminal value. Not a separable option to add to either valuation and not demonstrated economic alpha.",
        }
    return {
        "assessment_date": spec["assessment_date"],
        "reference_price_date": spec["reference_price_date"],
        "reference_price": spec["reference_price"],
        "current_operating_ev_nopat": current_multiple,
        "units": "INR crore except per-share rupees, ratios and annual decimal returns",
        "paths": paths,
        "incremental_reinvestment_diagnostic": {
            "working_stable_margin_implied_incremental_nopat_return": 0.25 * 0.75 / (1 / 2.0 + 0.15 + 0.05),
            "lower_path_stable_margin_implied_incremental_nopat_return": 0.23 * 0.75 / (1 / 2.0 + 0.17 + 0.05),
            "definition": "Constant-margin algebra: incremental NOPAT per rupee of extra sales divided by modeled growth capex, core working capital and operating cash reserve per rupee. Excludes transition effects. These are implied assumptions, not measured project ROIC or audited capital returns.",
        },
        "difference_from_repeat_expansion_at_10pct": delta,
        "verification": {
            "published_prior_irrs_reproduced": checked,
            "pinned_prior_files": 3,
            "calculated_annual_rows": sum(len(v["annual_rows"]) for v in paths.values()),
            "cash_balances_and_financing_checked": True,
            "original_forecasts_or_prior_case_bytes_changed": False,
            "new_independent_trials": 0,
        },
        "limits": spec["limits"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="Write only this dated directory's results.json")
    args = parser.parse_args()
    output = json.dumps(calculate(), indent=2) + "\n"
    if args.write:
        (ROOT / "results.json").write_text(output)
    else:
        print(output, end="")
