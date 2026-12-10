"""Reconcile dated published balances, preserving Decimal units and rounding."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import platform


def reconcile(data: dict) -> dict:
    hundred = Decimal("100")
    p = {k: Decimal(v) / hundred for k, v in data["p3pl_fy26_raw_lakh"].items()}
    s = {k: Decimal(v) for k, v in data["september_2026_crore"].items()}
    a = {k: Decimal(v) for k, v in data["support_observations_crore"].items()}
    debt = p["noncurrent_borrowings_amortized"] + p["current_borrowings"]
    principal = p["term_noncurrent_principal"] + p["term_current_principal"]
    investing = -p["gross_ppe_cash"] + p["ppe_sale_cash"] - p["other_deposit_cash_outflow"] + p["interest_received"]
    financing = p["term_draws"] - p["term_repayments"] + p["short_term_net_receipts"] - p["lease_principal_cash"] - p["finance_cost_cash"]
    selected = p["cfo_after_tax"] - p["gross_ppe_cash"] - p["lease_principal_cash"] - p["finance_cost_cash"]
    group_debt = s["group_noncurrent_borrowing"] + s["group_current_borrowing"]
    parent_debt = s["parent_noncurrent_borrowing"] + s["parent_current_borrowing"]
    residual_cash = s["group_cash"] - s["parent_cash"]
    assert debt == principal - p["prepaid_upfront_fee"] + p["treds_borrowing"]
    assert investing == p["reported_investing_cash"]
    assert financing == p["reported_financing_cash"]
    assert p["cash"] - p["opening_cash"] == p["reported_cash_increase"]
    rounding = p["cfo_after_tax"] + investing + financing - p["reported_cash_increase"]
    assert rounding == Decimal("0.0001")
    return {
        "schema_version": 1,
        "classification": "DATED_BALANCE_RECONCILIATION_NOT_RETURN_FORECAST",
        "unit": "INR crore unless explicitly percent",
        "p3pl_fy26_converted": {k: str(v) for k, v in p.items()},
        "p3pl_reconciliation": {
            "borrowings_amortized_total": str(debt),
            "term_principal_total": str(principal),
            "term_amortized_total": str(principal - p["prepaid_upfront_fee"]),
            "computed_investing_cash": str(investing),
            "computed_financing_cash": str(financing),
            "selected_cfo_minus_gross_ppe_cash_leases_finance": str(selected),
            "reported_subtotal_rounding_residual": str(rounding)
        },
        "september_consolidation_residual": {
            "group_borrowings": str(group_debt),
            "parent_borrowings": str(parent_debt),
            "non_parent_borrowing_residual": str(group_debt - parent_debt),
            "group_cash": str(s["group_cash"]),
            "parent_cash": str(s["parent_cash"]),
            "non_parent_cash_residual": str(residual_cash),
            "non_parent_share_of_group_cash_percent": str(residual_cash / s["group_cash"] * hundred)
        },
        "support_context": {
            "may_total_described_guarantee_authorization_max": str(a["may_board_described_existing_guarantees"] + a["may_additional_guarantee_authorization_max"]),
            "october_p3pl_rated_facilities": str(a["october_p3pl_rated_term_facility"] + a["october_p3pl_rated_working_capital_facility"]),
            "warning": "Guarantees, rated facilities, drawn debt and cash are different measures. None of these totals clears post-demerger funding."
        },
        "calibrated_expected_return": None,
        "independent_market_validation_units": 0
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", type=Path, default=Path(__file__).with_name("inputs.json"))
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    raw = args.inputs.read_bytes()
    code = Path(__file__).read_bytes()
    result = reconcile(json.loads(raw))
    args.output_dir.mkdir(parents=True, exist_ok=False)
    (args.output_dir / "inputs.json").write_bytes(raw)
    (args.output_dir / "calculate.py").write_bytes(code)
    output = (json.dumps(result, indent=2) + "\n").encode()
    (args.output_dir / "results.json").write_bytes(output)
    receipt = {
        "recorded_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
        "purpose": "One author reconciliation execution, no financial return model or independent validation.",
        "inputs_sha256": hashlib.sha256(raw).hexdigest(),
        "code_sha256": hashlib.sha256(code).hexdigest(),
        "results_sha256": hashlib.sha256(output).hexdigest(),
        "source_inspection": "Critical scanned P3PL values visually checked before execution. OCR mistakes remain in scratch derivatives and were not financial model variants."
    }
    (args.output_dir / "run-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
