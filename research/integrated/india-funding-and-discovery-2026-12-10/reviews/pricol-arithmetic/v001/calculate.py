"""Independent dated balance review. Does not import or execute author model code."""
import csv
from datetime import datetime, timezone
from decimal import Decimal, getcontext
import hashlib
import io
import json
from pathlib import Path
import platform
import zipfile

getcontext().prec = 50
here = Path(__file__).resolve().parent
repo = here.parents[5]
packet = repo / "research/integrated/india-funding-and-discovery-2026-12-10"
for name in ("results.json", "run-receipt.json"):
    if (here / name).exists():
        raise FileExistsError("Preserve the executed review and make another version: " + name)
data = json.loads((here / "inputs.json").read_text())
author = json.loads((packet / "pricol/execution/v001/results.json").read_text())
checks = []
errors = []
tolerance = Decimal(data["numeric_tolerance_crore_or_percent"])

def compare(name, expected, observed):
    delta = abs(Decimal(expected) - Decimal(observed))
    passed = delta <= tolerance
    checks.append({"field": name, "independent": str(expected), "author": str(observed), "absolute_difference": str(delta), "pass": passed})
    if not passed:
        errors.append("numeric: " + name)

p = {k: Decimal(v) / Decimal(100) for k, v in data["source_values_lakh"].items()}
for name, value in p.items():
    compare("p3pl_fy26_converted." + name, value, author["p3pl_fy26_converted"][name])
principal = p["term_noncurrent_principal"] + p["term_current_principal"]
computed = {
    "borrowings_amortized_total": p["noncurrent_borrowings_amortized"] + p["current_borrowings"],
    "term_principal_total": principal,
    "term_amortized_total": principal - p["prepaid_upfront_fee"],
    "computed_investing_cash": -p["gross_ppe_cash"] + p["ppe_sale_cash"] - p["other_deposit_cash_outflow"] + p["interest_received"],
    "computed_financing_cash": p["term_draws"] + p["short_term_net_receipts"] - p["term_repayments"] - p["lease_principal_cash"] - p["finance_cost_cash"],
    "selected_cfo_minus_gross_ppe_cash_leases_finance": p["cfo_after_tax"] - p["gross_ppe_cash"] - p["lease_principal_cash"] - p["finance_cost_cash"],
    "reported_subtotal_rounding_residual": p["cfo_after_tax"] + p["reported_investing_cash"] + p["reported_financing_cash"] - p["reported_cash_increase"]
}
for name, value in computed.items():
    compare("p3pl_reconciliation." + name, value, author["p3pl_reconciliation"][name])
s = {k: Decimal(v) for k, v in data["september_source_values_crore"].items()}
gd = s["consolidated_long_term_borrowing"] + s["consolidated_current_borrowing"]
pd = s["standalone_long_term_borrowing"] + s["standalone_current_borrowing"]
residual = s["consolidated_cash"] - s["standalone_cash"]
derived = {"group_borrowings": gd, "parent_borrowings": pd, "non_parent_borrowing_residual": gd-pd, "group_cash": s["consolidated_cash"], "parent_cash": s["standalone_cash"], "non_parent_cash_residual": residual, "non_parent_share_of_group_cash_percent": residual * Decimal(100) / s["consolidated_cash"]}
for name, value in derived.items():
    compare("september_consolidation_residual." + name, value, author["september_consolidation_residual"][name])
g = {k: Decimal(v) for k, v in data["dated_support_values_crore"].items()}
compare("support_context.may_total_described_guarantee_authorization_max", g["may_existing_guarantee_description"]+g["may_additional_authorization"], author["support_context"]["may_total_described_guarantee_authorization_max"])
compare("support_context.october_p3pl_rated_facilities", g["p3pl_rated_term"]+g["p3pl_rated_working_capital"], author["support_context"]["october_p3pl_rated_facilities"])
identity_checks = {
    "term_plus_treds_equals_book_debt": computed["term_amortized_total"] + p["treds_borrowing"] == computed["borrowings_amortized_total"],
    "cash_change_matches_balances": p["cash"] - p["opening_cash"] == p["reported_cash_increase"],
    "investing_matches_printed": computed["computed_investing_cash"] == p["reported_investing_cash"],
    "financing_matches_printed": computed["computed_financing_cash"] == p["reported_financing_cash"],
    "reported_rounding_preserved": computed["reported_subtotal_rounding_residual"] == Decimal("0.0001")
}
errors += ["identity: "+k for k,v in identity_checks.items() if not v]
sources = []
for lane in ("pricol", "cms"):
    m = json.loads((packet / lane / "source-manifest.json").read_text())
    for source in m["sources"]:
        path = repo / source["relative_original_path"]
        payload = path.read_bytes()
        actual = hashlib.sha256(payload).hexdigest()
        passed = len(payload) == source["bytes"] and actual == source["sha256"]
        sources.append({"lane": lane, "source_id": source["source_id"], "path": source["relative_original_path"], "bytes": len(payload), "sha256": actual, "pass": passed})
        if not passed:
            errors.append("source: "+lane+"/"+source["source_id"])
archive = repo / "work/india-capacity-value/originals/market/nse-equities-20261210.zip"
with zipfile.ZipFile(archive) as z:
    rows = list(csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode("utf-8-sig"))))
prices = []
for symbol, expected in data["reference_price_checks"].items():
    match = [r for r in rows if r.get("TckrSymb") == symbol and r.get("ISIN") == expected["isin"] and r.get("SctySrs") == "EQ"]
    passed = len(match) == 1 and Decimal(match[0]["ClsPric"]) == Decimal(expected["close"]) and match[0]["TradDt"] == expected["date"]
    prices.append({"symbol": symbol, "matches": len(match), "pass": passed, "row": match[0] if len(match)==1 else None})
    if not passed:
        errors.append("price: "+symbol)
pins = {}
author_receipt = json.loads((packet / "pricol/execution/v001/run-receipt.json").read_text())
for name, key in (("inputs.json", "inputs_sha256"), ("calculate.py", "code_sha256"), ("results.json", "results_sha256")):
    path = packet / "pricol/execution/v001" / name
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    pins[str(path.relative_to(repo))] = digest
    if digest != author_receipt[key]:
        errors.append("author receipt: "+name)
for lane in ("pricol", "cms"):
    for name in ("README.md", "source-notes.md", "source-manifest.json"):
        path = packet / lane / name
        pins[str(path.relative_to(repo))] = hashlib.sha256(path.read_bytes()).hexdigest()
correction = packet / "pricol/source-corrections.json"
pins[str(correction.relative_to(repo))] = hashlib.sha256(correction.read_bytes()).hexdigest()
result = {"status": "PASS_BOUNDED_DATED_SOURCE_AND_ARITHMETIC_REVIEW" if not errors else "FAIL_PRESERVED", "scope": data["purpose"], "numeric_comparisons": len(checks), "maximum_absolute_numeric_difference": str(max(Decimal(x["absolute_difference"]) for x in checks)), "checks": checks, "accounting_identities": identity_checks, "source_originals_rehashed": sources, "reference_prices": prices, "errors": errors, "independent_market_validation_units": 0, "new_return_models": 0}
(here / "results.json").write_text(json.dumps(result, indent=2)+"\n")
receipt = {"executed_at_utc": datetime.now(timezone.utc).isoformat(), "python_version": platform.python_version(), "review_kind": "INDEPENDENT_IMPLEMENTATION_FROM_SOURCE_VALUES", "author_code_imported_or_executed": False, "author_artifact_pins": pins, "review_artifact_hashes": {name: hashlib.sha256((here/name).read_bytes()).hexdigest() for name in ("inputs.json", "calculate.py", "results.json")}, "cms_model_executions": 0, "independent_market_validation_units": 0, "processing_events": ["An earlier nonnumerical CMS page read assumed form-feed separators and failed. The source derivative actually uses explicit PDF PAGE markers. Reading then succeeded. No numerical execution was lost or overwritten."]}
(here / "run-receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
print(json.dumps({"status": result["status"], "comparisons": len(checks), "source_payloads": len(sources), "max_difference": result["maximum_absolute_numeric_difference"], "errors": errors}, indent=2))
if errors:
    raise SystemExit(1)
