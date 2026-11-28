#!/usr/bin/env python3
"""Shilchar prospective owner-return model, as of NSE close 27 November 2026.

All company amounts are INR crore, shares are crore, prices are INR per share.
Forward years are successive 12-month periods ending 27 November 2027 onward.
The September balance sheet is the latest disclosed opening balance sheet.
This is a transparent scenario model, not an estimate of scenario probabilities.

Run: python industrial_model.py              # emit reproducible model results
     python industrial_model.py --write      # replace model_results in industrial.json
"""

import copy
import json
import math
import sys
from pathlib import Path

PRICE = 3126.40
SHARES_CR = 1.14402
TTM_REVENUE_CR = 651.9399 + 327.2202 - 330.0308
TTM_PAT_CR = 158.1611 + 53.8416 - 87.4318
OPENING_CASH_CR = (18522.20 + 294.77) / 100
OPENING_TRADE_NWC_CR = (9608.81 + 18988.46 - 1260.32 - 8590.46) / 100
OPENING_PPE_AND_CWIP_CR = (6690.97 + 14.81 + 3376.72) / 100

COMMON = {
    "tax_rate": 0.2517,
    "depreciation_to_sales": 0.01,
    "maintenance_capex_to_sales": 0.015,
    "gross_cash_yield": 0.04,
    "borrowing_cost": 0.095,
    "cash_floor_to_sales": 0.05,
    "payout_ratio": 0.10,
    "post_expansion_revenue_capacity_cr": 1500.0,
    "incremental_sales_to_growth_capex": 4.0,
    "opening_cash_cr": OPENING_CASH_CR,
    "opening_trade_nwc_cr": OPENING_TRADE_NWC_CR,
    "opening_debt_cr": 0.0,
    "opening_ppe_and_cwip_cr": OPENING_PPE_AND_CWIP_CR,
    "shares_cr": SHARES_CR,
    "annual_dilution_rate": 0.0,
    "other_operating_income_cr": 0.0,
    "exceptional_items_cr": 0.0,
    "nci_cr": 0.0,
    "associates_pat_cr": 0.0,
}

SCENARIOS = {
    "adverse": {
        "revenue_cr": [725, 800, 900, 1000, 1100] + [1100 * 1.03 ** n for n in range(1, 6)],
        "ebitda_margin": [0.17] + [0.16] * 9,
        "trade_nwc_to_sales": [0.38] + [0.40] * 9,
        "remaining_phase3_capex_cr": [110, 10] + [0] * 8,
        "terminal_operating_earnings_multiple": 12.0,
    },
    "base": {
        "revenue_cr": [825, 1000, 1200, 1350, 1500] + [1500 * 1.05 ** n for n in range(1, 6)],
        "ebitda_margin": [0.215, 0.225, 0.225, 0.22, 0.22, 0.22, 0.215, 0.21, 0.205, 0.20],
        "trade_nwc_to_sales": [0.30] * 10,
        "remaining_phase3_capex_cr": [80, 10] + [0] * 8,
        "terminal_operating_earnings_multiple": 18.0,
    },
    "favorable": {
        "revenue_cr": [900, 1200, 1450, 1650, 1850] + [1850 * 1.08 ** n for n in range(1, 6)],
        "ebitda_margin": [0.24, 0.255, 0.26, 0.255, 0.25] + [0.25] * 5,
        "trade_nwc_to_sales": [0.25] * 10,
        "remaining_phase3_capex_cr": [65, 10] + [0] * 8,
        "terminal_operating_earnings_multiple": 23.0,
    },
}


def simulate(scenario, overrides=None):
    """Debt is a disclosed financing need, not an assertion a facility is available.

    Loans draw at period end to meet a 5% sales cash reserve. Dividends are capped
    by cash after capex and debt repayment. No debt-funded distributions. No new
    equity is assumed. A separate dilution sensitivity has zero issue proceeds
    and represents loss of economic ownership, not a proposed funding plan.
    """
    c = {**COMMON, **copy.deepcopy(scenario), **(overrides or {})}
    cash = c["opening_cash_cr"]
    debt = c["opening_debt_cr"]
    nwc = c["opening_trade_nwc_cr"]
    ppe = c["opening_ppe_and_cwip_cr"]
    shares = c["shares_cr"]
    funded_capacity = c["post_expansion_revenue_capacity_cr"]
    rows = []
    for i, sales in enumerate(c["revenue_cr"]):
        opening_cash, opening_debt, opening_nwc, opening_ppe = cash, debt, nwc, ppe
        margin = c["ebitda_margin"][i]
        ebitda = sales * margin
        depreciation = sales * c["depreciation_to_sales"]
        ebit = ebitda - depreciation
        core_nopat = ebit * (1 - c["tax_rate"])
        interest_income = opening_cash * c["gross_cash_yield"]
        finance_cost = opening_debt * c["borrowing_cost"]
        pat = (ebit + interest_income - finance_cost) * (1 - c["tax_rate"])
        nwc = sales * c["trade_nwc_to_sales"][i]
        delta_nwc = nwc - opening_nwc
        maintenance = sales * c["maintenance_capex_to_sales"]
        # Pay for expansion beyond the disclosed phase-3 revenue potential one
        # year before the associated model sales. No free perpetual capacity.
        capacity_requirement = max(sales, c["revenue_cr"][i + 1] if i + 1 < len(c["revenue_cr"]) else sales)
        additional_sales_capacity = max(0.0, capacity_requirement - funded_capacity)
        incremental_growth = additional_sales_capacity / c["incremental_sales_to_growth_capex"]
        funded_capacity = max(funded_capacity, capacity_requirement)
        phase3 = c["remaining_phase3_capex_cr"][i]
        capex = maintenance + phase3 + incremental_growth
        # Positive interest receipts are included as cash income, independently
        # of statutory cash-flow classification. No FX or MF revaluation gain.
        cash_from_operations = pat + depreciation - delta_nwc
        owner_fcf = cash_from_operations - capex
        pre_distribution_cash = opening_cash + owner_fcf
        cash_floor = sales * c["cash_floor_to_sales"]
        debt_repayment = min(opening_debt, max(0.0, pre_distribution_cash - cash_floor))
        debt -= debt_repayment
        cash = pre_distribution_cash - debt_repayment
        debt_draw = max(0.0, cash_floor - cash)
        cash += debt_draw
        debt += debt_draw
        dividends = min(max(0.0, pat) * c["payout_ratio"], max(0.0, cash - cash_floor))
        cash -= dividends
        shares *= 1 + c["annual_dilution_rate"]
        ppe = opening_ppe + capex - depreciation
        invested_capital = (opening_ppe + ppe + opening_nwc + nwc) / 2
        rows.append({
            "year": i + 1, "period_end": f"{2027 + i}-11-27",
            "revenue_cr": sales, "ebitda_margin": margin, "ebitda_cr": ebitda,
            "depreciation_cr": depreciation, "ebit_cr": ebit, "core_nopat_cr": core_nopat,
            "interest_income_cr": interest_income, "finance_cost_cr": finance_cost,
            "pat_cr": pat, "shares_cr": shares, "eps": pat / shares,
            "opening_cash_cr": opening_cash, "opening_debt_cr": opening_debt,
            "trade_nwc_cr": nwc, "incremental_trade_nwc_cr": delta_nwc,
            "cash_from_operations_cr": cash_from_operations,
            "maintenance_capex_cr": maintenance, "phase3_capex_cr": phase3,
            "further_growth_capex_cr": incremental_growth, "total_capex_cr": capex,
            "owner_fcf_cr": owner_fcf, "dividends_cr": dividends,
            "dividend_per_share": dividends / shares, "debt_draw_cr": debt_draw,
            "debt_repayment_cr": debt_repayment, "closing_cash_cr": cash,
            "closing_debt_cr": debt, "cash_floor_cr": cash_floor,
            "closing_net_ppe_cr": ppe,
            "illustrative_operating_roic": core_nopat / invested_capital,
        })
        assert cash >= cash_floor - 1e-8 and ppe >= 0 and shares > 0
        assert abs(cash - (opening_cash + owner_fcf + debt_draw - debt_repayment - dividends)) < 1e-8
    return c, rows


def bisect_root(fn, low, high):
    lo, hi = fn(low), fn(high)
    if lo * hi > 0:
        return None
    for _ in range(150):
        mid = (low + high) / 2
        val = fn(mid)
        if lo * val <= 0:
            high = mid
        else:
            low, lo = mid, val
    return (low + high) / 2


def horizon_result(config, rows, horizon, price=PRICE):
    chosen = rows[:horizon]
    end = chosen[-1]
    operating_value = end["core_nopat_cr"] * config["terminal_operating_earnings_multiple"]
    # The operating earnings multiple values a going concern with its required
    # operating liquidity. Only cash above that reserve is an extra asset.
    excess_cash = max(0.0, end["closing_cash_cr"] - end["cash_floor_cr"])
    terminal_value = operating_value + excess_cash - end["closing_debt_cr"]
    terminal_per_share = terminal_value / end["shares_cr"]
    cashflows = [r["dividend_per_share"] for r in chosen]
    cashflows[-1] += terminal_per_share
    def pv(rate):
        return sum(cf / (1 + rate) ** (i + 1) for i, cf in enumerate(cashflows))
    irr = bisect_root(lambda r: pv(r) - price, -0.90, 3.0)
    return {
        "horizon_years": horizon, "entry_price": price,
        "terminal_operating_value_cr": operating_value,
        "terminal_required_operating_cash_cr": end["cash_floor_cr"],
        "terminal_excess_cash_cr": excess_cash,
        "terminal_net_cash_cr": excess_cash - end["closing_debt_cr"],
        "terminal_value_per_share": terminal_per_share,
        "cumulative_dividends_per_share": sum(r["dividend_per_share"] for r in chosen),
        "cashflows_per_share": cashflows, "annualized_return": irr,
        "maximum_entry_price_by_return_preference": {str(r): pv(r) for r in (0.08, 0.10, 0.12)},
        "revenue_cagr_from_latest_ttm": (end["revenue_cr"] / TTM_REVENUE_CR) ** (1 / horizon) - 1,
        "cumulative_owner_fcf_cr": sum(r["owner_fcf_cr"] for r in chosen),
        "cumulative_capex_cr": sum(r["total_capex_cr"] for r in chosen),
        "incremental_trade_nwc_cr": end["trade_nwc_cr"] - OPENING_TRADE_NWC_CR,
        "peak_debt_cr": max(r["closing_debt_cr"] for r in chosen),
        "minimum_cash_cr": min(r["closing_cash_cr"] for r in chosen),
    }


def reverse_requirements():
    out = []
    for years in (5, 10):
        for pref in (0.08, 0.10, 0.12):
            def solve_growth(g):
                s = copy.deepcopy(SCENARIOS["base"])
                s["revenue_cr"] = [TTM_REVENUE_CR * (1 + g) ** (i + 1) for i in range(10)]
                s["ebitda_margin"] = [0.22] * 10
                c, rr = simulate(s)
                return horizon_result(c, rr, years)["maximum_entry_price_by_return_preference"][str(pref)] - PRICE
            growth = bisect_root(solve_growth, -0.02, 0.50)
            def solve_margin(m):
                s = copy.deepcopy(SCENARIOS["base"])
                s["ebitda_margin"] = [m] * 10
                c, rr = simulate(s)
                return horizon_result(c, rr, years)["maximum_entry_price_by_return_preference"][str(pref)] - PRICE
            margin = bisect_root(solve_margin, 0.05, 0.45)
            c, rr = simulate(SCENARIOS["base"])
            end = rr[years - 1]
            div_pv = sum(r["dividend_per_share"] / (1 + pref) ** r["year"] for r in rr[:years])
            equity_required = (PRICE - div_pv) * (1 + pref) ** years * end["shares_cr"]
            excess_cash = max(0.0, end["closing_cash_cr"] - end["cash_floor_cr"])
            multiple = (equity_required - excess_cash + end["closing_debt_cr"]) / end["core_nopat_cr"]
            out.append({"horizon_years": years, "return_preference": pref,
                "constant_revenue_cagr_required_at_22pct_margin_and_18x_exit": growth,
                "implied_terminal_revenue_cr": TTM_REVENUE_CR * (1 + growth) ** years if growth is not None else None,
                "constant_ebitda_margin_required_on_base_revenue_and_18x_exit": margin,
                "exit_operating_earnings_multiple_required_on_base_path": multiple})
    return out


def build():
    out = {"model_version": "1.1", "scenario_probabilities": None,
           "price": PRICE, "shares_cr": SHARES_CR, "market_cap_cr": PRICE * SHARES_CR,
           "ttm_revenue_cr": TTM_REVENUE_CR, "ttm_reported_owner_pat_cr": TTM_PAT_CR,
           "ttm_reported_pe": PRICE * SHARES_CR / TTM_PAT_CR,
           "common_assumptions": COMMON, "scenario_assumptions": SCENARIOS,
           "scenarios": {}, "reverse_requirements": reverse_requirements()}
    for name, scenario in SCENARIOS.items():
        c, rows = simulate(scenario)
        out["scenarios"][name] = {"annual_rows": rows,
            "horizons": {str(n): horizon_result(c, rows, n) for n in (5, 10)},
            "financing_status": "internally_funded" if max(r["closing_debt_cr"] for r in rows) == 0 else "external_funding_required"}
    sensitivity = []
    for margin in (0.16, 0.20, 0.22, 0.25):
        for multiple in (12, 18, 23):
            s = copy.deepcopy(SCENARIOS["base"])
            s["ebitda_margin"] = [margin] * 10
            s["terminal_operating_earnings_multiple"] = multiple
            c, rows = simulate(s)
            sensitivity.append({"constant_margin": margin, "exit_multiple": multiple,
                "horizons": {str(n): horizon_result(c, rows, n) for n in (5, 10)}})
    out["margin_multiple_sensitivity"] = sensitivity
    stress = copy.deepcopy(SCENARIOS["adverse"])
    stress["trade_nwc_to_sales"] = [0.50, 0.50] + [0.40] * 8
    c, rows = simulate(stress, {"opening_cash_cr": OPENING_CASH_CR * 0.85})
    out["liquidity_stress"] = {"assumptions": "Adverse operations plus 50% trade NWC in years 1-2 and 15% opening liquid-asset haircut. Borrowings shown are a financing need, not verified committed credit.",
        "annual_rows": rows, "peak_debt_cr": max(r["closing_debt_cr"] for r in rows)}
    dilution = (1.10 ** 0.10) - 1
    c, rows = simulate(SCENARIOS["base"], {"annual_dilution_rate": dilution})
    out["ten_percent_cumulative_dilution_stress"] = {
        "note": "10% more shares by year 10, zero assumed issue proceeds. Ownership sensitivity only, not expected issuance or a funding plan.",
        "horizons": {str(n): horizon_result(c, rows, n) for n in (5, 10)}}
    c, rows = simulate(SCENARIOS["base"], {"payout_ratio": 0.50})
    out["higher_payout_sensitivity"] = {"note": "50% of PAT paid subject to cash reserve and funded capex, versus 10% base. Not issuer guidance.",
        "horizons": {str(n): horizon_result(c, rows, n) for n in (5, 10)}}
    return out


if __name__ == "__main__":
    result = build()
    if "--write" in sys.argv:
        target = Path(__file__).with_name("industrial.json")
        doc = json.loads(target.read_text()) if target.exists() else {}
        doc["model_results"] = result
        target.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
        print(f"Updated {target}")
    else:
        print(json.dumps(result, indent=2))
