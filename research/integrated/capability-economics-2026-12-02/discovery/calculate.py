#!/usr/bin/env python3
"""Reproduce bounded discovery arithmetic, not full share-return forecasts."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def npv(rate, cashflows):
    return sum(cash / (1 + rate) ** year for year, cash in enumerate(cashflows))


def irr(cashflows):
    low, high = -0.95, 2.0
    while npv(high, cashflows) > 0:
        high *= 2
    assert npv(low, cashflows) > 0 and npv(high, cashflows) < 0
    for _ in range(160):
        middle = (low + high) / 2
        if npv(middle, cashflows) > 0:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def project_path(parameters, case):
    p = dict(parameters)
    p.update(case)
    start = p["revenue_start_year"]
    last = start + p["operating_years"] - 1
    capital = p["capex_total_cr"]
    prior_wc = 0.0
    cumulative_cash = 0.0
    equity_funded = 0.0
    rows = []
    for year in range(last + 1):
        operating_index = year - start
        capex = capital * p["capex_at_time_zero_fraction"] if year == 0 else 0.0
        if year == 1:
            capex = capital * p["capex_at_end_year_one_fraction"]
        revenue = maintenance = depreciation = 0.0
        if operating_index >= 0:
            ramp = p["first_three_operating_year_utilization"]
            utilization = ramp[min(operating_index, len(ramp) - 1)]
            inflation = (1 + p["nominal_revenue_and_maintenance_inflation"]) ** operating_index
            revenue = capital * p["asset_turn"] * utilization * inflation
            maintenance = capital * p["maintenance_fraction_initial_capex"] * inflation
            depreciation = capital / p["depreciation_years"]
        ebitda = revenue * p["ebitda_margin"]
        tax = max(0, ebitda - depreciation) * p["cash_tax_rate"]
        working_capital = revenue * p["working_capital_fraction_revenue"]
        wc_investment = working_capital - prior_wc
        recovery = working_capital * p["working_capital_recovery_at_end"] if year == last else 0.0
        cash = ebitda - tax - capex - maintenance - wc_investment + recovery
        cumulative_cash += cash
        equity_funded = max(equity_funded, -cumulative_cash)
        rows.append({
            "case": p["name"],
            "year": year,
            "revenue_cr": revenue,
            "ebitda_cr": ebitda,
            "cash_tax_cr": tax,
            "growth_capex_cr": capex,
            "maintenance_cr": maintenance,
            "working_capital_cr": working_capital,
            "working_capital_investment_cr": wc_investment,
            "working_capital_recovery_cr": recovery,
            "unlevered_project_cash_cr": cash,
            "cumulative_project_cash_cr": cumulative_cash,
            "maximum_equity_funding_to_date_cr": equity_funded
        })
        prior_wc = working_capital
    assert abs(sum(r["growth_capex_cr"] for r in rows) - capital) < 1e-9
    assert abs(sum(r["working_capital_investment_cr"] for r in rows) - prior_wc) < 1e-9
    assert sum(r["working_capital_recovery_cr"] for r in rows[:-1]) == 0
    cashflows = [r["unlevered_project_cash_cr"] for r in rows]
    return rows, {
        "name": p["name"],
        "asset_turn": p["asset_turn"],
        "ebitda_margin": p["ebitda_margin"],
        "project_irr": irr(cashflows),
        "npv_cr": {str(r): npv(r, cashflows) for r in p["discount_rates"]},
        "maximum_equity_funding_cr": equity_funded,
        "first_full_utilization_revenue_cr": rows[start + 2]["revenue_cr"],
        "cashflow_years": len(rows),
        "scope": "finite unlevered project, not shareholder IRR"
    }


def build():
    actual = json.loads((HERE / "inputs.json").read_text())
    assumptions = json.loads((HERE / "assumptions.json").read_text())
    prices = json.loads((HERE / "price_reference.json").read_text())
    price_rows = {r["TckrSymb"]: r for r in prices["rows"]}
    expected = {
        "PRICOLLTD": "INE726V01018",
        "RISHABH": "INE0N2P01017",
        "FOSECOIND": "INE519A01011"
    }
    for symbol, isin in expected.items():
        assert price_rows[symbol]["ISIN"] == isin
        assert price_rows[symbol]["TradDt"] == "2026-12-01"
        assert price_rows[symbol]["SctySrs"] == "EQ"
    price = {k: float(v["ClsPric"]) for k, v in price_rows.items()}

    p = actual["pricol"]
    h = p["h1_fy27"]
    deal_value_per_share = p["maximum_promoter_consideration_cr"] * 1e7 / p["promoter_shares_to_be_sold"]
    pricol = {
        "price_rupees": price["PRICOLLTD"],
        "market_cap_cr": price["PRICOLLTD"] * p["issued_shares"] / 1e7,
        "maximum_promoter_transaction_value_per_share_rupees": deal_value_per_share,
        "illustrative_residual_price_rupees": price["PRICOLLTD"] - deal_value_per_share,
        "illustrative_residual_equity_value_cr": (price["PRICOLLTD"] - deal_value_per_share) * p["issued_shares"] / 1e7,
        "cash_proceeds_to_listed_company_from_promoter_sale_cr": 0,
        "h1_cfo_after_cash_capex_leases_and_interest_cr": h["cfo_cr"] - h["ppe_and_investment_property_cash_cr"] - h["capital_advances_and_creditors_cash_cr"] - h["lease_principal_cr"] - h["finance_cost_cash_cr"],
        "same_cash_diagnostic_including_asset_sales_cr": h["cfo_cr"] - h["ppe_and_investment_property_cash_cr"] - h["capital_advances_and_creditors_cash_cr"] - h["lease_principal_cr"] - h["finance_cost_cash_cr"] + h["asset_sale_proceeds_cr"],
        "reported_borrowings_less_cash_cr": h["borrowings_current_cr"] + h["borrowings_noncurrent_cr"] - h["cash_cr"],
        "trade_working_capital_cr": h["inventories_cr"] + h["trade_receivables_cr"] - h["trade_payables_cr"],
        "limits": "Transaction anchor is conditional maximum consideration per sold promoter share. It is not an announced public offer price or floor. Residual is a diagnostic, not fair value. Historical cash is not recurring owner cash."
    }
    project_parameters = assumptions["pricol_p3l_project"]
    project_rows, project_results = [], []
    for case in project_parameters["cases"]:
        rows, result = project_path(project_parameters, case)
        project_rows.extend(rows)
        project_results.append(result)
    low, high = 0.0, 0.5
    for _ in range(100):
        middle = (low + high) / 2
        _, result = project_path(project_parameters, {"name": "break_even", "asset_turn": 3.0, "ebitda_margin": middle})
        if result["npv_cr"]["0.12"] < 0:
            low = middle
        else:
            high = middle
    pricol["project_cases"] = project_results
    pricol["project_margin_for_zero_npv_at_12pct"] = (low + high) / 2

    r = actual["rishabh"]
    h = r["h1_fy27"]
    assert r["shares_september_30"] + r["october_22_scheme_a_shares"] + r["october_22_scheme_b_shares"] == r["issued_shares_after_october_22"]
    selected_cash = h["cfo_cr"] - h["ppe_and_intangibles_cash_cr"] - h["lease_principal_cr"] - h["interest_cash_cr"]
    narrow_net_cash = h["cash_cr"] + h["other_current_bank_balances_cr"] - h["borrowings_noncurrent_cr"] - h["borrowings_current_cr"]
    rishabh = {
        "price_rupees": price["RISHABH"],
        "issued_shares_after_october_22": r["issued_shares_after_october_22"],
        "market_cap_cr": price["RISHABH"] * r["issued_shares_after_october_22"] / 1e7,
        "cfo_after_cash_capex_leases_and_interest_cr": selected_cash,
        "after_capital_subsidy_refund_cr": selected_cash - h["capital_subsidy_refund_cr"],
        "after_subsidy_refund_and_economic_sbc_addback_reversal_cr": selected_cash - h["capital_subsidy_refund_cr"] - h["share_based_payment_cfo_addback_cr"],
        "selected_net_cash_excluding_other_noncurrent_financial_assets_cr": narrow_net_cash,
        "difference_to_management_net_cash_claim_cr": h["management_net_cash_claim_cr"] - narrow_net_cash,
        "adjusted_ebitda_less_esop_sar_and_wht_cr": h["group_adjusted_ebitda_cr"] - h["esop_and_sar_excluded_from_adjusted_ebitda_cr"] - h["withholding_tax_provision_excluded_from_adjusted_ebitda_cr"],
        "limits": "Group historical cash diagnostic precedes minority claims, debt principal and future renewal or growth. Not annualized as a forecast. Narrow cash subtotal is not alleged to refute issuer broader net cash definition. No assumed distributable treasury credit."
    }

    f = actual["foseco"]
    e = assumptions["foseco_event"]
    total_public = f["issued_shares"] - f["promoter_shares_indirectly_acquired"]
    acceptance = min(1.0, f["offer_shares"] / total_public)
    entry_date = dt.date.fromisoformat(e["entry_date"])
    enhancement_start = dt.date.fromisoformat(f["enhancement_start"])
    entry_cost = price["FOSECOIND"] * (1 + e["entry_cost_fraction"])
    event_rows = []
    for date_string in e["dps_dates"]:
        dps = dt.date.fromisoformat(date_string)
        settle = dps + dt.timedelta(days=e["settlement_days_after_dps"])
        accrual_days = (dps - enhancement_start).days
        horizon_years = (settle - entry_date).days / e["annualized_return_day_count"]
        offer = f["initial_offer_price_rupees"] * (1 + f["enhancement_rate_simple_per_year"] * accrual_days / e["day_count_enhancement"])
        for residual in e["residual_prices_rupees"]:
            proceeds = (acceptance * offer + (1 - acceptance) * residual) * (1 - e["exit_cost_fraction"])
            event_rows.append({
                "hypothetical_dps_date": date_string,
                "hypothetical_settlement_date": settle.isoformat(),
                "enhancement_days": accrual_days,
                "offer_price_if_proceeding_rupees": offer,
                "hypothetical_residual_price_rupees": residual,
                "assumed_acceptance_fraction": acceptance,
                "holding_years": horizon_years,
                "after_cost_total_return": proceeds / entry_cost - 1,
                "after_cost_annualized_return": (proceeds / entry_cost) ** (1 / horizon_years) - 1
            })
    break_date = dt.date.fromisoformat(e["break_date"])
    break_years = (break_date - entry_date).days / e["annualized_return_day_count"]
    break_rows = [{
        "hypothetical_break_date": break_date.isoformat(),
        "hypothetical_exit_price_rupees": residual,
        "after_cost_total_return": residual * (1 - e["exit_cost_fraction"]) / entry_cost - 1,
        "after_cost_annualized_return": (residual * (1 - e["exit_cost_fraction"]) / entry_cost) ** (1 / break_years) - 1
    } for residual in e["break_prices_rupees"]]
    foseco = {
        "price_rupees": price["FOSECOIND"],
        "market_cap_cr": price["FOSECOIND"] * f["issued_shares"] / 1e7,
        "initial_offer_spread_before_costs": f["initial_offer_price_rupees"] / price["FOSECOIND"] - 1,
        "public_shares": total_public,
        "all_public_tender_acceptance_illustration": acceptance,
        "event_sensitivities": event_rows,
        "failed_deal_sensitivities": break_rows,
        "standalone_nine_month_revenue_growth": f["cy2026_nine_months"]["standalone_revenue_cr"] / f["cy2026_nine_months"]["prior_standalone_revenue_cr"] - 1,
        "mehsana_consideration_to_cy2025_revenue": f["mehsana"]["proposed_consideration_cr"] / f["mehsana"]["cy2025_revenue_cr"],
        "limits": "Conditional event sensitivity, not a forecast, arbitrage recommendation, guaranteed floor or guaranteed acceptance. No full underlying Foseco valuation completed."
    }
    results = {
        "assessment_date_ist": actual["assessment_date_ist"],
        "price_date": "2026-12-01",
        "classification": actual["classification"],
        "probabilities": None,
        "pricol": pricol,
        "rishabh": rishabh,
        "foseco": foseco
    }
    json_text = json.dumps(results, indent=2, ensure_ascii=False) + "\n"
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=list(project_rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(project_rows)
    return {"results.json": json_text, "project_annual.csv": buffer.getvalue()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    for name, content in build().items():
        if args.verify:
            assert (HERE / name).read_bytes() == content.encode("utf-8"), name
        else:
            (HERE / name).write_text(content, encoding="utf-8", newline="")
    print("Discovery diagnostics reproduce exactly" if args.verify else "Discovery diagnostics written")


if __name__ == "__main__":
    main()
