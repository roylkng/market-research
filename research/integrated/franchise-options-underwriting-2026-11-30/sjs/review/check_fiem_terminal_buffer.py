#!/usr/bin/env python3
"""Narrow, read-only FIEM review following the terminal cash-buffer correction."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
REVIEW = Path(__file__).resolve().parent
FIEM = REVIEW.parent.parent / "fiem"
EXPECTED_RESULT = "2011308a410ba3041316d886c7b21c769ddd9ed3085feb4cb5269cee992ea95f"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert sha(FIEM / "results.json") == EXPECTED_RESULT
    a = json.loads((FIEM / "assumptions.json").read_text())
    r = json.loads((FIEM / "results.json").read_text())
    c = a["common"]
    spec = importlib.util.spec_from_file_location("fiem_reviewed_model", FIEM / "calculate.py")
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    archive = FIEM / "revision_history" / "v1_1_before_terminal_cash_buffer.zip"
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        old_results_name = next(n for n in names if Path(n).name == "results.json")
        old_csv_name = next(n for n in names if Path(n).name == "annual.csv")
        old = json.loads(z.read(old_results_name))
        old_csv = z.read(old_csv_name)
    assert old_csv == (FIEM / "annual.csv").read_bytes()

    checks = []
    max_terminal_error = 0.0
    max_buffer_delta_error = 0.0
    max_irr_residual = 0.0
    terms_checked = 0
    for name, scenario in a["scenarios"].items():
        case = r["scenarios"][name]
        rebuilt = model.simulate(a, name)
        assert rebuilt == case
        assert case["annual"] == old["scenarios"][name]["annual"]
        for h in (5, 10):
            row = case["annual"][h - 1]
            next_rev = row["continuing_revenue"] * (1 + c["terminal_growth"])
            delta_rev = next_rev - row["continuing_revenue"]
            rent = row["lease_cash"] * (1 + c["lease_escalation"])
            ebitda = next_rev * scenario["ebitda_margin"][-1]
            ebit = ebitda - rent - next_rev * c["nonlease_depreciation_fraction"]
            expected_buffer = delta_rev * c["cash_buffer_revenue_fraction"]
            owner = (
                ebitda - rent
                - max(0, ebit) * c["tax_rate"]
                - max(0, ebit) * c["future_incentive_cash_fraction_of_positive_ebit"]
                - next_rev * c["maintenance_capex_fraction"]
                - delta_rev / scenario["growth_capital_turnover"]
                - delta_rev * (scenario["trade_nwc_fraction"] + c["other_wc_increment_fraction"])
                - expected_buffer
            )
            endings = case["horizons"][str(h)]["exit_multiple_sensitivity"]
            old_endings = old["scenarios"][name]["horizons"][str(h)]["exit_multiple_sensitivity"]
            for multiple, ending in endings.items():
                term = ending["terminal"]
                equity = max(0, max(0, owner) * float(multiple)
                             + max(0, row["closing_cash"] - row["cash_buffer"])
                             - row["closing_debt"])
                if row["failure_has_occurred"]:
                    equity = 0
                max_terminal_error = max(max_terminal_error,
                    abs(owner - term["sustainable_owner_cash"]),
                    abs(expected_buffer - term["growth_cash_buffer"]),
                    abs(equity - term["equity_value"]))
                owner_delta = (old_endings[multiple]["terminal"]["sustainable_owner_cash"]
                               - term["sustainable_owner_cash"])
                max_buffer_delta_error = max(max_buffer_delta_error,
                                             abs(owner_delta - expected_buffer))
                rate = ending["irr"]
                residual = -a["price"] * (1 + c["transaction_cost_fraction"])
                residual += sum(x["dividend_per_share"] / (1 + rate) ** (i + 1)
                                for i, x in enumerate(case["annual"][:h]))
                residual += (term["price"] * (1 - c["transaction_cost_fraction"])
                             / (1 + rate) ** h)
                max_irr_residual = max(max_irr_residual, abs(residual))
                terms_checked += 1
            fixed = case["horizons"][str(h)]["constant_starting_multiple"]
            fixed_equity = max(0, max(0, owner) * fixed["starting_multiple"]
                               + max(0, row["closing_cash"] - row["cash_buffer"])
                               - row["closing_debt"])
            if row["failure_has_occurred"]:
                fixed_equity = 0
            max_terminal_error = max(max_terminal_error,
                                     abs(fixed_equity - fixed["terminal"]["equity_value"]))
            terms_checked += 1
        checks.append({"scenario": name, "recreated_exactly": True,
                       "annual_path_unchanged": True,
                       "irr5": case["horizons"]["5"]["irr"],
                       "irr10": case["horizons"]["10"]["irr"],
                       "failure_year": case["failure_year"]})

    assert max_terminal_error < 1e-8
    assert max_buffer_delta_error < 1e-8
    assert max_irr_residual < 1e-8
    assert "including owned production space" in a["conventions"]["growth"]
    working = r["scenarios"]["working_adoption"]
    receipt = {
        "scope": "Narrow final cross-review of the added FIEM terminal operating cash buffer and the all-PPE growth-capital clarification. The earlier broader accounting review is preserved separately. This is not a new source-document audit.",
        "status": "PASS",
        "result_sha256": sha(FIEM / "results.json"),
        "assumptions_sha256": sha(FIEM / "assumptions.json"),
        "calculator_sha256": sha(FIEM / "calculate.py"),
        "annual_csv_sha256": sha(FIEM / "annual.csv"),
        "prior_review": "fiem_cross_review.json",
        "prior_complete_snapshot": "../../fiem/revision_history/v1_1_before_terminal_cash_buffer.zip",
        "checks": checks,
        "terminal_cash_buffer_formula": "Incremental continuing revenue times 3 percent operating cash buffer, using 4 percent terminal revenue growth. This equals 0.12 percent of the last explicit year's continuing revenue.",
        "independent_terminals_checked": terms_checked,
        "max_independent_terminal_error": max_terminal_error,
        "max_owner_cash_change_vs_buffer_error": max_buffer_delta_error,
        "max_irr_cashflow_residual": max_irr_residual,
        "annual_csv_matches_pre_correction_snapshot_byte_for_byte": True,
        "working_price_implied_owner_cash_multiple": working["horizons"]["5"]["constant_starting_multiple"]["starting_multiple"],
        "working_constant_multiple_irr5": working["horizons"]["5"]["constant_starting_multiple"]["irr"],
        "working_constant_multiple_irr10": working["horizons"]["10"]["constant_starting_multiple"]["irr"],
        "capital_scope_clarified": "Growth PPE includes owned production space. Capital turnover remains an explicit underwriting assumption, not a measured future capacity entitlement.",
        "blockers": []
    }
    assert sha(FIEM / "results.json") == EXPECTED_RESULT
    (REVIEW / "fiem_final_cross_review.json").write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
