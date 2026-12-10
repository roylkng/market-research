"""Independent Decimal reconstruction. Does not read or import author code.

One immutable review execution checks both saved author variants. It records
all computed historical bridges, reverse requirements, annual receipts and
author comparisons. Re-running into this directory is prohibited.
"""
import csv
import hashlib
import io
import json
import platform
import zipfile
from datetime import datetime, timezone
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 50
D = Decimal
BASE = Path(__file__).resolve().parent
ROOT = next(p for p in BASE.parents if (p / "AGENTS.md").exists())
PACKET = ROOT / "research/integrated/india-funding-and-discovery-2026-12-10"
AUTHOR = PACKET / "discovery/execution"
if any((BASE / name).exists() for name in ("results.json", "annual-ledger.csv", "run-receipt.json")):
    raise RuntimeError("Executed review exists. Preserve it and create a new variant if necessary.")
INPUT = json.loads((BASE / "inputs.json").read_text())
TOL = D(INPUT["absolute_comparison_tolerance"])
CR = D(10000000)
ONE = D(1)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean(value):
    if isinstance(value, D):
        return format(value, "f")
    if isinstance(value, dict):
        return {key: clean(item) for key, item in value.items()}
    if isinstance(value, list):
        return [clean(item) for item in value]
    return value


def save(name, value):
    (BASE / name).write_text(json.dumps(clean(value), indent=2, sort_keys=True) + "\n")


def numbers(record):
    return {key: D(str(value)) for key, value in record.items()}


source_hashes = []
for log_name in ("acquisition-001.json", "acquisition-002.json", "acquisition-003.json", "acquisition-004.json"):
    log_path = ROOT / "work/india-funding-discovery/discovery" / log_name
    for source in json.loads(log_path.read_text()):
        path = ROOT / source["path"]
        observed_hash = sha(path)
        observed_bytes = path.stat().st_size
        source_hashes.append({
            "original_path": source["path"], "url": source["url"],
            "author_observed_at_utc": source["retrieved_at_utc"],
            "acquisition_log": str(log_path.relative_to(ROOT)),
            "observed_sha256": observed_hash, "observed_bytes": observed_bytes,
            "hash_matches": observed_hash == source["sha256"],
            "byte_count_matches": observed_bytes == source["bytes"],
            "status": "ORIGINAL_BYTES_REHASHED_IN_REVIEW"
        })
market_path = ROOT / INPUT["market_archive"]
assert sha(market_path) == INPUT["market_sha256"]
source_hashes.append({"original_path": INPUT["market_archive"], "observed_sha256": sha(market_path),
                      "observed_bytes": market_path.stat().st_size, "hash_matches": True,
                      "status": "PRIOR_CAPTURE_REHASHED_AND_REPARSED_NO_NEW_MARKET_OBSERVATION"})
assert all(row["hash_matches"] and row.get("byte_count_matches", True) for row in source_hashes)

with zipfile.ZipFile(market_path) as archive:
    member = archive.namelist()[0]
    market_rows = list(csv.DictReader(io.StringIO(archive.read(member).decode("utf-8-sig"))))
market_matches = {}
companies = {}
for symbol, item in INPUT["companies"].items():
    rows = [row for row in market_rows if row["TckrSymb"] == symbol and row["SctySrs"] == "EQ" and row["ISIN"] == item["isin"]]
    assert len(rows) == 1
    row = rows[0]
    assert D(row["ClsPric"]) == D(item["close"])
    assert D(row["TtlTradgVol"]) == D(item["traded_shares"])
    assert D(row["TtlTrfVal"]) == D(item["turnover_rupees"])
    market_matches[symbol] = row
    companies[symbol] = {"close": D(item["close"]), "shares": item["shares"], "isin": item["isin"],
                         "market_cap_cr": D(item["close"]) * D(item["shares"]) / CR,
                         "single_session_turnover_cr": D(item["turnover_rupees"]) / CR}

historical = {}
for period, raw in INPUT["sharda_cashflow"].items():
    x = numbers(raw)
    release = x["cash_before_tax"] - x["cash_before_wc"]
    selected = x["cfo"] - x["capex"] - x["lease_principal"] - x["finance_cash"]
    source_rounding = x["cfo"] - (x["cash_before_tax"] - x["cash_tax"])
    assert abs(source_rounding) <= D("0.0001")
    ex_wc = selected - release
    historical[period] = {"selected_cash_cr": selected, "selected_cash_ex_wc_movement_cr": ex_wc,
                          "working_capital_cash_release_cr": release,
                          "reported_cfo_minus_displayed_pretax_cash_less_tax_cr": source_rounding}
historical["ttm_to_20260930"] = {
    key: historical["fy26"][key] + historical["h1_fy27"][key] - historical["h1_fy26"][key]
    for key in historical["fy26"]
}
b = numbers(INPUT["sharda_balance_and_disclosures"])
assets = b["cash_equivalents"] + b["current_investments"] + b["other_noncurrent_investments"]
historical.update({
    "selected_financial_assets_cr": assets,
    "lease_liabilities_cr": b["current_leases"] + b["noncurrent_leases"],
    "top_three_customer_revenue_share": b["fy26_top_three_customer_revenue"] / b["fy26_revenue"],
    "investment_note_vs_fair_value_table_difference_cr": b["fy26_note7_quoted_fvtpl"] - b["fy26_note43_mutual_funds"],
    "analytical_price_less_gross_financial_assets_to_cash_ex_wc":
        (companies["SHARDAMOTR"]["market_cap_cr"] - assets) / historical["ttm_to_20260930"]["selected_cash_ex_wc_movement_cr"]
})
s = numbers(INPUT["stylam_cashflow_and_balances"])
borrow_change = s["current_borrowings_close"] - s["current_borrowings_open"]
other_change = s["other_financial_liabilities_close"] - s["other_financial_liabilities_open"]
reported_selected = s["cfo"] - s["capex"] - s["finance_cash"]
stylam = {
    "current_borrowing_change_cr": borrow_change,
    "other_current_financial_liability_change_cr": other_change,
    "combined_changes_cr": borrow_change + other_change,
    "difference_from_reported_operating_line_cr": borrow_change + other_change - s["reported_other_financial_liability_cfo_inflow"],
    "reported_selected_cash_cr": reported_selected,
    "cfo_if_borrowing_increase_is_reclassified_cr": s["cfo"] - borrow_change,
    "selected_cash_if_borrowing_increase_is_reclassified_cr": reported_selected - borrow_change
}
sbc = numbers(INPUT["shivalik_cashflow"])
shivalik = {"selected_cash_cr": sbc["cfo"] - sbc["capex"] - sbc["lease_principal"] - sbc["finance_cash"]}

a = INPUT["reverse_cash_requirements"]
r, entry, exit_cost = (D(a[key]) for key in ("required_return", "entry_cost", "exit_cost"))
market_cap = companies["SHARDAMOTR"]["market_cap_cr"]
share_count = D(INPUT["companies"]["SHARDAMOTR"]["shares"])
cash_proxy = historical["ttm_to_20260930"]["selected_cash_ex_wc_movement_cr"]
entry_outlay = market_cap * (ONE + entry)
case_parameters = []
for horizon in a["horizons"]:
    for growth in a["growth_rates"]:
        for multiple in a["multiples"]:
            case_parameters.append((horizon, D(growth), D(multiple), D(a["primary_terminal_treasury"]), ONE, "PRIMARY"))
for treasury in a["treasury_challenges"]:
    case_parameters.append((10, D("0.10"), D(16), D(treasury), ONE, "TREASURY_CHALLENGE"))
for horizon in a["horizons"]:
    for multiple in a["multiples"]:
        case_parameters.append((horizon, D("0.10"), D(multiple), D(a["primary_terminal_treasury"]), D(a["retained_cash_payout"]), "RETAINED_CASH_CHALLENGE"))

cases = []
ledger = []
for horizon, growth, multiple, treasury, payout, kind in case_parameters:
    treasury_tag = "1313.14" if treasury == D("1313.1446") else str(int(treasury))
    name = f"H{horizon}_G{int(growth*100)}_M{int(multiple)}_T{treasury_tag}_P{int(payout*100)}"
    # One rupee of F0 creates dated payouts and retained cash separately.
    # Treasury is a constant terminal receipt, never a starting distribution.
    unit_distribution_pv = sum(payout * (ONE + growth)**year / (ONE + r)**year for year in range(1, horizon + 1))
    unit_retained_terminal = sum((ONE - payout) * (ONE + growth)**year for year in range(1, horizon + 1))
    unit_terminal_pv = (multiple * (ONE + growth)**horizon + unit_retained_terminal) * (ONE - exit_cost) / (ONE + r)**horizon
    treasury_pv = treasury * (ONE - exit_cost) / (ONE + r)**horizon
    f0 = (entry_outlay - treasury_pv) / (unit_distribution_pv + unit_terminal_pv)
    retained = D(0)
    pv_total = D(0)
    for year in range(1, horizon + 1):
        cash = f0 * (ONE + growth)**year
        distribution = cash * payout
        retained += cash - distribution
        sale = (cash * multiple + treasury + retained) * (ONE - exit_cost) if year == horizon else D(0)
        receipt = distribution + sale
        pv = receipt / (ONE + r)**year
        pv_total += pv
        ledger.append({"case": name, "year": year, "required_owner_cash_generated_cr": cash,
                       "required_owner_cash_distribution_cr": distribution,
                       "cumulative_retained_cash_cr": retained, "net_terminal_sale_cr": sale,
                       "total_receipt_cr": receipt, "present_value_cr": pv})
    cases.append({"case": name, "kind": kind, "horizon_years": horizon, "growth_rate": growth,
                  "terminal_multiple": multiple, "terminal_treasury_credit_cr": treasury, "payout_fraction": payout,
                  "required_f0_cr": f0, "required_f0_per_share": f0 * CR / share_count,
                  "required_year1_cash_cr": f0 * (ONE + growth),
                  "required_terminal_annual_cash_cr": f0 * (ONE + growth)**horizon,
                  "entry_price_if_historical_proxy_were_fully_funded_f0":
                      (cash_proxy * (unit_distribution_pv + unit_terminal_pv) + treasury_pv) / (ONE + entry) * CR / share_count,
                  "present_value_minus_entry_cost_cr": pv_total - entry_outlay})
    assert abs(pv_total - entry_outlay) < D("1E-40")

result = {"as_of_date": INPUT["as_of_date"], "companies": companies, "sharda_historical": historical,
          "stylam_h1": stylam, "shivalik_h1": shivalik, "sharda_reverse_requirements": cases,
          "reverse_case_count": len(cases), "reverse_annual_rows": len(ledger),
          "calibrated_probabilities": None, "independent_investment_validation_units": 0,
          "status": "INDEPENDENT_ARITHMETIC_RECONSTRUCTION_NOT_INVESTMENT_VALIDATION"}
save("results.json", result)
with (BASE / "annual-ledger.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(ledger[0]))
    writer.writeheader()
    writer.writerows(clean(ledger))
save("source-hash-verification.json", source_hashes)
save("market-rows.json", {"archive_member": member, "archive_row_count": len(market_rows), "trade_date": "2026-12-10", "rows": market_matches})

comparisons = []
author_pins = []


def compare(label, actual, expected):
    delta = abs(D(str(actual)) - D(str(expected)))
    comparisons.append({"field": label, "independent_value": actual, "author_value": expected,
                        "absolute_difference": delta, "pass": delta <= TOL})


def compare_tree(prefix, actual, expected):
    if isinstance(actual, dict):
        for key, value in actual.items():
            if key in expected:
                compare_tree(prefix + "." + key, value, expected[key])
    elif isinstance(actual, (D, int)) and not isinstance(actual, bool):
        compare(prefix, actual, expected)


case_lookup = {row["case"]: row for row in cases}
ledger_lookup = {(row["case"], int(row["year"])): row for row in ledger}
for version in INPUT["author_variants"]:
    path = AUTHOR / version
    author_result = json.loads((path / "results.json").read_text(), parse_float=D)
    author_receipt = json.loads((path / "run-receipt.json").read_text())
    for name, recorded_hash in author_receipt["files"].items():
        actual_hash = sha(path / name)
        author_pins.append({"path": str((path / name).relative_to(ROOT)), "sha256": actual_hash,
                            "matches_author_receipt": actual_hash == recorded_hash})
        assert actual_hash == recorded_hash
    for section in ("companies", "sharda_historical", "stylam_h1", "shivalik_h1"):
        compare_tree(version + "." + section, result[section], author_result[section])
    for row in author_result["sharda_reverse_requirements"]:
        name = row["case"] if "_P" in row["case"] else row["case"] + "_P100"
        compare_tree(version + ".reverse." + name, case_lookup[name], row)
    with (path / "annual-ledger.csv").open() as handle:
        author_rows = list(csv.DictReader(handle))
    for row in author_rows:
        name = row["case"] if "_P" in row["case"] else row["case"] + "_P100"
        compare_tree(version + ".ledger." + name + "." + row["year"], ledger_lookup[(name, int(row["year"]))], row)
    assert len(author_rows) == author_result["reverse_annual_rows"]
    assert len(author_result["sharda_reverse_requirements"]) == author_result["reverse_case_count"]
save("author-comparisons.json", {"absolute_tolerance": TOL, "comparison_count": len(comparisons),
                                "max_absolute_difference": max(row["absolute_difference"] for row in comparisons),
                                "failures": [row for row in comparisons if not row["pass"]], "comparisons": comparisons})
save("author-pins.json", author_pins)
assert all(row["pass"] for row in comparisons)
files = ("inputs.json", "reconstruct.py", "results.json", "annual-ledger.csv", "source-hash-verification.json",
         "market-rows.json", "author-comparisons.json", "author-pins.json")
save("run-receipt.json", {
    "executed_at_utc": datetime.now(timezone.utc).isoformat(), "python_version": platform.python_version(),
    "execution_type": "INDEPENDENT_DECIMAL_SOURCE_AND_REVERSE_PRESENT_VALUE_RECONSTRUCTION",
    "author_calculator_read_or_imported": False, "decimal_precision": getcontext().prec,
    "files": {name: sha(BASE / name) for name in files}, "source_originals_rehashed": len(source_hashes),
    "reverse_cases": len(cases), "annual_rows": len(ledger), "author_numeric_comparisons": len(comparisons),
    "comparison_failures": 0, "calibrated_probabilities": None, "independent_investment_validation_units": 0
})
print(json.dumps({"review_status": "PASS_ARITHMETIC", "cases": len(cases), "annual_rows": len(ledger),
                  "comparisons": len(comparisons), "sources_rehashed": len(source_hashes),
                  "max_difference": str(max(row["absolute_difference"] for row in comparisons))}))
