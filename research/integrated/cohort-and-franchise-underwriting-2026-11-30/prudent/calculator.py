#!/usr/bin/env python3
"""Prudent research calculator. Python3.12.14, standard library, deterministic.

Run: python calculator.py
Reads assumptions.json beside this file. Writes results.json and CSV files.
No network, trade, personal tax, probability or portfolio-policy functionality.
"""
import copy
import csv
import hashlib
import json
import math
import platform
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def interpolate(start, y5, y10, year):
    return start + (y5 - start) * year / 5 if year <= 5 else y5 + (y10 - y5) * (year - 5) / 5


def present_value(dividends, terminal, rate):
    n = len(dividends)
    return sum(d / (1 + rate) ** (t + 1) for t, d in enumerate(dividends)) + terminal / (1 + rate) ** n


def irr(price, dividends, terminal):
    lo, hi = -0.95, 5.0
    if present_value(dividends, terminal, lo) < price:
        return None
    if present_value(dividends, terminal, hi) > price:
        raise ValueError("Owner IRR exceeds the upper search bracket")
    for _ in range(180):
        mid = (lo + hi) / 2
        if present_value(dividends, terminal, mid) > price:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def anchors(b):
    revenue = sum(b[k] for k in ["h1_annualized_mf_revenue_cr", "h1_annualized_insurance_revenue_cr", "h1_annualized_other_fee_revenue_cr", "h1_annualized_broking_operating_income_cr"])
    commission = b["h1_annualized_group_commission_expense_cr"]
    cash_ebit = revenue - commission - b["h1_annualized_cash_opex_including_full_lease_cr"] - b["annual_future_cash_incentive_budget_cr"]
    owner_earnings = (cash_ebit - b["maintenance_capex_fraction_revenue"] * revenue) * (1 - b["tax_rate"])
    unmatched = max(0, b["march_client_and_exchange_payables_cr"] - b["excluded_other_bank_balances_cr"])
    opening_cash = b["opening_cash_cr"] + b["known_october_esop_cash_receipt_cr"] + b["opening_investments_cr"] * (1 - b["investment_haircut"]) - unmatched - b["cash_reserved_for_contingencies_cr"] - b["deferred_tax_reserve_cr"] - b["current_tax_reserve_cr"] - b["existing_capital_commitment_reserve_cr"]
    surplus = opening_cash - b["opening_operating_cash_reserve_cr"]
    market_cap = b["issued_shares"] * b["price_inr"] / 1e7
    return {
        "annualized_revenue_cr": revenue,
        "annualized_commission_cr": commission,
        "equivalent_payout_ratio": commission / b["h1_annualized_mf_revenue_cr"],
        "opening_cash_operating_profit_cr": cash_ebit,
        "opening_cash_owner_earnings_cr": owner_earnings,
        "unmatched_client_reserve_cr": unmatched,
        "eligible_opening_cash_cr": opening_cash,
        "eligible_opening_surplus_cash_cr": surplus,
        "market_cap_cr": market_cap,
        "starting_operating_multiple": (market_cap - surplus) / owner_earnings,
        "ltm_owner_pat_cr": 222.0525 + 146.4532 - 105.3154,
        "reported_ltm_pe": market_cap / (222.0525 + 146.4532 - 105.3154),
        "maximum_known_future_option_shares": sum(t["count"] for t in b["option_tranches"]),
        "maximum_known_fully_diluted_shares": b["issued_shares"] + sum(t["count"] for t in b["option_tranches"]),
        "maximum_known_exercise_proceeds_cr": sum(t["count"] * t["strike_inr"] / 1e7 for t in b["option_tranches"]),
        "h1_cfo_after_capex_full_lease_cr": 127.4799 - 7.2557 - 5.1877 - 1.5963,
    }


def simulate(b, s, a):
    cash, shares = a["eligible_opening_cash_cr"], b["issued_shares"]
    aum = b["opening_mf_aum_cr"]
    old_advisers = float(b["opening_advisers"])
    cohorts = []
    nwc = b["opening_model_operating_nwc_cr"]
    restricted = b["excluded_other_bank_balances_cr"]
    opex = b["h1_annualized_cash_opex_including_full_lease_cr"]
    options = copy.deepcopy(b["option_tranches"])
    for option in options:
        option["done"] = False
    rows = []
    for year in range(1, 11):
        beginning_cash, beginning_shares, beginning_aum = cash, shares, aum
        old_start = old_advisers
        old_advisers *= 1 - s["adviser_attrition"]
        units = (old_start + old_advisers) / 2
        for cohort in cohorts:
            start = cohort["count"]
            cohort["count"] *= 1 - s["adviser_attrition"]
            age = year - cohort["joined_year"]
            weight = b["new_cohort_productivity_weights"][min(age, 4)]
            units += (start + cohort["count"]) / 2 * weight
        new_advisers = s["new_advisers_year1"] * (1 + s["new_adviser_growth"]) ** (year - 1)
        cohorts.append({"count": new_advisers, "joined_year": year})
        units += new_advisers * b["new_cohort_productivity_weights"][0]
        advisers = old_advisers + sum(c["count"] for c in cohorts)
        flow = b["annual_organic_net_flow_proxy_cr"] * units / b["opening_advisers"] * (1 + s["net_flow_productivity_growth"]) ** year * s["flow_shock_factors"][year - 1]
        incremental_leak = beginning_aum * s["incremental_book_leak"]
        netflow = flow - incremental_leak
        market_return = s["market_returns"][year - 1]
        market_move = beginning_aum * market_return + netflow * market_return / 2
        aum = beginning_aum + netflow + market_move
        average_aum = (beginning_aum + aum) / 2
        gross_yield = interpolate(b["gross_mf_yield_bps"], s["yield_bps_y5"], s["yield_bps_y10"], year)
        payout = interpolate(a["equivalent_payout_ratio"], s["equivalent_payout_y5"], s["equivalent_payout_y10"], year)
        mf_revenue = average_aum * gross_yield / 10000
        insurance_revenue = b["h1_annualized_insurance_revenue_cr"] * (1 + s["insurance_revenue_growth"]) ** year
        other_revenue = b["h1_annualized_other_fee_revenue_cr"] * (1 + s["other_fee_growth"]) ** year
        broking_revenue = b["h1_annualized_broking_operating_income_cr"] * (1 + s["broking_growth"]) ** year
        revenue = mf_revenue + insurance_revenue + other_revenue + broking_revenue
        commissions = mf_revenue * payout
        opex *= 1 + (s["cash_opex_growth_first5"] if year <= 5 else s["cash_opex_growth_next5"])
        future_cash_incentives = b["annual_future_cash_incentive_budget_cr"] * (1 + s["cash_opex_growth_first5"]) ** year
        insurance_loss = 0.12 * a["opening_cash_operating_profit_cr"] * s["insurance_profit_loss_fraction"] * insurance_revenue / b["h1_annualized_insurance_revenue_cr"]
        cash_ebit = revenue - commissions - opex - future_cash_incentives - insurance_loss
        maintenance = revenue * b["maintenance_capex_fraction_revenue"]
        growth_capex = revenue * b["growth_capex_fraction_revenue"]
        taxable = max(0, cash_ebit - maintenance)
        cash_tax = taxable * b["tax_rate"]
        owner_earnings = cash_ebit - maintenance - cash_tax
        new_nwc = max(b["opening_model_operating_nwc_cr"], revenue / a["annualized_revenue_cr"] * b["opening_model_operating_nwc_cr"])
        delta_nwc = new_nwc - nwc
        nwc = new_nwc
        new_restricted = max(b["excluded_other_bank_balances_cr"], b["excluded_other_bank_balances_cr"] * broking_revenue / b["h1_annualized_broking_operating_income_cr"])
        delta_restricted = new_restricted - restricted
        restricted = new_restricted
        prutech_ringfence = b["new_prutech_capital_ringfence_cr"] if year == 1 else 0
        acquisition_payment = b["indus_cash_earnout_cr"] if year == b["indus_payment_generic_year"] else 0
        reserve = b["opening_operating_cash_reserve_cr"] * opex / b["h1_annualized_cash_opex_including_full_lease_cr"]
        treasury_income = max(0, beginning_cash - reserve) * b["treasury_after_tax_return"]
        free_cash = owner_earnings - growth_capex - delta_nwc - delta_restricted - prutech_ringfence - acquisition_payment
        cash_before_options = beginning_cash + free_cash + treasury_income
        # Exercise test uses an explicit valuation proxy, not a forecast market quote.
        exercise_multiple = interpolate(a["starting_operating_multiple"], s["exit_multiple_y5"], s["exit_multiple_y10"], year)
        exercise_price_proxy = (max(0, owner_earnings) * exercise_multiple + max(0, cash_before_options - reserve)) * 1e7 / shares
        option_shares, option_proceeds = 0, 0.0
        for option in options:
            if not option["done"] and option["vest_year"] <= year <= option["expiry_year"] and exercise_price_proxy > option["strike_inr"]:
                option_shares += option["count"]
                option_proceeds += option["count"] * option["strike_inr"] / 1e7
                option["done"] = True
            elif year > option["expiry_year"]:
                option["done"] = True
        shares += option_shares
        cash_before_dividends = cash_before_options + option_proceeds
        dividend_fraction = b["dividend_fraction_first5"] if year <= 5 else b["dividend_fraction_next5"]
        dividends = min(max(0, owner_earnings * dividend_fraction), max(0, cash_before_dividends - reserve))
        cash = cash_before_dividends - dividends
        row = {
            "year": year, "advisers": advisers, "new_advisers": new_advisers, "productive_adviser_units": units,
            "opening_aum_cr": beginning_aum, "organic_flow_before_extra_leak_cr": flow,
            "incremental_book_leak_cr": incremental_leak, "net_external_flows_cr": netflow,
            "market_movement_cr": market_move, "closing_aum_cr": aum, "average_aum_cr": average_aum,
            "mf_yield_bps": gross_yield, "equivalent_payout_ratio": payout,
            "mf_revenue_cr": mf_revenue, "insurance_revenue_cr": insurance_revenue,
            "other_fee_revenue_cr": other_revenue, "broking_operating_revenue_cr": broking_revenue,
            "total_revenue_cr": revenue, "commission_expense_cr": commissions,
            "cash_opex_including_lease_cr": opex, "future_cash_incentives_cr": future_cash_incentives,
            "insurance_profit_loss_cr": insurance_loss, "cash_operating_profit_cr": cash_ebit,
            "maintenance_capex_cr": maintenance, "taxable_income_proxy_cr": taxable, "cash_tax_cr": cash_tax,
            "cash_owner_earnings_cr": owner_earnings, "growth_capex_cr": growth_capex,
            "operating_nwc_cr": nwc, "incremental_nwc_cr": delta_nwc,
            "excluded_restricted_bank_cr": restricted, "incremental_restricted_bank_cr": delta_restricted,
            "prutech_ringfence_cr": prutech_ringfence, "indus_payment_cr": acquisition_payment,
            "free_cash_after_all_investment_cr": free_cash, "opening_eligible_cash_cr": beginning_cash,
            "treasury_after_tax_income_cr": treasury_income, "option_new_shares": option_shares,
            "option_proceeds_cr": option_proceeds, "beginning_shares": beginning_shares, "ending_shares": shares,
            "exercise_value_proxy_inr": exercise_price_proxy, "dividends_cr": dividends,
            "dividend_per_share_inr": dividends * 1e7 / shares,
            "closing_eligible_cash_cr": cash, "operating_cash_reserve_cr": reserve,
            "terminal_surplus_cash_cr": max(0, cash - reserve), "ordinary_debt_cr": 0.0, "nci_cr": 0.0,
            "cash_identity_residual_cr": cash - (beginning_cash + free_cash + treasury_income + option_proceeds - dividends),
            "aum_identity_residual_cr": aum - (beginning_aum + netflow + market_move),
            "funding_sufficient": cash >= reserve,
        }
        assert abs(row["cash_identity_residual_cr"]) < 1e-9
        assert abs(row["aum_identity_residual_cr"]) < 1e-8
        assert row["ending_shares"] == row["beginning_shares"] + option_shares
        assert row["ending_shares"] <= a["maximum_known_fully_diluted_shares"]
        assert row["funding_sufficient"], "No free financing permitted"
        rows.append(row)
    return rows


def value_at(b, rows, horizon, multiple):
    r = rows[horizon - 1]
    terminal_operating = max(0, r["cash_owner_earnings_cr"]) * multiple
    terminal_equity = terminal_operating + r["terminal_surplus_cash_cr"]
    terminal_per_share = terminal_equity * 1e7 / r["ending_shares"]
    divs = [x["dividend_per_share_inr"] for x in rows[:horizon]]
    total = terminal_per_share + sum(divs)
    return {
        "horizon_years": horizon, "exit_multiple": multiple,
        "terminal_cash_owner_earnings_cr": r["cash_owner_earnings_cr"],
        "terminal_aum_cr": r["closing_aum_cr"], "terminal_shares": r["ending_shares"],
        "terminal_operating_value_cr": terminal_operating,
        "terminal_owner_surplus_cash_cr": r["terminal_surplus_cash_cr"],
        "terminal_equity_value_cr": terminal_equity,
        "terminal_share_value_inr": terminal_per_share, "dividends_per_share_inr": sum(divs),
        "total_undiscounted_value_per_share_inr": total,
        "owner_irr": irr(b["price_inr"], divs, terminal_per_share),
        "wealth_cagr_dividends_held_without_interest": (total / b["price_inr"]) ** (1 / horizon) - 1,
        "entry_prices_by_illustrative_return": {str(rate): present_value(divs, terminal_per_share, rate) for rate in [0.08, 0.10, 0.12, 0.15]},
    }


def main():
    raw = (ROOT / "assumptions.json").read_bytes()
    data = json.loads(raw)
    b = data["base"]
    a = anchors(b)
    assert math.isclose(a["annualized_revenue_cr"], 2 * 736.3606, abs_tol=1e-9)
    assert a["maximum_known_fully_diluted_shares"] == 41666695
    assert math.isclose(a["h1_cfo_after_capex_full_lease_cr"], 113.4402, abs_tol=1e-9)
    assert math.isclose(a["ltm_owner_pat_cr"], 263.1903, abs_tol=1e-9)
    all_rows, summaries, sensitivities = [], [], []
    scenario_rows = {}
    for name, scenario in data["scenarios"].items():
        rows = simulate(b, scenario, a)
        scenario_rows[name] = rows
        all_rows.extend({"scenario": name, **row} for row in rows)
        for horizon in [5, 10]:
            summaries.append({"scenario": name, **value_at(b, rows, horizon, scenario[f"exit_multiple_y{horizon}"])})
            for multiple in [20, 25, 30, 35, 40, 45, a["starting_operating_multiple"]]:
                v = value_at(b, rows, horizon, multiple)
                sensitivities.append({"scenario": name, "horizon_years": horizon, "exit_multiple": multiple, "constant_starting_multiple": multiple == a["starting_operating_multiple"], "owner_irr": v["owner_irr"], "terminal_share_value_inr": v["terminal_share_value_inr"]})
    reverse = []
    for horizon in [5, 10]:
        for target in [0.08, 0.10, 0.12, 0.15]:
            def trial(productivity):
                s = copy.deepcopy(data["scenarios"]["working"])
                s["net_flow_productivity_growth"] = productivity
                rows = simulate(b, s, a)
                return value_at(b, rows, horizon, s[f"exit_multiple_y{horizon}"])["owner_irr"]
            lo, hi = -0.50, 0.30
            lower_irr, upper_irr = trial(lo), trial(hi)
            if lower_irr <= target <= upper_irr:
                for _ in range(80):
                    mid = (lo + hi) / 2
                    if trial(mid) < target:
                        lo = mid
                    else:
                        hi = mid
                required = (lo + hi) / 2
                achieved = trial(required)
                assert abs(achieved - target) < 1e-9
            else:
                required = None
                achieved = None
            reverse.append({"horizon_years": horizon, "target_illustrative_owner_irr": target, "required_annual_net_flow_per_productive_adviser_growth": required, "achieved_owner_irr": achieved, "search_bracket_productivity": [-0.50, 0.30], "search_bracket_irrs": [lower_irr, upper_irr], "all_other_inputs": "working", "working_productivity_assumption": 0.025})
    result = {"schema_version": 1, "runtime": platform.python_version(), "assumptions_sha256": hashlib.sha256(raw).hexdigest(), "reference_date": b["reference_date"], "price_inr": b["price_inr"], "anchors": a, "scenario_summaries": summaries, "multiple_sensitivities": sensitivities, "reverse_productivity": reverse, "annual_rows": all_rows, "validation": {"annual_cash_and_aum_identities_checked": len(all_rows), "known_shares_and_exercise_cash_checked": True, "no_funding_gap_in_specified_scenarios": True, "nci_zero": True, "meaning": "Numerical consistency only. Not independent investment validation."}}
    (ROOT / "results.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    for filename, rows in [("annual_paths.csv", all_rows), ("valuation_summary.csv", [{k:v for k,v in x.items() if k != "entry_prices_by_illustrative_return"} for x in summaries]), ("multiple_sensitivities.csv", sensitivities), ("reverse_productivity.csv", reverse)]:
        with (ROOT / filename).open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    print(json.dumps({"runtime": result["runtime"], "anchors": a, "scenarios": [{"name": x["scenario"], "years": x["horizon_years"], "irr": x["owner_irr"], "earnings": x["terminal_cash_owner_earnings_cr"], "aum": x["terminal_aum_cr"], "entry12": x["entry_prices_by_illustrative_return"]["0.12"]} for x in summaries]}, indent=2))


if __name__ == "__main__":
    main()
