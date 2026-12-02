#!/usr/bin/env python3
"""Targeted independent review of Pricol's frozen conditional funding model.

Writes only review-results.json beside this reviewer script. The two additional
operating sensitivities use the author's calculation functions and are dependent
counterfactuals, not independent forecast trials or empirical validation.
"""

from __future__ import annotations

import copy
import csv
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
CASE = HERE.parent / "pricol"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def independent_irr(flows: list[float]) -> float:
    def npv(rate: float) -> float:
        return sum(cf / (1 + rate) ** t for t, cf in enumerate(flows))

    low, high = -0.99, 1.0
    while npv(high) > 0:
        high *= 2
    for _ in range(160):
        mid = (low + high) / 2
        if npv(mid) > 0:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def main() -> None:
    frozen_names = ("inputs.json", "calculate.py", "results.json", "annual_ledger.csv", "valuation_grid.csv")
    before = {name: sha(CASE / name) for name in frozen_names}
    data = json.loads((CASE / "inputs.json").read_text())
    authored = json.loads((CASE / "results.json").read_text())
    assert before["inputs.json"] == authored["input_sha256"]
    rows = list(csv.DictReader((CASE / "annual_ledger.csv").open()))
    maximum_cash_error = maximum_debt_error = 0.0
    issuance_rows = []
    for row in rows:
        def value(key: str) -> float:
            return float(row[key])

        expected_cash = (
            value("opening_cash") + value("ebitda_after_cash_lease")
            - value("separation_one_time_cash") - value("cash_tax")
            - value("cash_interest") - value("incremental_nwc") - value("total_capex")
            - value("scheduled_debt_repayment") + value("debt_draw")
            + value("gross_equity_raised") - value("equity_fees")
            - value("additional_debt_repayment") - value("dividend_cash")
        )
        expected_debt = value("opening_debt") + value("debt_draw") - value("scheduled_debt_repayment") - value("additional_debt_repayment")
        maximum_cash_error = max(maximum_cash_error, abs(expected_cash - value("closing_cash")))
        maximum_debt_error = max(maximum_debt_error, abs(expected_debt - value("closing_debt")))
        assert abs(value("new_shares_crore") - value("gross_equity_raised") / value("hypothetical_issue_price")) < 1e-9
        assert abs(value("dividend_per_original_share") - value("dividend_cash") / value("shares_crore")) < 1e-9
        if row["case"] == "working" and value("gross_equity_raised") > 1e-6:
            issuance_rows.append({"entity": row["entity"], "year": int(row["year"]), "gross_equity_crore": value("gross_equity_raised"), "issue_price_inr": value("hypothetical_issue_price"), "new_shares_crore": value("new_shares_crore")})
    assert maximum_cash_error < 1e-7 and maximum_debt_error < 1e-7

    # Import without running main and without writing bytecode into the author's lane.
    spec = importlib.util.spec_from_file_location("pricol_review_target", CASE / "calculate.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    working = next(case for case in data["cases"] if case["name"] == "working")
    entities = {name: module.project_entity(data, working, name, data["allocations"][0]) for name in ("autotech", "retained")}
    baseline = {}
    terminal_cash_alternative = {}
    for years in (5, 10):
        value = module.valuation(data, entities, years, data["terminal_central_illustration"])
        original = authored["cases"]["working"]["horizons"][str(years)]["central_illustration"]
        assert math.isclose(value["annual_irr"], original["annual_irr"], abs_tol=1e-12)
        assert math.isclose(independent_irr(value["cashflows"]), original["annual_irr"], abs_tol=1e-12)
        baseline[str(years)] = {"irr": value["annual_irr"], "terminal_per_original_share_inr": value["terminal_per_original_share"], "terminal_share_of_undiscounted_receipts": value["terminal_share_of_undiscounted_receipts"]}
        mincash_per_share = sum(rows[years - 1]["minimum_cash"] / rows[years - 1]["shares_crore"] for rows in entities.values())
        revised_flows = value["cashflows"].copy()
        revised_flows[-1] -= mincash_per_share
        terminal_cash_alternative[str(years)] = {"minimum_operating_cash_excluded_per_original_share_inr": mincash_per_share, "irr": independent_irr(revised_flows)}

    growth = {}
    for name in ("autotech", "retained"):
        opening = sum(working[name]["opening_annual_revenue_proxy"].values())
        growth[name] = {
            "opening_revenue_proxy_crore": opening,
            "year_one_revenue_crore": entities[name][0]["revenue"],
            "year_five_revenue_crore": entities[name][4]["revenue"],
            "first_five_year_cagr": (entities[name][4]["revenue"] / opening) ** 0.2 - 1,
            "year_ten_revenue_crore": entities[name][9]["revenue"],
            "ten_year_cagr": (entities[name][9]["revenue"] / opening) ** 0.1 - 1,
        }

    sensitivities = []
    flat = copy.deepcopy(working)
    for name in ("autotech", "retained"):
        flat[name]["ebitda_margin"] = [copy.deepcopy(flat[name]["ebitda_margin"][0]) for _ in range(10)]
    stressed = copy.deepcopy(working)
    for name in ("autotech", "retained"):
        for year in stressed[name]["ebitda_margin"]:
            for segment in year:
                year[segment] -= 0.02
    for label, case, multiples, explanation in (
        ("freeze_each_segment_margin_at_year_one", flat, data["terminal_central_illustration"], "Retains working revenue, capital and funding rules, removes modeled margin expansion. Not an independent operating forecast."),
        ("margin_minus_2pp_and_lower_exit_multiples", stressed, {"autotech": 12, "retained": 10}, "Combines the author's two-percentage-point margin stress with the low end of its exit grid. Dependent joint sensitivity, not a forecast or empirical observation."),
    ):
        projected = {name: module.project_entity(data, case, name, data["allocations"][0]) for name in ("autotech", "retained")}
        outcomes = {}
        for years in (5, 10):
            value = module.valuation(data, projected, years, multiples)
            if value.get("cashflows"):
                assert math.isclose(independent_irr(value["cashflows"]), value["annual_irr"], abs_tol=1e-12)
            outcomes[str(years)] = {"status": value["status"], "irr": value["annual_irr"], "terminal_per_original_share_inr": value["terminal_per_original_share"]}
        sensitivities.append({"name": label, "classification": "DEPENDENT_CONDITIONAL_SENSITIVITY", "explanation": explanation, "terminal_multiples": multiples, "outcomes": outcomes})

    assert {name: sha(CASE / name) for name in frozen_names} == before
    result = {
        "scope": "Independent targeted code, ownership and funding review. The scenario sensitivities remain dependent on the author's operating model and assumptions.",
        "runtime": sys.version.split()[0],
        "reviewed_baseline_hashes": before,
        "baseline_files_unchanged": True,
        "ledger_rows_checked": len(rows),
        "maximum_cash_reconciliation_error_crore": maximum_cash_error,
        "maximum_debt_reconciliation_error_crore": maximum_debt_error,
        "working_issuance_timing": issuance_rows,
        "working_growth": growth,
        "baseline_returns_reproduced": baseline,
        "terminal_cash_basis_sensitivity": {"classification": "DEPENDENT_ACCOUNTING_CONVENTION_SENSITIVITY", "description": "Subtracts only required minimum cash from the terminal equity addition, leaving surplus cash and all other assumptions unchanged. Addresses valuation convention, not demonstrated error.", "outcomes": terminal_cash_alternative},
        "dependent_operating_sensitivities": sensitivities,
        "review_decision": "NO_BLOCKING_ARITHMETIC_OR_OWNERSHIP_ERROR_FOUND. CONDITIONAL_ACTIVE_UNDERWRITING_SUPPORTED. FINANCING_AND_OPERATING_EVIDENCE_GATES_REMAIN.",
    }
    (HERE / "review-results.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"review_decision": result["review_decision"], "baseline_returns": baseline, "dependent_sensitivities": sensitivities}, indent=2))


if __name__ == "__main__":
    main()
