#!/usr/bin/env python3
"""Mayur Uniquoters funded owner-cash scenarios, 29 November 2026.

INR crore, shares in crore, per-share values in INR. Forward years are twelve
months after valuation. No probabilities. Standard library only.
"""
import argparse
from copy import deepcopy
import json

PRICE = 647.40
SHARES_CR = 4.34526
PREFERENCES = (0.08, 0.10, 0.12)
BENCHMARK = 0.07413014200624968
START_REVENUE = 967.0180 + 552.1812 - 456.1865
OPENING = {"cash_cr": 89.9707, "current_investments_cr": 157.9025,
           "noncurrent_investments_cr": 182.8769, "bank_borrowing_cr": 0.9837,
           "solar_investment_commitment_cr": 1.9140}

SCENARIOS = {
    "adverse": {
        "growth": [-0.15, 0.02, 0.02], "ebitda_margin": [0.20, 0.19],
        "tax_rate": 0.29, "maintenance_capex_ratio": 0.03,
        "ordinary_tax_depreciation_ratio": 0.027,
        "incremental_working_capital_ratio": 0.45,
        "incremental_revenue_per_growth_capital": 2.0,
        "planned_growth_capex_cr": [50, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "pu_reconfiguration_capex_cr": [15, 15, 0, 0, 0, 0, 0, 0, 0, 0],
        "fire_repair_and_inventory_cash_cr": 75,
        "additional_collection_cash_loss_cr": 25,
        "current_portfolio_haircut": 0.15, "noncurrent_portfolio_haircut": 0.30,
        "operating_cash_reserve_cr": 100, "legacy_claim_reserve_cr": 25,
        "net_treasury_return": 0.0, "payout_ratio": 0.20,
        "terminal_owner_cash_multiple": 10, "annual_dilution": 0.0,
    },
    "base": {
        "growth": [0.0, 0.08, 0.05], "ebitda_margin": [0.25, 0.24],
        "tax_rate": 0.27, "maintenance_capex_ratio": 0.025,
        "ordinary_tax_depreciation_ratio": 0.027,
        "incremental_working_capital_ratio": 0.40,
        "incremental_revenue_per_growth_capital": 2.5,
        "planned_growth_capex_cr": [50, 0, 125, 125, 0, 0, 0, 0, 0, 0],
        "pu_reconfiguration_capex_cr": [10, 10, 0, 0, 0, 0, 0, 0, 0, 0],
        "fire_repair_and_inventory_cash_cr": 25,
        "additional_collection_cash_loss_cr": 0,
        "current_portfolio_haircut": 0.05, "noncurrent_portfolio_haircut": 0.20,
        "operating_cash_reserve_cr": 100, "legacy_claim_reserve_cr": 25,
        "net_treasury_return": 0.04, "payout_ratio": 0.30,
        "terminal_owner_cash_multiple": 14, "annual_dilution": 0.0,
    },
    "favorable": {
        "growth": [0.08, 0.12, 0.07], "ebitda_margin": [0.28, 0.28],
        "tax_rate": 0.26, "maintenance_capex_ratio": 0.025,
        "ordinary_tax_depreciation_ratio": 0.027,
        "incremental_working_capital_ratio": 0.32,
        "incremental_revenue_per_growth_capital": 3.0,
        "planned_growth_capex_cr": [50, 125, 125, 0, 0, 75, 75, 0, 0, 0],
        "pu_reconfiguration_capex_cr": [10, 10, 0, 0, 0, 0, 0, 0, 0, 0],
        "fire_repair_and_inventory_cash_cr": 10,
        "additional_collection_cash_loss_cr": 0,
        "current_portfolio_haircut": 0.03, "noncurrent_portfolio_haircut": 0.10,
        "operating_cash_reserve_cr": 100, "legacy_claim_reserve_cr": 25,
        "net_treasury_return": 0.05, "payout_ratio": 0.40,
        "terminal_owner_cash_multiple": 17, "annual_dilution": 0.0,
    },
}


def historical():
    d = {
        "fy25": {"revenue": 880.1375, "pat": 149.2894, "pbt": 201.2836,
                 "other_income": 40.7250, "finance_cost": 1.8182,
                 "depreciation": 28.7033, "cfo": 156.9381,
                 "cash_capex": 19.4019, "cash_interest": 1.1868},
        "fy26": {"revenue": 967.0180, "pat": 191.7400, "pbt": 258.9823,
                 "other_income": 55.0582, "finance_cost": 1.3943,
                 "depreciation": 29.3588, "cfo": 133.1527,
                 "cash_capex": 24.2071, "cash_interest": 0.8129},
        "h1fy26": {"revenue": 456.1865, "pat": 81.5729, "pbt": 110.5849,
                   "other_income": 32.4018, "finance_cost": 0.6599,
                   "depreciation": 14.6260, "cfo": 83.4973,
                   "cash_capex": 15.5337, "cash_interest": 0.3949},
        "h1fy27": {"revenue": 552.1812, "pat": 114.1117, "pbt": 153.4322,
                   "other_income": 32.0710, "finance_cost": 0.4973,
                   "depreciation": 15.0591, "cfo": 98.0071,
                   "cash_capex": 9.8976, "cash_interest": 0.1616},
    }
    d["ttm"] = {k: d["fy26"][k] + d["h1fy27"][k] - d["h1fy26"][k] for k in d["fy26"]}
    for v in d.values():
        v["core_ebit_proxy"] = v["pbt"] - v["other_income"] + v["finance_cost"]
        v["core_ebitda_proxy"] = v["core_ebit_proxy"] + v["depreciation"]
        v["core_ebitda_margin"] = v["core_ebitda_proxy"] / v["revenue"]
        v["selected_cash"] = v["cfo"] - v["cash_capex"] - v["cash_interest"]
    return d


def pv(flows, rate):
    return sum(c / (1 + rate) ** (i + 1) for i, c in enumerate(flows))


def irr(flows, price=PRICE):
    lo, hi = -0.95, 2.0
    for _ in range(180):
        mid = (lo + hi) / 2
        if pv(flows, mid) > price:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def run_model(p, horizon=10, price=PRICE, starting_revenue=START_REVENUE,
              extra_opening_deposits_cr=0.0, extra_opening_claim_cr=0.0,
              retained_cash_recovery=1.0, terminal_multiple=None):
    """Fund capex and cash distributions, retain cash once.

    Planned growth projects pre-fund later incremental revenue. Extra growth
    capex is charged only when required cumulative capital exceeds amounts
    already funded plus the current project payment. This avoids double
    charging both a project and a revenue/capital ratio for the same growth.
    Terminal cash is normalized after steady incremental growth capital even
    if explicit-period projects leave spare capacity. It excludes treasury
    yield, while remaining financial assets are added to equity exactly once.
    """
    opening_pool = (OPENING["cash_cr"] + OPENING["current_investments_cr"] * (1 - p["current_portfolio_haircut"])
                    + OPENING["noncurrent_investments_cr"] * (1 - p["noncurrent_portfolio_haircut"]))
    retained = (opening_pool + extra_opening_deposits_cr - p["operating_cash_reserve_cr"]
                - p["legacy_claim_reserve_cr"] - OPENING["bank_borrowing_cr"]
                - OPENING["solar_investment_commitment_cr"] - extra_opening_claim_cr)
    opening_excess = retained
    reserve = p["operating_cash_reserve_cr"]
    revenue = starting_revenue
    funded_growth = 0.0
    shares = SHARES_CR
    min_cash = retained
    rows, receipts = [], []
    for year in range(1, horizon + 2):
        prior_revenue = revenue
        growth = p["growth"][0 if year == 1 else 1 if year <= 5 else 2]
        revenue *= 1 + growth
        a, b = p["ebitda_margin"]
        margin = a + (b - a) * min(year - 1, 9) / 9
        ebitda = revenue * margin
        # Short-term leases are already in operating expense and EBITDA.
        # Only long-land-lease cash is additional. Debt is repaid at entry.
        long_lease_cash = 0.1583
        tax_depreciation = revenue * p["ordinary_tax_depreciation_ratio"]
        tax = max(0, ebitda - tax_depreciation - long_lease_cash) * p["tax_rate"]
        maintenance = revenue * p["maintenance_capex_ratio"]
        wc = max(0, revenue - prior_revenue) * p["incremental_working_capital_ratio"]
        new_reserve = max(reserve, p["operating_cash_reserve_cr"] * revenue / starting_revenue)
        reserve_addition = new_reserve - reserve
        pre_growth_cash = ebitda - tax - maintenance - long_lease_cash - wc - reserve_addition
        if year == horizon + 1:
            normalized_growth_capex = max(0, revenue - prior_revenue) / p["incremental_revenue_per_growth_capital"]
            terminal_cash = pre_growth_cash - normalized_growth_capex
            terminal_row = {"revenue_cr": revenue, "operating_ebitda_cr": ebitda,
                            "tax_cr": tax, "maintenance_capex_cr": maintenance,
                            "incremental_working_capital_cr": wc,
                            "operating_cash_reserve_addition_cr": reserve_addition,
                            "normalized_growth_capex_cr": normalized_growth_capex,
                            "long_lease_cash_cr": long_lease_cash,
                            "business_owner_cash_cr": terminal_cash}
            break
        planned = p["planned_growth_capex_cr"][year - 1]
        required_growth = max(0, revenue - starting_revenue) / p["incremental_revenue_per_growth_capital"]
        extra_growth = max(0, required_growth - funded_growth - planned)
        total_growth_capex = planned + extra_growth
        funded_growth += total_growth_capex
        pu = p["pu_reconfiguration_capex_cr"][year - 1]
        fire = p["fire_repair_and_inventory_cash_cr"] if year == 1 else 0
        loss = p["additional_collection_cash_loss_cr"] if year == 1 else 0
        owner_cash = pre_growth_cash - total_growth_capex - pu - fire - loss
        # Net after corporate taxes, fees and costs. No repeated portfolio gain.
        treasury = max(0, retained) * p["net_treasury_return"]
        distributable = owner_cash + treasury
        dividend = max(0, distributable) * p["payout_ratio"]
        start_retained = retained
        retained += distributable - dividend
        shares *= 1 + p["annual_dilution"]
        min_cash = min(min_cash, retained)
        rows.append({"year": year, "revenue_cr": revenue, "ebitda_margin": margin,
                     "operating_ebitda_cr": ebitda, "cash_tax_cr": tax,
                     "tax_depreciation_cr": tax_depreciation,
                     "maintenance_capex_cr": maintenance, "long_lease_cash_cr": long_lease_cash,
                     "incremental_working_capital_cr": wc,
                     "operating_cash_reserve_addition_cr": reserve_addition,
                     "operating_cash_reserve_cr": new_reserve,
                     "business_cash_before_growth_capex_cr": pre_growth_cash,
                     "planned_growth_capex_cr": planned, "extra_growth_capex_cr": extra_growth,
                     "cumulative_funded_growth_capital_cr": funded_growth,
                     "pu_reconfiguration_capex_cr": pu, "fire_cash_cr": fire,
                     "collection_loss_cash_cr": loss, "business_owner_cash_cr": owner_cash,
                     "opening_retained_cash_cr": start_retained,
                     "net_treasury_cash_return_cr": treasury, "dividend_cr": dividend,
                     "retained_excess_cash_cr": retained, "shares_cr": shares,
                     "dividend_per_share": dividend / shares})
        receipts.append(dividend / shares)
        reserve = new_reserve
    multiple = p["terminal_owner_cash_multiple"] if terminal_multiple is None else terminal_multiple
    business_value = terminal_cash * multiple
    terminal_equity = business_value + retained * retained_cash_recovery
    exit_per_share = terminal_equity / shares
    receipts[-1] += exit_per_share
    values = {f"{r:.0%}": pv(receipts, r) for r in PREFERENCES}
    return {"horizon_years": horizon, "entry_price": price, "rows": rows,
            "opening_haircut_financial_pool_cr": opening_pool,
            "opening_excess_cash_cr": opening_excess,
            "terminal_cash_components": terminal_row,
            "terminal_next_year_owner_cash_cr": terminal_cash,
            "terminal_owner_cash_multiple": multiple,
            "terminal_business_value_cr": business_value,
            "terminal_retained_cash_cr": retained,
            "retained_cash_recovery": retained_cash_recovery,
            "terminal_equity_value_cr": terminal_equity,
            "terminal_shares_cr": shares, "exit_value_per_share": exit_per_share,
            "cash_receipts_per_share": receipts, "modeled_irr": irr(receipts, price),
            "values_per_share": values, "minimum_retained_excess_cash_cr": min_cash,
            "funded_without_external_borrowing": min_cash >= -1e-8,
            "cumulative_growth_capex_cr": funded_growth,
            "terminal_share_of_pv_at_10pct": exit_per_share / 1.1 ** horizon / values["10%"]}


def output():
    results = {name: {str(h): run_model(p, h) for h in (5, 10)} for name, p in SCENARIOS.items()}
    b = SCENARIOS["base"]
    stress = {}
    for label, changes in {
        "zero_net_treasury_return": {"net_treasury_return": 0},
        "maintenance_capex_3_5pct": {"maintenance_capex_ratio": 0.035},
        "fire_cost_75cr_no_insurance": {"fire_repair_and_inventory_cash_cr": 75},
        "ebitda_margin_two_points_lower": {"ebitda_margin": [0.23, 0.22]},
        "annual_dilution_half_percent": {"annual_dilution": 0.005},
        "no_dividends_before_exit": {"payout_ratio": 0.0},
        "full_cash_payout_after_funded_capex": {"payout_ratio": 1.0},
    }.items():
        p = deepcopy(b)
        p.update(changes)
        stress[label] = {str(h): run_model(p, h) for h in (5, 10)}
    for label, kw in {
        "credit_100cr_additional_deposits_if_verified": {"extra_opening_deposits_cr": 100},
        "additional_claim_25cr": {"extra_opening_claim_cr": 25},
        "half_retained_cash_recovered": {"retained_cash_recovery": 0.5},
        "exit_10x_owner_cash": {"terminal_multiple": 10},
        "exit_18x_owner_cash": {"terminal_multiple": 18},
        "start_h1_annualized": {"starting_revenue": 552.1812 * 2},
        "start_fy26_only": {"starting_revenue": 967.0180},
    }.items():
        stress[label] = {str(h): run_model(b, h, **kw) for h in (5, 10)}
    p = deepcopy(b)
    p["planned_growth_capex_cr"] = [50] + [0] * 9
    p["growth"] = [0.0, 0.04, 0.03]
    stress["defer_250cr_project_and_reduce_growth"] = {str(h): run_model(p, h) for h in (5, 10)}
    reverse = {}
    for h in (5, 10):
        zero = run_model(b, h, terminal_multiple=0)
        reverse[str(h)] = {}
        for r in PREFERENCES:
            needed = (PRICE - pv(zero["cash_receipts_per_share"], r)) * (1 + r) ** h
            required_multiple = needed * zero["terminal_shares_cr"] / zero["terminal_next_year_owner_cash_cr"]
            lo, hi = -0.10, 0.15
            for _ in range(120):
                mid = (lo + hi) / 2
                p = deepcopy(b)
                p["ebitda_margin"] = [x + mid for x in b["ebitda_margin"]]
                if run_model(p, h)["values_per_share"][f"{r:.0%}"] < PRICE:
                    lo = mid
                else:
                    hi = mid
            reverse[str(h)][f"{r:.0%}"] = {
                "required_exit_cash_multiple_with_base_operations": required_multiple,
                "required_margin_shift_pp_with_14x_exit": (lo + hi) / 2 * 100}
    hist = historical()
    assert abs(hist["h1fy27"]["selected_cash"] - 87.9479) < 1e-8
    assert abs(hist["ttm"]["selected_cash"] - 128.5119) < 1e-8
    for scenarios in results.values():
        for r in scenarios.values():
            assert r["funded_without_external_borrowing"]
            assert abs(pv(r["cash_receipts_per_share"], r["modeled_irr"]) - PRICE) < 1e-7
            for row in r["rows"]:
                assert abs(row["retained_excess_cash_cr"] - (row["opening_retained_cash_cr"]
                    + row["business_owner_cash_cr"] + row["net_treasury_cash_return_cr"] - row["dividend_cr"])) < 1e-7
    return {"version": "1.0", "as_of": "2026-11-29", "price_date": "2026-11-27",
            "symbol": "MAYURUNIQ", "price": PRICE, "shares_cr": SHARES_CR,
            "scenario_order": ["adverse", "base", "favorable"], "probabilities": None,
            "starting_ttm_revenue_cr": START_REVENUE, "historical_cash_bridge": hist,
            "opening_assets": OPENING, "assumptions": SCENARIOS, "results": results,
            "sensitivities": stress, "reverse_valuation": reverse,
            "benchmark_annual_effective": BENCHMARK,
            "base_ten_year_arithmetic_gap_to_sovereign_pp": (results["base"]["10"]["modeled_irr"] - BENCHMARK) * 100,
            "benchmark_note": "Scenario IRR is not expected return. Government YTM comparison is pre-investor-tax and uncalibrated for risk."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output")
    args = parser.parse_args()
    data = json.dumps(output(), indent=2) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(data)
    else:
        print(data)
