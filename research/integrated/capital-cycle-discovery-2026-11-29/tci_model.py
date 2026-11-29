#!/usr/bin/env python3
"""Funded TCI shareholder scenarios. INR crore unless named otherwise.

Run: python tci_model.py
Inputs distinguish reported facts from analyst assumptions. This is research,
not an execution system. No network, dependencies, probability weights or trade.
"""

from copy import deepcopy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def irr(cashflows):
    """Unique IRR for one initial outflow followed by nonnegative receipts."""
    assert cashflows[0] < 0 and all(x >= 0 for x in cashflows[1:])
    if not any(cashflows[1:]):
        return -1.0
    lo, hi = -0.999999, 10.0
    for _ in range(180):
        mid = (lo + hi) / 2
        npv = sum(x / (1 + mid) ** t for t, x in enumerate(cashflows))
        if npv > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def tax_expense(other_ebit, ship_ebit, interest, jv_cash, p):
    # Corporate interest tax shield allocated to taxable non-shipping profit.
    # The small shipping and dividend tax reserves are scenario proxies, not
    # a reconstruction of the statutory tonnage-tax computation or section 80M.
    return (
        max(other_ebit - interest, 0) * p["corporate_tax_rate"]
        + max(ship_ebit, 0) * p["shipping_profit_tax_proxy"]
        + jv_cash * p["jv_distribution_tax_reserve"]
    )


def simulate(facts, p, horizon=10):
    """Cash conservation with capex, maturities, debt, ESOP and capital calls."""
    sh = facts["issued_shares"] / 1e7
    cash = (
        facts["cash_and_equivalents_cr"]
        + facts["current_investments_cr"] * (1 - p["opening_investment_haircut"])
        - facts["completed_post_september_buyback_cr"]
        - p["buyback_expense_allowance_cr"]
        + p.get("opening_unreported_cash_delta_cr", 0)
    )
    debt = facts["gross_bank_debt_cr"]
    other_rev = facts["ttm_other_operating_revenue_cr"]
    ship_rev = facts["ttm_shipping_net_revenue_cr"]
    jv_pat = facts["ttm_jv_profit_share_cr"]
    fleet = facts["old_fleet_dwt"]
    noncore_assets = facts["estimated_noncore_noncurrent_investments_cr"]
    rows = []
    for year in range(1, horizon + 1):
        i = year - 1
        start_cash, start_debt, start_sh = cash, debt, sh
        old_other_rev, old_ship_rev = other_rev, ship_rev
        other_rev *= 1 + p["other_revenue_growth"][i]
        volume_g = p["shipping_volume_growth"][i]
        ship_rev *= (1 + volume_g) * (1 + p["shipping_price_growth"])
        fleet *= 1 + volume_g
        total_rev = other_rev + ship_rev
        treasury_cash_income = max(start_cash - (old_other_rev + old_ship_rev) * p["minimum_cash_ratio"], 0) * p.get("excess_cash_net_yield", 0)
        other_da = other_rev * p["other_da_rate"]
        ship_da = ship_rev * p["shipping_da_rate"]
        other_ebitda = other_rev * p["other_ebitda_margin"][i]
        ship_ebitda = ship_rev * p["shipping_ebitda_margin"][i]
        other_ebit, ship_ebit = other_ebitda - other_da, ship_ebitda - ship_da
        ebitda = other_ebitda + ship_ebitda
        sbc_addback = facts["ttm_share_compensation_cr"] * total_rev / facts["ttm_operating_revenue_cr"]
        jv_pat *= 1 + p["jv_profit_growth"][i]
        jv_dividend = max(jv_pat, 0) * p["jv_payout_ratio"]
        minority_claim = facts["ttm_minority_profit_cr"] * total_rev / facts["ttm_operating_revenue_cr"]
        delta_other = other_rev - old_other_rev
        delta_ship = ship_rev - old_ship_rev
        working_capital = (
            delta_other * p["other_incremental_working_capital"]
            + delta_ship * p["shipping_incremental_working_capital"]
            + p["working_capital_catchup_cr"][i]
        )
        tax_deposit = p["additional_tax_deposits_cr"][i]
        if tax_deposit is None:
            tax_deposit = max(delta_other + delta_ship, 0) * p["terminal_tax_asset_ratio"]
        lease_cash = facts["ttm_full_lease_cash_cr"] * (
            total_rev / facts["ttm_operating_revenue_cr"]
        ) ** p["lease_growth_exponent"]
        routine_maintenance = (
            other_rev * p["other_maintenance_capex_rate"]
            + ship_rev * p["shipping_drydock_container_capex_rate"]
        ) * p.get("maintenance_multiplier", 1)
        hull_replacement = p["hull_replacement_2026_cr"][i] * (1 + p["hull_cost_inflation"]) ** year
        hull_replacement *= p.get("maintenance_multiplier", 1) * p.get("hull_schedule_cost_factor", 1)
        other_growth_capex = max(delta_other, 0) * p["other_growth_fixed_capital_per_revenue"]
        # First two years use the already-paid/CWIP new ships. Charge only the
        # specified remaining cash, not the full historical ship price again.
        ship_growth_capex = p["remaining_ship_budget_proxy_cr"] if year == 1 else 0.0
        if year >= 3:
            ship_growth_capex = max(volume_g, 0) * old_ship_rev * p["shipping_growth_fixed_capital_per_revenue"]
        catchup_capex = p["other_backlog_capex_allowance_cr"][i]
        growth_capex = other_growth_capex + ship_growth_capex + catchup_capex
        growth_capex *= p.get("growth_capex_multiplier", 1)
        capex = routine_maintenance + hull_replacement + growth_capex
        capex_floor = p.get("annual_cash_capex_floor_cr", [0] * 10)[i]
        capex_floor_topup = max(capex_floor - capex, 0)
        capex += capex_floor_topup
        venture_spend = p["venture_capital_spend_cr"] * (1 + p["hull_cost_inflation"]) ** i
        noncore_assets += venture_spend
        tax_dispute = p["tax_dispute_cash_cr"][i]
        jv_capital_call = p["jv_capital_call_cr"][i]
        minimum_cash = total_rev * p["minimum_cash_ratio"]
        esop_shares = start_sh * p["esop_annual_dilution"]
        esop_price = p["esop_exercise_price_rupees"] * (1 + p["esop_exercise_price_growth"]) ** i
        esop_proceeds = esop_shares * esop_price
        scheduled_repayment = min(start_debt, p["scheduled_bank_repayment_cr"][i])
        interest = start_debt * p["borrowing_rate"]
        # Fixed point: half-year interest on net debt movements. Dividends are
        # subordinated to operating liquidity and scheduled principal.
        for _ in range(250):
            taxes = tax_expense(other_ebit, ship_ebit, interest, jv_dividend, p)
            owner_pat = other_ebit + ship_ebit - interest - taxes + jv_pat - minority_claim + treasury_cash_income
            cash_before_finance = (
                ebitda + sbc_addback + jv_dividend - taxes - tax_deposit
                - working_capital - lease_cash - minority_claim - capex
                - venture_spend - tax_dispute - jv_capital_call
                + treasury_cash_income
            )
            operating_fcfe = cash_before_finance - interest
            liquid_after_scheduled = start_cash + operating_fcfe + esop_proceeds - scheduled_repayment
            dividend_capacity = max(liquid_after_scheduled - minimum_cash, 0)
            dividend = min(max(owner_pat, 0) * p["dividend_payout_ratio"], dividend_capacity)
            liquid_after_dividend = liquid_after_scheduled - dividend
            remaining_debt = start_debt - scheduled_repayment
            debt_ceiling = max(ebitda + sbc_addback, 0) * p["maximum_gross_debt_to_cash_ebitda"]
            new_borrowing = 0.0
            equity_net = 0.0
            extra_repayment = 0.0
            if liquid_after_dividend < minimum_cash:
                gap = minimum_cash - liquid_after_dividend
                new_borrowing = min(gap, max(debt_ceiling - remaining_debt, 0))
                equity_net = gap - new_borrowing
                end_cash = minimum_cash
            else:
                extra_repayment = min(remaining_debt, liquid_after_dividend - minimum_cash)
                end_cash = liquid_after_dividend - extra_repayment
            end_debt = remaining_debt + new_borrowing - extra_repayment
            next_interest = p["borrowing_rate"] * (start_debt + end_debt) / 2
            if abs(next_interest - interest) < 1e-10:
                break
            interest = next_interest
        else:
            raise ArithmeticError("Interest/funding fixed point did not converge")
        rescue_price = facts["price_rupees"] * p["rescue_issue_price_fraction"]
        equity_gross = equity_net / (1 - p["equity_issue_cost_rate"])
        rescue_shares = equity_gross / rescue_price
        sh = start_sh + esop_shares + rescue_shares
        cash, debt = end_cash, end_debt
        expected_cash = (
            start_cash + operating_fcfe + esop_proceeds + equity_net + new_borrowing
            - scheduled_repayment - extra_repayment - dividend
        )
        assert abs(expected_cash - cash) < 1e-7
        assert abs(start_debt + new_borrowing - scheduled_repayment - extra_repayment - debt) < 1e-7
        assert cash >= minimum_cash - 1e-7 and debt >= -1e-7
        rows.append({
            "year": year, "other_revenue_cr": other_rev, "shipping_revenue_cr": ship_rev,
            "revenue_cr": total_rev, "implied_volume_capacity_dwt": fleet,
            "ebitda_after_sbc_cr": ebitda, "da_cr": other_da + ship_da,
            "core_ebit_cr": other_ebit + ship_ebit, "sbc_cash_addback_cr": sbc_addback,
            "jv_profit_share_cr": jv_pat, "jv_dividend_cr": jv_dividend,
            "minority_economic_cash_cr": minority_claim, "cash_tax_accrual_proxy_cr": taxes,
            "additional_tax_deposits_cr": tax_deposit, "working_capital_use_cr": working_capital,
            "full_lease_cash_cr": lease_cash, "routine_maintenance_capex_cr": routine_maintenance,
            "hull_replacement_capex_cr": hull_replacement, "growth_capex_cr": growth_capex,
            "capex_floor_topup_cr": capex_floor_topup,
            "capex_cr": capex, "venture_spend_cr": venture_spend,
            "tax_dispute_payment_cr": tax_dispute, "jv_capital_call_cr": jv_capital_call,
            "interest_cr": interest, "owner_pat_proxy_cr": owner_pat,
            "treasury_cash_income_cr": treasury_cash_income,
            "cash_before_bank_finance_cr": cash_before_finance,
            "cash_after_bank_interest_cr": operating_fcfe,
            "scheduled_principal_cr": scheduled_repayment,
            "new_borrowing_cr": new_borrowing, "extra_debt_repayment_cr": extra_repayment,
            "esop_proceeds_cr": esop_proceeds, "rescue_equity_net_cr": equity_net,
            "rescue_equity_gross_cr": equity_gross, "ending_shares": sh * 1e7,
            "dividend_cr": dividend, "dividend_per_share_rupees": dividend / sh,
            "minimum_operating_cash_cr": minimum_cash, "end_cash_cr": cash,
            "end_bank_debt_cr": debt, "bank_debt_to_cash_ebitda": debt / (ebitda + sbc_addback),
            "noncore_asset_cost_cr": noncore_assets,
        })
    return rows


def terminal_value(facts, p, row):
    """Capitalize next-year funded activity, with lease cash and renewal included.

    No lease-liability subtraction: full leases are already charged through the
    explicit forecast and capitalized terminal cash. JV dividends are in cash,
    so its book value is never separately added. NCI economic cash is deducted.
    """
    g = p["terminal_nominal_growth"]
    other = row["other_revenue_cr"] * (1 + g)
    ship = row["shipping_revenue_cr"] * (1 + g)
    total = other + ship
    ebitda = other * p["terminal_other_ebitda_margin"] + ship * p["terminal_shipping_ebitda_margin"]
    other_ebit = other * (p["terminal_other_ebitda_margin"] - p["other_da_rate"])
    ship_ebit = ship * (p["terminal_shipping_ebitda_margin"] - p["shipping_da_rate"])
    jv_cash = row["jv_profit_share_cr"] * (1 + p["terminal_jv_growth"]) * p["jv_payout_ratio"]
    taxes = tax_expense(other_ebit, ship_ebit, 0, jv_cash, p)
    sbc = facts["ttm_share_compensation_cr"] * total / facts["ttm_operating_revenue_cr"]
    minority = facts["ttm_minority_profit_cr"] * total / facts["ttm_operating_revenue_cr"]
    lease_cash = facts["ttm_full_lease_cash_cr"] * (total / facts["ttm_operating_revenue_cr"]) ** p["lease_growth_exponent"]
    working_capital = row["other_revenue_cr"] * g * p["other_incremental_working_capital"]
    working_capital += row["shipping_revenue_cr"] * g * p["shipping_incremental_working_capital"]
    tax_assets = row["revenue_cr"] * g * p["terminal_tax_asset_ratio"]
    routine_maintenance = other * p["other_maintenance_capex_rate"] + ship * p["shipping_drydock_container_capex_rate"]
    volume_growth = (1 + g) / (1 + p["shipping_price_growth"]) - 1
    hull_replacement = (
        row["implied_volume_capacity_dwt"] * (1 + volume_growth)
        * facts["delivered_vessel_cost_cr"] / facts["delivered_vessel_dwt"]
        * p["terminal_hull_replacement_cost_factor"]
        * (1 + p["hull_cost_inflation"]) ** (row["year"] + 1)
        / p["terminal_hull_life_years"]
    )
    maintenance = (routine_maintenance + hull_replacement) * p.get("maintenance_multiplier", 1)
    growth_capex = row["other_revenue_cr"] * g * p["other_growth_fixed_capital_per_revenue"]
    growth_capex += max(volume_growth, 0) * row["shipping_revenue_cr"] * p["shipping_growth_fixed_capital_per_revenue"]
    growth_capex *= p.get("growth_capex_multiplier", 1)
    venture_spend = p["venture_capital_spend_cr"] * (1 + p["hull_cost_inflation"]) ** row["year"]
    # Retain a replacement-cost proxy for stock compensation beyond the modeled
    # horizon. Future ESOP dilution is not assumed to disappear at exit.
    esop_owner_cost = sbc
    funded_cash = (
        ebitda + sbc + jv_cash - taxes - working_capital - tax_assets - lease_cash
        - minority - maintenance - growth_capex - venture_spend - esop_owner_cost
    )
    enterprise_value = max(funded_cash, 0) * p["terminal_funded_cash_multiple"]
    surplus_cash = max(row["end_cash_cr"] - row["minimum_operating_cash_cr"], 0)
    noncore_recovery = row["noncore_asset_cost_cr"] * p["noncore_terminal_recovery_fraction"]
    equity = max(enterprise_value + surplus_cash + noncore_recovery - row["end_bank_debt_cr"], 0)
    return {
        "next_year_revenue_cr": total, "next_year_cash_ebitda_before_sbc_cr": ebitda + sbc,
        "next_year_jv_dividend_cr": jv_cash, "next_year_tax_cr": taxes,
        "next_year_wc_and_tax_asset_use_cr": working_capital + tax_assets,
        "next_year_lease_cash_cr": lease_cash,
        "next_year_routine_maintenance_cr": routine_maintenance * p.get("maintenance_multiplier", 1),
        "next_year_hull_replacement_cr": hull_replacement * p.get("maintenance_multiplier", 1),
        "next_year_growth_capex_cr": growth_capex,
        "next_year_owner_cash_before_bank_interest_cr": funded_cash,
        "terminal_multiple": p["terminal_funded_cash_multiple"],
        "enterprise_value_cr": enterprise_value, "excess_cash_credited_once_cr": surplus_cash,
        "noncore_assets_recovery_cr": noncore_recovery, "bank_debt_subtracted_cr": row["end_bank_debt_cr"],
        "equity_value_cr": equity, "exit_value_per_share_rupees": equity / (row["ending_shares"] / 1e7),
        "implied_whole_equity_multiple_of_final_year_owner_pat": equity / row["owner_pat_proxy_cr"] if row["owner_pat_proxy_cr"] > 0 else None,
    }


def price_case(facts, p, horizon):
    rows = simulate(facts, p, horizon)
    terminal = terminal_value(facts, p, rows[-1])
    receipts = [r["dividend_per_share_rupees"] for r in rows]
    receipts[-1] += terminal["exit_value_per_share_rupees"] * (1 - p["exit_cost_rate"])
    cashflows = [-facts["price_rupees"] * (1 + p["entry_cost_rate"])] + receipts
    entries = {
        f"{rate:.0%}": sum(v / (1 + rate) ** (i + 1) for i, v in enumerate(receipts)) / (1 + p["entry_cost_rate"])
        for rate in (0.08, 0.10, 0.12)
    }
    max_debt = max(facts["gross_bank_debt_cr"], *(r["end_bank_debt_cr"] for r in rows))
    opening_leverage = facts["gross_bank_debt_cr"] / (facts["ttm_core_ebitda_cr"] + facts["ttm_share_compensation_cr"])
    return {
        "horizon_years": horizon, "irr": irr(cashflows), "entry_values_rupees": entries,
        "per_share_cashflows_rupees": cashflows, "terminal": terminal,
        "peak_bank_debt_cr": max_debt,
        "peak_bank_leverage": max(opening_leverage, *(r["bank_debt_to_cash_ebitda"] for r in rows)),
        "peak_scope": "Opening reported stock plus modeled annual endpoints. Intra-year funding peaks are not observed or modeled.",
        "total_new_bank_borrowings_cr": sum(r["new_borrowing_cr"] for r in rows),
        "total_scheduled_principal_cr": sum(r["scheduled_principal_cr"] for r in rows),
        "rescue_equity_net_cr": sum(r["rescue_equity_net_cr"] for r in rows),
        "total_capex_cr": sum(r["capex_cr"] for r in rows),
        "total_hull_replacement_cr": sum(r["hull_replacement_capex_cr"] for r in rows),
        "total_growth_capex_cr": sum(r["growth_capex_cr"] for r in rows),
        "cumulative_dividend_per_share_rupees": sum(r["dividend_per_share_rupees"] for r in rows),
        "ending_shares": rows[-1]["ending_shares"], "years": rows,
    }


def all_results(inputs):
    facts, scenarios = inputs["facts"], inputs["scenarios"]
    answer = {
        "date": "2026-11-29", "security": "NSE:TCI / INE688A01022", "price_date": "2026-11-27",
        "model": "Funded segment cash with finite capex, replacement, debt and diluted ownership",
        "scenarios": {
            name: {str(n): price_case(facts, p, n) for n in (5, 10)}
            for name, p in scenarios.items()
        },
    }
    base = scenarios["base"]
    sensitivities = []
    variants = [
        ("Maintenance 25% lower", {"maintenance_multiplier": 0.75}),
        ("Maintenance 25% higher", {"maintenance_multiplier": 1.25}),
        ("Maintenance 50% higher", {"maintenance_multiplier": 1.50}),
        ("Growth capital 25% lower at same growth", {"growth_capex_multiplier": 0.75}),
        ("Growth capital 25% higher at same growth", {"growth_capex_multiplier": 1.25}),
        ("Cash since September 75cr worse", {"opening_unreported_cash_delta_cr": -75}),
        ("Cash since September 75cr better", {"opening_unreported_cash_delta_cr": 75}),
        ("Borrowing cost +2 percentage points", {"borrowing_rate": base["borrowing_rate"] + 0.02}),
        ("Retained excess cash earns 4% after corporate tax", {"excess_cash_net_yield": 0.04}),
        ("600cr annual cash capex floor in years 1 and 2, same growth", {"annual_cash_capex_floor_cr": [600, 600] + [0] * 8}),
        ("600cr annual cash capex floor in years 1 through 3, same growth", {"annual_cash_capex_floor_cr": [600, 600, 600] + [0] * 7}),
        ("Full 81.963cr tax dispute paid in year 2", {"tax_dispute_cash_cr": [0, 81.963] + [0] * 8}),
        ("No further new hull growth, replacement still funded", {"shipping_volume_growth": base["shipping_volume_growth"][:2] + [0] * 8}),
        ("Shipping EBIT margin 5 points lower", {
            "shipping_ebitda_margin": [x - 0.05 for x in base["shipping_ebitda_margin"]],
            "terminal_shipping_ebitda_margin": base["terminal_shipping_ebitda_margin"] - 0.05}),
        ("Shipping EBIT margin 5 points higher", {
            "shipping_ebitda_margin": [x + 0.05 for x in base["shipping_ebitda_margin"]],
            "terminal_shipping_ebitda_margin": base["terminal_shipping_ebitda_margin"] + 0.05}),
    ]
    for label, change in variants:
        p = deepcopy(base)
        p.update(change)
        vals = {str(n): price_case(facts, p, n) for n in (5, 10)}
        sensitivities.append({
            "variant": label, "change": change,
            "five_year_irr": vals["5"]["irr"], "ten_year_irr": vals["10"]["irr"],
            "ten_year_10pct_entry": vals["10"]["entry_values_rupees"]["10%"],
            "peak_bank_debt_cr": vals["10"]["peak_bank_debt_cr"],
            "rescue_equity_net_cr": vals["10"]["rescue_equity_net_cr"],
        })
    answer["sensitivities"] = sensitivities
    answer["hull_cost_life_sensitivity"] = []
    for factor in (0.4, 0.6, 0.8, 1.0):
        for life in (20, 25, 30, 35):
            p = deepcopy(base)
            p.update({"hull_schedule_cost_factor": factor,
                      "terminal_hull_replacement_cost_factor": factor,
                      "terminal_hull_life_years": life})
            vals = {str(n): price_case(facts, p, n) for n in (5, 10)}
            answer["hull_cost_life_sensitivity"].append({
                "replacement_cost_factor_of_newbuild_dwt_benchmark": factor,
                "terminal_life_years": life,
                "five_year_irr": vals["5"]["irr"], "ten_year_irr": vals["10"]["irr"],
                "ten_year_10pct_entry": vals["10"]["entry_values_rupees"]["10%"],
                "ten_year_terminal_hull_cash_cr": vals["10"]["terminal"]["next_year_hull_replacement_cr"],
                "assumption_status": "Analyst sensitivity, not a verified newbuild or secondhand fleet quotation. Explicit renewal dates stay unchanged."
            })
    answer["combined_alternatives"] = []
    cheaper_hulls = {"hull_schedule_cost_factor": 0.6,
                     "terminal_hull_replacement_cost_factor": 0.6,
                     "terminal_hull_life_years": 30}
    operating_improvement = {
        "other_ebitda_margin": [x + 0.01 for x in base["other_ebitda_margin"]],
        "terminal_other_ebitda_margin": base["terminal_other_ebitda_margin"] + 0.01,
        "shipping_ebitda_margin": [x + 0.03 for x in base["shipping_ebitda_margin"]],
        "terminal_shipping_ebitda_margin": base["terminal_shipping_ebitda_margin"] + 0.03,
    }
    combinations = [
        ("60% hull cost and 30-year life, base operating economics", cheaper_hulls),
        ("Lower hull cost/life plus other margin +1pp and shipping +3pp", {**cheaper_hulls, **operating_improvement}),
        ("Lower hull cost/life plus improved margins and 18x exit cash", {**cheaper_hulls, **operating_improvement, "terminal_funded_cash_multiple": 18}),
        ("Lower hull cost/life plus improved margins, 18x exit, 600cr first-two-year capex", {**cheaper_hulls, **operating_improvement, "terminal_funded_cash_multiple": 18, "annual_cash_capex_floor_cr": [600, 600] + [0] * 8}),
    ]
    for label, change in combinations:
        p = deepcopy(base)
        p.update(change)
        vals = {str(n): price_case(facts, p, n) for n in (5, 10)}
        answer["combined_alternatives"].append({"variant": label, "change": change,
            "five_year_irr": vals["5"]["irr"], "ten_year_irr": vals["10"]["irr"],
            "ten_year_10pct_entry": vals["10"]["entry_values_rupees"]["10%"],
            "peak_bank_debt_cr": vals["10"]["peak_bank_debt_cr"],
            "rescue_equity_net_cr": vals["10"]["rescue_equity_net_cr"]})
    answer["separate_unrestrained_renewal_stress"] = {
        "status": "Counterfactual capital-allocation stress, not the adverse scenario. No operating-asset liquidation valuation.",
        "results": {str(n): price_case(facts, inputs["separate_unrestrained_renewal_stress"], n) for n in (5, 10)}
    }
    answer["terminal_multiple_sensitivity"] = []
    for multiple in (10, 12, 14, 16, 18, 20):
        p = deepcopy(base)
        p["terminal_funded_cash_multiple"] = multiple
        results = {str(n): price_case(facts, p, n) for n in (5, 10)}
        answer["terminal_multiple_sensitivity"].append({
            "multiple": multiple, "five_year_irr": results["5"]["irr"],
            "ten_year_irr": results["10"]["irr"],
        })
    # Reverse value: terminal multiple needed if every base cash input holds.
    reverse = []
    for n in (5, 10):
        result = answer["scenarios"]["base"][str(n)]
        last = result["years"][-1]
        term = result["terminal"]
        for hurdle in (0.08, 0.10, 0.12):
            dividend_pv = sum(r["dividend_per_share_rupees"] / (1 + hurdle) ** r["year"] for r in result["years"])
            required_exit_per_share = (
                (facts["price_rupees"] * (1 + base["entry_cost_rate"]) - dividend_pv)
                * (1 + hurdle) ** n / (1 - base["exit_cost_rate"])
            )
            required_equity = required_exit_per_share * last["ending_shares"] / 1e7
            required_ev = required_equity - term["excess_cash_credited_once_cr"] - term["noncore_assets_recovery_cr"] + term["bank_debt_subtracted_cr"]
            reverse.append({"horizon_years": n, "hurdle": hurdle,
                "required_terminal_multiple": required_ev / term["next_year_owner_cash_before_bank_interest_cr"],
                "required_terminal_funded_cash_cr_at_base_multiple": required_ev / base["terminal_funded_cash_multiple"],
                "modeled_terminal_funded_cash_cr": term["next_year_owner_cash_before_bank_interest_cr"],
            })
    answer["reverse_valuation"] = reverse
    # Market-pricing diagnostics do not replace the funded cash valuation.
    # Whole-equity P/E has no additional cash/noncore/debt adjustment.
    # The cash-added version capitalizes core owner earnings then separately
    # credits cash/assets that earn zero in the base case. Interest is already
    # in owner PAT, so neither version subtracts bank debt a second time.
    current_pe = facts["price_rupees"] * facts["issued_shares"] / 1e7 / facts["ttm_owner_pat_cr"]
    answer["current_reported_ttm_owner_pe"] = current_pe
    answer["pe_market_pricing_diagnostic"] = []
    for name, p in scenarios.items():
        for n in (5, 10):
            result = answer["scenarios"][name][str(n)]
            row, term = result["years"][-1], result["terminal"]
            for pe in (10.0, current_pe, 15.0):
                for convention in ("whole_equity_pe_no_asset_adjustments", "core_owner_pe_plus_excess_cash_and_noncore"):
                    equity = max(row["owner_pat_proxy_cr"], 0) * pe
                    asset_credit = 0.0
                    if convention == "core_owner_pe_plus_excess_cash_and_noncore":
                        asset_credit = term["excess_cash_credited_once_cr"] + term["noncore_assets_recovery_cr"]
                        equity += asset_credit
                    receipts = [r["dividend_per_share_rupees"] for r in result["years"]]
                    receipts[-1] += equity / (row["ending_shares"] / 1e7) * (1 - p["exit_cost_rate"])
                    cashflows = [-facts["price_rupees"] * (1 + p["entry_cost_rate"])] + receipts
                    answer["pe_market_pricing_diagnostic"].append({
                        "scenario": name, "horizon_years": n, "pe": pe,
                        "convention": convention, "final_year_owner_pat_cr": row["owner_pat_proxy_cr"],
                        "exit_equity_cr": equity, "additional_asset_credit_cr": asset_credit,
                        "additional_debt_deduction_cr": 0,
                        "irr": irr(cashflows),
                        "ten_percent_entry_value": sum(v / 1.1 ** (i + 1) for i, v in enumerate(receipts)) / (1 + p["entry_cost_rate"]),
                        "limitation": "Market exit assumption. Does not establish that owner PAT equals distributable cash, nor prove a sustainable P/E for the future asset and tax mix."
                    })
    return answer


if __name__ == "__main__":
    inputs = json.loads((HERE / "tci_inputs.json").read_text())
    output = all_results(inputs)
    (HERE / "tci_results.json").write_text(json.dumps(output, indent=2) + "\n")
    for name, cases in output["scenarios"].items():
        for n, result in cases.items():
            print(name, n, f'IRR {result["irr"]:.4%}', result["entry_values_rupees"],
                  f'peak debt {result["peak_bank_debt_cr"]:.2f}',
                  f'equity call {result["rescue_equity_net_cr"]:.2f}')
