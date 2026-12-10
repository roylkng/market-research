"""Preserve historical cash arithmetic and reverse requirements without a growth forecast."""
import argparse
import csv
import hashlib
import io
import json
import platform
from datetime import datetime, timezone
from pathlib import Path


def calculate(data):
    companies = {}
    for symbol, c in data["companies"].items():
        companies[symbol] = {
            "market_cap_cr": c["close"] * c["shares"] / 10_000_000,
            "single_session_turnover_cr": c["traded_value_rupees"] / 10_000_000,
            "close": c["close"],
            "shares": c["shares"],
            "isin": c["isin"],
        }
    historical = {}
    sh = data["sharda_historical"]
    for period in ("fy26", "h1_fy27", "h1_fy26"):
        p = sh[period]
        selected = p["cfo"] - p["gross_capex"] - p["lease_principal"] - p["finance_cash"]
        wc = p["cash_generated_before_tax"] - p["cash_before_wc"]
        historical[period] = {"selected_cash_cr": selected, "working_capital_cash_release_cr": wc, "selected_cash_ex_wc_movement_cr": selected - wc}
    ttm = {key: historical["fy26"][key] + historical["h1_fy27"][key] - historical["h1_fy26"][key] for key in historical["fy26"]}
    historical["ttm_to_20260930"] = ttm
    financial_assets = sum(sh["september_financial_assets"][k] for k in ("cash_equivalents", "current_investments", "other_noncurrent_investments"))
    historical["selected_financial_assets_cr"] = financial_assets
    historical["lease_liabilities_cr"] = sum(sh["september_lease_liability"].values())
    historical["top_three_customer_revenue_share"] = sh["fy26_top_three_customer_revenue"] / sh["fy26_revenue"]
    historical["investment_note_vs_fair_value_table_difference_cr"] = sh["annual_investment_note_quoted_fvtpl"] - sh["annual_fair_value_table_mutual_funds"]
    historical["analytical_price_less_gross_financial_assets_to_cash_ex_wc"] = (companies["SHARDAMOTR"]["market_cap_cr"] - financial_assets) / ttm["selected_cash_ex_wc_movement_cr"]
    st = data["stylam_h1_cash"]
    debt_change = st["current_borrowings_close"] - st["current_borrowings_open"]
    other_change = st["other_current_financial_liabilities_close"] - st["other_current_financial_liabilities_open"]
    stylam = {
        "reported_selected_cash_cr": st["cfo"] - st["gross_capex"] - st["interest_paid"],
        "current_borrowing_change_cr": debt_change,
        "other_current_financial_liability_change_cr": other_change,
        "combined_changes_cr": debt_change + other_change,
        "difference_from_reported_operating_line_cr": debt_change + other_change - st["cfo_other_current_financial_liability_inflow"],
        "cfo_if_borrowing_increase_is_reclassified_cr": st["cfo"] - debt_change,
        "selected_cash_if_borrowing_increase_is_reclassified_cr": st["cfo"] - debt_change - st["gross_capex"] - st["interest_paid"],
        "classification_status": "Exact arithmetic correspondence, possible reclassification, not a certified correction to the issuer cash flow statement",
    }
    sb = data["shivalik_h1_cash"]
    shivalik = {"selected_cash_cr": sb["cfo"] - sb["gross_capex"] - sb["lease_principal"] - sb["interest_paid"]}
    a = data["reverse_assumptions"]
    market_cap = companies["SHARDAMOTR"]["market_cap_cr"]
    shares_cr = data["companies"]["SHARDAMOTR"]["shares"] / 10_000_000
    cost = market_cap * (1 + a["entry_cost"])
    historical_proxy = ttm["selected_cash_ex_wc_movement_cr"]
    points = [(h, g, m, a["primary_terminal_treasury_credit"], "PRIMARY", 1.0) for h in a["horizons"] for g in a["cash_growth_rates"] for m in a["terminal_owner_cash_multiples"]]
    points += [(10, 0.10, 16, t, "TREASURY_CHALLENGE", 1.0) for t in a["treasury_challenge_credits"]]
    points += [(h, 0.10, m, 1000, "RETAINED_CASH_CHALLENGE", a["retained_cash_challenge_payout_fraction"]) for h in a["horizons"] for m in a["terminal_owner_cash_multiples"]]
    reverse, ledger = [], []
    for h, g, m, treasury, kind, payout in points:
        rate = a["required_return"]
        terminal_pv = treasury * (1 - a["exit_cost"]) / (1 + rate) ** h
        cash_pv_factor = payout * sum(((1 + g) / (1 + rate)) ** year for year in range(1, h + 1))
        cash_pv_factor += (1 - payout) * (1 - a["exit_cost"]) * sum((1 + g) ** year for year in range(1, h + 1)) / (1 + rate) ** h
        sale_pv_factor = m * (1 - a["exit_cost"]) * ((1 + g) / (1 + rate)) ** h
        f0 = (cost - terminal_pv) / (cash_pv_factor + sale_pv_factor)
        case = f"H{h}_G{int(g*100)}_M{m}_T{treasury:g}_P{int(payout*100)}"
        point = {"case": case, "kind": kind, "payout_fraction": payout, "horizon_years": h, "growth_rate": g, "terminal_multiple": m, "terminal_treasury_credit_cr": treasury, "required_f0_cr": f0, "required_f0_per_share": f0 / shares_cr, "required_year1_cash_cr": f0 * (1 + g), "required_terminal_annual_cash_cr": f0 * (1 + g) ** h, "entry_price_if_historical_proxy_were_fully_funded_f0": (historical_proxy * (cash_pv_factor + sale_pv_factor) + terminal_pv) / (1 + a["entry_cost"]) / shares_cr}
        pv_total = 0.0
        cumulative_retained = 0.0
        for year in range(1, h + 1):
            generation = f0 * (1 + g) ** year
            distribution = generation * payout
            cumulative_retained += generation * (1 - payout)
            sale = (m * generation + treasury + cumulative_retained) * (1 - a["exit_cost"]) if year == h else 0.0
            receipt = distribution + sale
            pv = receipt / (1 + rate) ** year
            pv_total += pv
            ledger.append({"case": case, "year": year, "required_owner_cash_generated_cr": generation, "required_owner_cash_distribution_cr": distribution, "cumulative_retained_cash_cr": cumulative_retained, "net_terminal_sale_cr": sale, "total_receipt_cr": receipt, "present_value_cr": pv})
        point["present_value_minus_entry_cost_cr"] = pv_total - cost
        assert abs(pv_total - cost) < 1e-8
        reverse.append(point)
    return {"as_of_date": data["as_of_date"], "status": "BOUNDED_REVERSE_ECONOMICS_NOT_RETURN_FORECAST", "companies": companies, "sharda_historical": historical, "stylam_h1": stylam, "shivalik_h1": shivalik, "sharda_reverse_requirements": reverse, "reverse_case_count": len(reverse), "reverse_annual_rows": len(ledger), "independent_investment_validation_units": 0, "calibrated_probabilities": None}, ledger


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    result, ledger = calculate(json.loads((root / "inputs.json").read_text()))
    result_bytes = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
    buff = io.StringIO(newline="")
    writer = csv.DictWriter(buff, fieldnames=list(ledger[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(ledger)
    ledger_bytes = buff.getvalue().encode()
    if args.verify:
        assert result_bytes == (root / "results.json").read_bytes(), "result bytes differ"
        assert ledger_bytes == (root / "annual-ledger.csv").read_bytes(), "ledger bytes differ"
        print("Verified historical cash bridges and 18 reverse cases. No investment validation claimed.")
        return
    for name in ("results.json", "annual-ledger.csv", "run-receipt.json"):
        if (root / name).exists():
            raise FileExistsError("Preserve executed run, create a new version instead: " + name)
    (root / "results.json").write_bytes(result_bytes)
    (root / "annual-ledger.csv").write_bytes(ledger_bytes)
    receipt = {"executed_at_utc": datetime.now(timezone.utc).isoformat(), "python_version": platform.python_version(), "execution_type": "AUTHOR_HISTORICAL_BRIDGE_AND_REVERSE_VALUATION", "independent_investment_validation_units": 0, "files": {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in ("inputs.json", "calculate.py", "results.json", "annual-ledger.csv")}}
    (root / "run-receipt.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"companies": result["companies"], "sharda_historical": result["sharda_historical"], "stylam_h1": result["stylam_h1"], "shivalik_h1": result["shivalik_h1"], "reverse_cases": result["reverse_case_count"]}, indent=2))


if __name__ == "__main__":
    main()
