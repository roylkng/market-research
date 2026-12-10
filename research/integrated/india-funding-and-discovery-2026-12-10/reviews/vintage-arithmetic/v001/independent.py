"""Independent Decimal reconstruction of Vintage ownership and reverse cash.

This implementation does not import or execute the author's calculator.
Only declared inputs, pinned comparison outputs and source-derived units are used.
Run from the repository root. This is arithmetic verification, not investment
validation or evidence that a construction budget can be financed.
"""

from __future__ import annotations

import csv
import hashlib
import json
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 50
D = Decimal
CR = D(10_000_000)
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]


def dec(value):
    return value if isinstance(value, D) else D(str(value))


def load(path):
    return json.loads(path.read_text(), parse_float=D)


def plain(value):
    if isinstance(value, D):
        return float(value)
    if isinstance(value, dict):
        return {k: plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [plain(v) for v in value]
    return value


inputs = load(HERE / "inputs.json")
pins = load(HERE / "author-pins.json")
for relative, record in pins["files"].items():
    payload = (REPO / relative).read_bytes()
    assert len(payload) == record["bytes"], relative
    assert hashlib.sha256(payload).hexdigest() == record["sha256"], relative

author = REPO / "research/integrated/india-funding-and-discovery-2026-12-10/vintage/execution/v001"
expected = load(author / "results.json")
o = inputs["ownership"]
issued = o["issued_shares_september"]
old_remaining = o["old_warrants_original"] - o["old_warrants_converted"]
new_warrants = o["new_warrants_actually_allotted"]
known_diluted = issued + old_remaining + new_warrants
old_cash = old_remaining * dec(o["old_warrant_issue_price_inr"]) * (1 - o["old_warrant_upfront_fraction"]) / CR
new_total = new_warrants * dec(o["new_warrant_issue_price_inr"]) / CR
new_upfront = new_total * o["new_warrant_upfront_fraction"]
new_cash = new_total - new_upfront
future_cash = old_cash + new_cash

ownership = {
    "issued_shares": issued,
    "march_plus_july_equals_current": o["march_2026_issued_shares"] + o["july_2026_conversion_shares"] == issued,
    "old_warrants_outstanding": old_remaining,
    "old_warrant_remaining_exercise_cash_cr": old_cash,
    "new_warrant_total_issue_cr": new_total,
    "new_warrant_upfront_received_cr": new_upfront,
    "new_warrant_remaining_exercise_cash_cr": new_cash,
    "total_conditional_future_exercise_cash_cr": future_cash,
    "all_existing_warrants_converted_shares": known_diluted,
    "additional_share_count_percent": D(known_diluted - issued) / issued * 100,
    "existing_owner_percent_reduction_if_converted": (1 - D(issued) / known_diluted) * 100,
    "known_warrants_plus_esos_authorization_ceiling_shares": known_diluted + o["esos_authorized_ceiling_ungranted_as_of_september"],
    "approved_but_not_allotted_new_warrants": o["new_warrants_approved_ceiling"] - new_warrants,
    "issued_market_cap_cr": D(issued) * inputs["price"]["close_inr"] / CR,
    "promoter_pledged_as_percent_promoter_holding": D(o["promoter_pledged_shares_september"]) / o["promoter_shares_september"] * 100,
    "promoter_pledged_as_percent_total_equity": D(o["promoter_pledged_shares_september"]) / issued * 100,
}

h = inputs["h1_fy27_reported"]
f = inputs["fy26_reported"]
wc_keys = ["receivables_cash_change", "inventory_cash_change", "other_noncurrent_assets_cash_change", "other_current_assets_cash_change", "payables_cash_change", "provisions_other_current_liabilities_cash_change"]
working_cash = sum((h[key] for key in wc_keys), D(0))
cfo = h["operating_profit_before_working_capital"] + working_cash - h["income_tax_paid"]
historical_rows = [
    ("Operating cash after tax", cfo),
    ("PPE CWIP capital advances", -h["ppe_cwip_capital_advances_cash"]),
    ("Other income received", h["other_income"]),
    ("July equity conversion receipt", h["equity_exercise_cash_received"]),
    ("Reported current borrowing cashflow line", h["reported_cashflow_current_borrowings_net"]),
    ("Reported noncurrent borrowing cashflow line", h["reported_cashflow_noncurrent_borrowings_net"]),
    ("Finance cash paid", -h["finance_cost"]),
    ("Dividends paid", -h["dividends_paid"]),
]
cash_delta = sum((amount for _, amount in historical_rows), D(0))
borrowings = h["closing_current_borrowings"] + h["closing_noncurrent_borrowings"]
debt_delta = borrowings - h["opening_current_borrowings"] - h["opening_noncurrent_borrowings"]
reported_finance_flow = h["reported_cashflow_current_borrowings_net"] + h["reported_cashflow_noncurrent_borrowings_net"]
support = h["payables_cash_change"] + h["provisions_other_current_liabilities_cash_change"]
financial = {
    "h1_operating_cash_working_capital_recomputed": working_cash,
    "h1_cfo_recomputed": cfo,
    "h1_cfo_after_total_capital_cash": cfo - h["ppe_cwip_capital_advances_cash"],
    "h1_cfo_after_total_capital_cash_and_finance": cfo - h["ppe_cwip_capital_advances_cash"] - h["finance_cost"],
    "h1_payables_and_provisions_cash_support": support,
    "h1_cfo_excluding_that_support_diagnostic_not_normalized": cfo - support,
    "h1_cash_delta_recomputed": cash_delta,
    "h1_closing_cash_recomputed": h["opening_cash"] + cash_delta,
    "h1_cash_reconciliation_rounding_cr": h["closing_cash"] - h["opening_cash"] - cash_delta,
    "september_borrowings": borrowings,
    "september_debt_less_cash": borrowings - h["closing_cash"],
    "balance_sheet_borrowing_delta": debt_delta,
    "reported_borrowing_cashflow_sum": reported_finance_flow,
    "unresolved_borrowing_cashflow_minus_balance_delta": reported_finance_flow - debt_delta,
    "noncurrent_loan_asset_reduction": h["opening_noncurrent_loan_assets"] - h["closing_noncurrent_loan_assets"],
    "september_inventory_plus_receivables_less_payables_proxy": h["closing_inventories"] + h["closing_receivables"] - h["closing_trade_payables"],
    "fy26_cfo_after_total_capital_cash_and_finance": f["cfo"] - f["ppe_cwip_capital_advances_cash"] - f["finance_cash_paid"],
}

p = inputs["project_issuer_statements"]
remaining = p["project_cost"] - p["project_spent_to_statement"]
b = inputs["construction_budget_illustration"]
funding = []
for case in b["cases"]:
    possible_exercise = future_cash * case["future_warrant_exercise_fraction"]
    sources = b["opening_cash_proxy"] + b["new_warrant_upfront_receipt_after_start"] + case["net_operating_cash"] + possible_exercise
    uses = remaining + b["project_working_capital_assumption"] + b["minimum_cash_reserve_assumption"]
    funding.append({
        "id": case["id"],
        "net_operating_cash": case["net_operating_cash"],
        "future_warrant_exercise_fraction": case["future_warrant_exercise_fraction"],
        "hypothetical_opening_cash": b["opening_cash_proxy"],
        "actual_november_upfront_receipt": b["new_warrant_upfront_receipt_after_start"],
        "future_exercise_cash": possible_exercise,
        "remaining_project_cash": remaining,
        "project_working_capital": b["project_working_capital_assumption"],
        "minimum_cash_reserve": b["minimum_cash_reserve_assumption"],
        "total_cash_sources_before_new_finance": sources,
        "total_cash_uses_plus_reserve": uses,
        "residual_additional_funding_before_its_costs": max(D(0), uses - sources),
        "actual_finance_commitment": False,
    })

v = inputs["reverse_owner_cash"]
growth = 1 + v["owner_cash_growth_after_year3"]
first = v["first_distribution_year"]
entry = inputs["price"]["close_inr"] * (1 + v["entry_cost_fraction"])
reverse = []
annual = []
for years in v["horizons_years"]:
    for rate in v["illustrative_required_returns"]:
        for multiple in v["terminal_owner_cash_multiples"]:
            case_id = f"y{years}_r{int(rate * 100)}_m{int(multiple)}"
            coefficient = sum((growth ** (year - first) / (1 + rate) ** year for year in range(first, years + 1)), D(0))
            coefficient += multiple * growth ** (years - first) * (1 - v["exit_cost_fraction"]) / (1 + rate) ** years
            cash3 = entry * known_diluted / CR / coefficient
            cash_terminal = cash3 * growth ** (years - first)
            net_pv = -entry
            annual.append({"case_id": case_id, "year": 0, "group_distributable_owner_cash_cr": D(0), "dividend_per_share_inr": D(0), "gross_sale_per_share_inr": D(0), "net_investor_cashflow_inr": -entry, "discounted_cashflow_inr": -entry})
            for year in range(1, years + 1):
                cash = cash3 * growth ** (year - first) if year >= first else D(0)
                dividend = cash * CR / known_diluted
                sale = dividend * multiple if year == years else D(0)
                received = dividend + sale * (1 - v["exit_cost_fraction"])
                present = received / (1 + rate) ** year
                net_pv += present
                annual.append({"case_id": case_id, "year": year, "group_distributable_owner_cash_cr": cash, "dividend_per_share_inr": dividend, "gross_sale_per_share_inr": sale, "net_investor_cashflow_inr": received, "discounted_cashflow_inr": present})
            reverse.append({
                "case_id": case_id,
                "horizon_years": years,
                "required_return": rate,
                "terminal_multiple": multiple,
                "required_group_year3_distributable_cash_cr": cash3,
                "required_year3_distributable_cash_per_diluted_share_inr": cash3 * CR / known_diluted,
                "required_terminal_group_distributable_cash_cr": cash_terminal,
                "entry_costed_inr": entry,
                "npv_check_inr": net_pv,
                "probability": None,
            })

recomputed = {
    "schema": inputs["schema"],
    "ownership": ownership,
    "reported_financial_diagnostics": financial,
    "remaining_first_project_cash_issuer_inference": remaining,
    "funding_sensitivities": funding,
    "reverse_owner_cash": reverse,
    "calibrated_expected_return": None,
    "independent_market_trials": 0,
    "independent_validation_units": 0,
}

checks = []


def compare(left, right, path):
    if isinstance(left, dict):
        assert set(left) == set(right), path
        for key in left:
            compare(left[key], right[key], f"{path}.{key}")
    elif isinstance(left, list):
        assert len(left) == len(right), path
        for index, (a, b_) in enumerate(zip(left, right)):
            compare(a, b_, f"{path}[{index}]")
    elif isinstance(left, bool) or left is None or isinstance(left, str):
        assert left == right, (path, left, right)
    else:
        delta = abs(dec(left) - dec(right))
        tolerance = D("0.00000001")
        assert delta <= tolerance, (path, left, right, delta)
        checks.append({"path": path, "absolute_difference": delta})


compare(recomputed, expected, "author_results")
with (author / "annual-ledger.csv").open(newline="") as handle:
    expected_annual = list(csv.DictReader(handle))
assert len(annual) == len(expected_annual)
for index, (row, reference) in enumerate(zip(annual, expected_annual)):
    assert row["case_id"] == reference["case_id"]
    for key in row:
        if key != "case_id":
            compare(row[key], D(reference[key]), f"annual[{index}].{key}")
with (author / "historical-cash-bridge.csv").open(newline="") as handle:
    expected_history = list(csv.DictReader(handle))
assert len(expected_history) == len(historical_rows)
for index, ((label, amount), reference) in enumerate(zip(historical_rows, expected_history)):
    assert label == reference["h1_fy27_component"]
    compare(amount, D(reference["cash_cr"]), f"historical[{index}].cash_cr")

result = {
    "review_status": "PASS_NUMERICAL_REPRODUCTION_ONLY",
    "method": "Independently written Decimal50 formulas, explicit chronological shareholder cash receipts and direct present-value solve. No author-code import or invocation.",
    "recomputed": recomputed,
    "comparison": {"numeric_scalar_checks": len(checks), "maximum_absolute_difference": max(x["absolute_difference"] for x in checks), "tolerance_absolute": D("0.00000001"), "reverse_cases": len(reverse), "funding_cases": len(funding), "annual_ledger_rows": len(annual), "historical_bridge_rows": len(historical_rows), "all_match": True},
    "independent_market_trials": 0,
    "independent_validation_units": 0,
    "p_value": None,
}
(HERE / "results.json").write_text(json.dumps(plain(result), indent=2) + "\n")
with (HERE / "annual-ledger.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(annual[0]))
    writer.writeheader()
    writer.writerows(annual)
with (HERE / "historical-cash-bridge.csv").open("w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["h1_fy27_component", "cash_cr"])
    writer.writerows(historical_rows)
print(json.dumps(plain(result["comparison"])))
