#!/usr/bin/env python3
"""Roto Pumps conditional owner-return model, 29 Nov 2026, INR crore.

Standard library only. Run `python roto_model.py` for machine-readable results.
The source facts and scenario explanations are in roto.json / roto.md.
Five and ten years are holding periods from the 27 Nov 2026 close, not FY labels.
September 2026 balances proxy the valuation-date opening balance sheet.

No probabilities, recommendation, personal tax, transaction costs or new debt.
Any funding deficit is explicitly financed by a hypothetical discounted equity
issue, diluting an existing shareholder who does not subscribe. Availability of
such an issue is a scenario assumption, not an announced corporate action.
"""

from copy import deepcopy
import json
import math

MODEL_VERSION = "1.0"
PRICE = 69.98
SHARES_CR = 188_445_660 / 10_000_000
TTM_REVENUE = 284.6475 - 130.6475 + 175.7418
TTM_OWNER_PAT = 24.7568 - 12.2546 + 29.8304
START_CASH = 20.6674
START_BANK_DEBT = 0.7517 + 21.4970
START_TRADE_WC = 77.8436 + 90.1560 - 6.6566 - 19.9093
# Ancillary current assets contain tax balances and derivatives. No reliable
# September split is supplied. Do not manufacture a measured opening balance.
# Fund a new 3%-of-sales ancillary liquidity allowance in base year 1 instead.
START_ANCILLARY_WC_ALLOWANCE = 0.0
REQUIRED_CASH_RATIO = 0.05
PREFERENCES = (0.08, 0.10, 0.12)
CCIL_10Y_QUOTED = 0.072805
CCIL_5Y_QUOTED = 0.071521

COMMON = {
    "cash_tax_rate": 0.27,
    "bank_interest_rate": 0.095,
    # September current lease liabilities are Rs8.2808cr. Budget their cash
    # settlement plus about Rs1.31cr interest (twice H1 lease interest), rounded.
    "lease_cash_year1_floor_cr": 9.6,
    "payout_ratio_of_cash_profit": 0.15,
    "required_cash_ratio": REQUIRED_CASH_RATIO,
    "new_bank_debt_allowed_cr": 0.0,
    "equity_issue_discount_to_entry_price": 0.25,
    "equity_issue_cost_ratio": 0.03,
    "future_nci_ratio": 0.0,
    "annual_unfunded_share_dilution": 0.0,
    "acquisition_cash_cr_annual": 0.0,
    "oneoff_extra_cash_cr_year1": 0.0,
    "treasury_income_cr_annual": 0.0,
    "terminal_excess_cash_recovery": 1.0,
}

SCENARIOS = {
    "adverse": dict(COMMON, first_year_revenue_cr=335.0,
                    growth_years_2_to_5=0.04, growth_years_6_to_10=0.03,
                    ebitda_margin_y1=0.19, ebitda_margin_y5=0.18,
                    ebitda_margin_y10=0.18, lease_cash_ratio=0.022,
                    nonlease_da_ratio=0.048, maintenance_capex_ratio=0.05,
                    incremental_sales_per_growth_capex=2.5,
                    trade_wc_ratio=0.52, ancillary_wc_ratio=0.04,
                    cash_tax_rate=0.29, terminal_growth=0.03,
                    terminal_fcff_multiple=12.0,
                    equity_issue_discount_to_entry_price=0.40),
    "base": dict(COMMON, first_year_revenue_cr=370.0,
                 growth_years_2_to_5=0.12, growth_years_6_to_10=0.08,
                 ebitda_margin_y1=0.24, ebitda_margin_y5=0.23,
                 ebitda_margin_y10=0.23, lease_cash_ratio=0.02,
                 nonlease_da_ratio=0.045, maintenance_capex_ratio=0.045,
                 incremental_sales_per_growth_capex=3.5,
                 trade_wc_ratio=0.45, ancillary_wc_ratio=0.03,
                 terminal_growth=0.04, terminal_fcff_multiple=16.0),
    "favorable": dict(COMMON, first_year_revenue_cr=400.0,
                      growth_years_2_to_5=0.18, growth_years_6_to_10=0.12,
                      ebitda_margin_y1=0.26, ebitda_margin_y5=0.26,
                      ebitda_margin_y10=0.25, lease_cash_ratio=0.018,
                      nonlease_da_ratio=0.04, maintenance_capex_ratio=0.04,
                      incremental_sales_per_growth_capex=4.5,
                      trade_wc_ratio=0.40, ancillary_wc_ratio=0.02,
                      cash_tax_rate=0.26, terminal_growth=0.05,
                      terminal_fcff_multiple=20.0),
}


def margin_at(p, year):
    if year <= 5:
        return p["ebitda_margin_y1"] + (year - 1) / 4 * (
            p["ebitda_margin_y5"] - p["ebitda_margin_y1"])
    return p["ebitda_margin_y5"] + (year - 5) / 5 * (
        p["ebitda_margin_y10"] - p["ebitda_margin_y5"])


def annual_path(p, years=10, price=PRICE):
    """Annual sources-and-uses. Equity funding is the last explicit funding source.

    Cash EBITDA excludes all other income. Lease payments are full cash rent,
    replacing lease depreciation/interest. Tax uses a cash-rental tax proxy.
    Debt repayments precede dividends. No dividend or repayment borrows cash.
    Other income, minority leakage, acquisitions and dilution are explicit.
    """
    cash, debt, shares = START_CASH, START_BANK_DEBT, SHARES_CR
    revenue, trade_wc, ancillary_wc = TTM_REVENUE, START_TRADE_WC, START_ANCILLARY_WC_ALLOWANCE
    rows = []
    for year in range(1, years + 1):
        opening_cash, opening_debt, opening_shares = cash, debt, shares
        prior_revenue = revenue
        revenue = (p["first_year_revenue_cr"] if year == 1 else revenue *
                   (1 + p["growth_years_2_to_5"] if year <= 5 else
                    1 + p["growth_years_6_to_10"]))
        ebitda = revenue * margin_at(p, year)
        lease = max(revenue * p["lease_cash_ratio"],
                    p["lease_cash_year1_floor_cr"] if year == 1 else 0.0)
        own_da = revenue * p["nonlease_da_ratio"]
        interest = opening_debt * p["bank_interest_rate"]
        cash_profit_before_tax = ebitda - lease - own_da - interest + p["treasury_income_cr_annual"]
        tax = max(0.0, cash_profit_before_tax) * p["cash_tax_rate"]
        cash_profit_after_tax = cash_profit_before_tax - tax
        nci_cash = max(0.0, cash_profit_after_tax) * p["future_nci_ratio"]
        next_trade_wc = revenue * p["trade_wc_ratio"]
        next_ancillary_wc = revenue * p["ancillary_wc_ratio"]
        delta_trade_wc = next_trade_wc - trade_wc
        delta_ancillary_wc = next_ancillary_wc - ancillary_wc
        trade_wc, ancillary_wc = next_trade_wc, next_ancillary_wc
        maintenance = revenue * p["maintenance_capex_ratio"]
        growth_capex = max(0.0, revenue - prior_revenue) / p["incremental_sales_per_growth_capex"]
        extra_cash = p["oneoff_extra_cash_cr_year1"] if year == 1 else 0.0
        owner_cash_before_financing = (ebitda - lease - interest - tax - nci_cash
            + p["treasury_income_cr_annual"] - delta_trade_wc - delta_ancillary_wc
            - maintenance - growth_capex - p["acquisition_cash_cr_annual"] - extra_cash)
        required_cash = revenue * p["required_cash_ratio"]
        cash += owner_cash_before_financing
        net_equity_raised, gross_equity_raised, issue_costs, issued_shares = 0.0, 0.0, 0.0, 0.0
        if cash < required_cash:
            net_equity_raised = required_cash - cash
            gross_equity_raised = net_equity_raised / (1 - p["equity_issue_cost_ratio"])
            issue_costs = gross_equity_raised - net_equity_raised
            issue_price = price * (1 - p["equity_issue_discount_to_entry_price"])
            issued_shares = gross_equity_raised / issue_price
            shares += issued_shares
            cash += net_equity_raised
        unfunded_new_shares = shares * p["annual_unfunded_share_dilution"]
        shares += unfunded_new_shares
        debt_repayment = min(debt, max(0.0, cash - required_cash))
        debt -= debt_repayment
        cash -= debt_repayment
        desired_dividend = p["payout_ratio_of_cash_profit"] * max(0.0, cash_profit_after_tax - nci_cash)
        dividend = min(desired_dividend, max(0.0, cash - required_cash))
        cash -= dividend
        cash_bridge_residual = cash - (opening_cash + owner_cash_before_financing
                                       + net_equity_raised - debt_repayment - dividend)
        rows.append({
            "year": year, "revenue_cr": revenue, "ebitda_margin": margin_at(p, year),
            "cash_ebitda_cr": ebitda, "cash_lease_cr": lease, "nonlease_da_proxy_cr": own_da,
            "cash_profit_after_tax_cr": cash_profit_after_tax, "cash_tax_cr": tax,
            "bank_interest_cr": interest, "nci_cash_cr": nci_cash,
            "trade_wc_cr": trade_wc, "ancillary_wc_allowance_cr": ancillary_wc,
            "delta_trade_wc_cr": delta_trade_wc, "delta_ancillary_wc_cr": delta_ancillary_wc,
            "maintenance_capex_cr": maintenance, "growth_capex_cr": growth_capex,
            "acquisition_cash_cr": p["acquisition_cash_cr_annual"], "extra_cash_cr": extra_cash,
            "owner_cash_before_financing_cr": owner_cash_before_financing,
            "opening_cash_cr": opening_cash, "required_operating_cash_cr": required_cash,
            "gross_equity_raised_cr": gross_equity_raised, "issue_costs_cr": issue_costs,
            "net_equity_raised_cr": net_equity_raised, "new_issued_shares_cr": issued_shares,
            "unfunded_new_shares_cr": unfunded_new_shares, "closing_shares_cr": shares,
            "bank_debt_repaid_cr": debt_repayment, "closing_bank_debt_cr": debt,
            "cash_dividend_cr": dividend, "dividend_per_share": dividend / shares,
            "closing_cash_cr": cash, "cash_bridge_residual_cr": cash_bridge_residual,
        })
        assert abs(cash_bridge_residual) < 1e-7
        assert cash + 1e-8 >= required_cash and debt >= -1e-8
        assert shares + 1e-10 >= opening_shares and debt <= opening_debt + 1e-10
    return rows


def terminal(p, row):
    """Forward mature FCFF funds the stated terminal growth, including cash reserve.

    Equity = FCFF * multiple + recoverable excess cash - bank debt.
    Required operating cash, WC and PPE are embodied in operations, never added.
    No separate lease debt deduction because full ongoing lease cash is expensed.
    """
    sales = row["revenue_cr"] * (1 + p["terminal_growth"])
    delta_sales = sales - row["revenue_cr"]
    ebitda = sales * row["ebitda_margin"]
    lease = sales * p["lease_cash_ratio"]
    own_da = sales * p["nonlease_da_ratio"]
    tax = max(0.0, ebitda - lease - own_da) * p["cash_tax_rate"]
    maintenance = sales * p["maintenance_capex_ratio"]
    growth_capex = delta_sales / p["incremental_sales_per_growth_capex"]
    growth_wc = delta_sales * (p["trade_wc_ratio"] + p["ancillary_wc_ratio"])
    growth_cash_reserve = delta_sales * p["required_cash_ratio"]
    nci = max(0.0, ebitda - lease - own_da - tax) * p["future_nci_ratio"]
    fcff = ebitda - lease - tax - maintenance - growth_capex - growth_wc - growth_cash_reserve - nci - p["acquisition_cash_cr_annual"]
    operating_value = max(0.0, fcff) * p["terminal_fcff_multiple"]
    surplus_cash = max(0.0, row["closing_cash_cr"] - row["required_operating_cash_cr"])
    equity_value = max(0.0, operating_value + surplus_cash * p["terminal_excess_cash_recovery"] - row["closing_bank_debt_cr"])
    return {
        "forward_revenue_cr": sales, "forward_ebitda_cr": ebitda, "forward_lease_cash_cr": lease,
        "forward_cash_tax_cr": tax, "forward_maintenance_capex_cr": maintenance,
        "forward_growth_capex_cr": growth_capex, "forward_growth_wc_cr": growth_wc,
        "forward_required_cash_increase_cr": growth_cash_reserve,
        "forward_fcff_cr": fcff, "fcff_multiple": p["terminal_fcff_multiple"],
        "operating_value_cr": operating_value, "surplus_cash_cr": surplus_cash,
        "required_cash_excluded_cr": row["required_operating_cash_cr"],
        "bank_debt_deducted_cr": row["closing_bank_debt_cr"],
        "equity_value_cr": equity_value, "exit_price_per_share": equity_value / row["closing_shares_cr"],
    }


def npv(rate, cashflows):
    return sum(c / (1 + rate) ** t for t, c in enumerate(cashflows))


def irr(cashflows):
    lo, hi = -0.99, 2.0
    while npv(hi, cashflows) > 0:
        hi *= 2
    for _ in range(150):
        mid = (lo + hi) / 2
        if npv(mid, cashflows) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def horizon_result(p, years, price=PRICE):
    rows = annual_path(p, years, price)
    term = terminal(p, rows[-1])
    flows = [-price] + [r["dividend_per_share"] for r in rows]
    flows[-1] += term["exit_price_per_share"]
    return {
        "holding_years": years, "entry_price": price, "irr": irr(flows),
        "cashflows_per_original_share": flows, "terminal": term,
        "cumulative_dividend_per_original_share": sum(r["dividend_per_share"] for r in rows),
        "cumulative_maintenance_capex_cr": sum(r["maintenance_capex_cr"] for r in rows),
        "cumulative_growth_capex_cr": sum(r["growth_capex_cr"] for r in rows),
        "cumulative_wc_increase_cr": sum(r["delta_trade_wc_cr"] + r["delta_ancillary_wc_cr"] for r in rows),
        "gross_equity_raised_cr": sum(r["gross_equity_raised_cr"] for r in rows),
        "ownership_dilution_fraction": 1 - SHARES_CR / rows[-1]["closing_shares_cr"],
        "closing_cash_cr": rows[-1]["closing_cash_cr"], "closing_bank_debt_cr": rows[-1]["closing_bank_debt_cr"],
        "closing_shares_cr": rows[-1]["closing_shares_cr"], "year_end_revenue_cr": rows[-1]["revenue_cr"],
        "rows": rows,
    }


def preference_entry_price(p, years, preference):
    """Solve entry price, including its effect on discounted financing share count.

    This is not merely PV of cash flows calculated at the current-price issue
    assumption. Lower entry prices also lower the assumed hypothetical issue price.
    """
    lo, hi = 0.1, 1000.0
    for _ in range(120):
        mid = (lo + hi) / 2
        value = horizon_result(p, years, mid)
        if npv(preference, value["cashflows_per_original_share"]) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def reverse_scalar(base, years, preference, kind):
    lo, hi = ((0.0, 0.40) if kind == "growth" else (0.08, 0.50))
    def evaluate(x):
        p = deepcopy(base)
        if kind == "growth":
            p["growth_years_2_to_5"] = p["growth_years_6_to_10"] = x
        else:
            p["ebitda_margin_y1"] = p["ebitda_margin_y5"] = p["ebitda_margin_y10"] = x
        return npv(preference, horizon_result(p, years)["cashflows_per_original_share"])
    if evaluate(lo) >= 0:
        return {"value": lo, "status": "AT_OR_BELOW_LOWER_BOUND"}
    # Financing dilution can make growth-to-return non-monotonic. Search for
    # the first crossing, rather than incorrectly assuming a higher-growth
    # endpoint proves whether a solution exists.
    points = [lo + (hi - lo) * i / 160 for i in range(161)]
    values = [evaluate(x) for x in points]
    intervals = [(points[i - 1], points[i]) for i in range(1, len(points))
                 if values[i - 1] < 0 <= values[i]]
    if not intervals:
        return {"value": None, "status": "NO_CROSSING_IN_SEARCH_RANGE",
                "search_lower_bound": lo, "search_upper_bound": hi,
                "best_grid_value": points[max(range(len(values)), key=lambda i: values[i])],
                "qualification": "Grid plus bracket check. Funded growth may dilute owners, so this is not a claim that a higher growth rate necessarily solves the return target."}
    lo, hi = intervals[0]
    for _ in range(100):
        mid = (lo + hi) / 2
        if evaluate(mid) >= 0:
            hi = mid
        else:
            lo = mid
    return {"value": (lo + hi) / 2, "status": "SOLVED"}


def required_exit_multiple(result, preference):
    n = result["holding_years"]
    pv_div = sum(r["dividend_per_share"] / (1 + preference) ** r["year"] for r in result["rows"])
    target_exit_equity = (PRICE - pv_div) * (1 + preference) ** n * result["closing_shares_cr"]
    t = result["terminal"]
    return (target_exit_equity - t["surplus_cash_cr"] + t["bank_debt_deducted_cr"]) / t["forward_fcff_cr"]


def all_results():
    scenarios = {}
    for name, p in SCENARIOS.items():
        scenarios[name] = {"assumptions": p, "horizons": {}}
        for years in (5, 10):
            result = horizon_result(p, years)
            result["entry_prices_at_return_preferences"] = {
                f"{r:.0%}": preference_entry_price(p, years, r) for r in PREFERENCES}
            scenarios[name]["horizons"][str(years)] = result
    reverse = {}
    for years in (5, 10):
        reverse[str(years)] = {
            f"{r:.0%}": {
                "constant_growth_after_year1": reverse_scalar(SCENARIOS["base"], years, r, "growth"),
                "constant_ebitda_margin": reverse_scalar(SCENARIOS["base"], years, r, "margin"),
                "required_exit_fcff_multiple": required_exit_multiple(scenarios["base"]["horizons"][str(years)], r),
            } for r in PREFERENCES}
    sensitivities = {}
    variants = {
        "trade_wc_plus_5pp": {"trade_wc_ratio": 0.50},
        "trade_wc_minus_5pp": {"trade_wc_ratio": 0.40},
        "maintenance_plus_1pp": {"maintenance_capex_ratio": 0.055},
        "maintenance_3pct": {"maintenance_capex_ratio": 0.03},
        "growth_capital_efficiency_2_5x": {"incremental_sales_per_growth_capex": 2.5},
        "growth_capital_efficiency_6x": {"incremental_sales_per_growth_capex": 6.0},
        "q2_peak_margin_sustained": {"ebitda_margin_y1": 29.7883 / 100.1459,
                                    "ebitda_margin_y5": 29.7883 / 100.1459,
                                    "ebitda_margin_y10": 29.7883 / 100.1459},
        "lease_cash_3pct": {"lease_cash_ratio": 0.03},
        "terminal_cash_recovery_50pct": {"terminal_excess_cash_recovery": 0.5},
        "annual_unfunded_dilution_1pct": {"annual_unfunded_share_dilution": 0.01},
        "dividend_payout_80pct": {"payout_ratio_of_cash_profit": 0.8},
        "terminal_multiple_12": {"terminal_fcff_multiple": 12.0},
        "terminal_multiple_20": {"terminal_fcff_multiple": 20.0},
        "extra_cash_need_10cr_year1": {"oneoff_extra_cash_cr_year1": 10.0},
        "tax_rate_30pct": {"cash_tax_rate": 0.30},
    }
    for name, changes in variants.items():
        p = dict(SCENARIOS["base"], **changes)
        sensitivities[name] = {str(n): {
            k: v for k, v in horizon_result(p, n).items()
            if k in ("irr", "gross_equity_raised_cr", "ownership_dilution_fraction")}
            for n in (5, 10)}
    return {
        "model_version": MODEL_VERSION,
        "scope": "Consolidated economics attributable to an existing ordinary shareholder",
        "units": "INR crore except per-share rupees, share counts in crore and decimal ratios",
        "market_cap_cr": PRICE * SHARES_CR, "shares_cr": SHARES_CR,
        "ttm_revenue_cr": TTM_REVENUE, "ttm_owner_pat_cr": TTM_OWNER_PAT,
        "reported_ttm_pe": PRICE * SHARES_CR / TTM_OWNER_PAT,
        "benchmark": {"five_year_quoted": CCIL_5Y_QUOTED,
                      "five_year_effective": (1 + CCIL_5Y_QUOTED / 2) ** 2 - 1,
                      "ten_year_quoted": CCIL_10Y_QUOTED,
                      "ten_year_effective": (1 + CCIL_10Y_QUOTED / 2) ** 2 - 1},
        "scenario_order": list(SCENARIOS), "scenarios": scenarios,
        "reverse_base_assumptions": reverse, "base_sensitivities": sensitivities,
    }


if __name__ == "__main__":
    print(json.dumps(all_results(), indent=2, allow_nan=False))
