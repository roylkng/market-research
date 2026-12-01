"""Funded Shaily scenarios. Standard library only, Python 3.12.14 reference.

Operating facts are input observations. Every future path is an unweighted
assumption. Output calculations do not establish forecast calibration.
"""

from copy import deepcopy
import csv
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def dump(value):
    return json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def irr(cashflows):
    if not any(x > 0 for x in cashflows[1:]):
        return None
    def npv(rate):
        return sum(x / (1 + rate) ** i for i, x in enumerate(cashflows))
    lo, hi = -0.999, 5.0
    while npv(hi) > 0:
        hi *= 2
    for _ in range(180):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def opening(inputs):
    r, ident, a = inputs["reported"], inputs["identity"], inputs["common_assumptions"]
    dividend = r["final_dividend_per_share"] * r["shares_at_dividend_record"] / 1e7
    nwc = (r["inventories"] + r["receivables"] + r["other_current_assets"]
           + r["other_current_financial_assets"] + r["current_loans"]
           - r["trade_payables"] - r["other_current_liabilities"])
    cash = r["cash"] + ident["october_exercise_cash"] - dividend
    def core_ebitda(prefix):
        return (r[prefix + "_pbt"] + r[prefix + "_da"]
                + r[prefix + "_finance_cost"] - r[prefix + "_other_income"])
    ttm_ebitda = core_ebitda("fy26") + core_ebitda("h1") - core_ebitda("prior_h1")
    cap = ident["issued_shares_current"] * ident["close_inr"] / 1e7
    debt = r["borrowings_current"] + r["borrowings_noncurrent"]
    reserve = max(a["operating_cash_floor"], 2 * r["h1_revenue"] * a["operating_cash_revenue"])
    excess = max(0.0, cash - reserve)
    return {
        "listed_market_capitalization": cap,
        "initial_cash_after_known_equity_and_prior_record_dividend": cash,
        "prior_record_dividend_cash": dividend,
        "opening_operating_nwc": nwc,
        "opening_financial_debt": debt,
        "opening_operating_reserve": reserve,
        "opening_excess_cash": excess,
        "opening_fixed_asset_proxy": r["ppe"] + r["intangible_assets"] + r["cwip_and_intangible_development"],
        "h1_core_ebitda_ex_other_income": core_ebitda("h1"),
        "ttm_core_ebitda_ex_other_income": ttm_ebitda,
        "entry_ev_to_ttm_core_ebitda": (cap + debt - excess) / ttm_ebitda,
        "h1_cash_after_capex_rent_and_interest": r["h1_cfo"] - r["h1_ppe_cash"] - r["h1_intangible_cash"] - r["h1_lease_principal"] - r["h1_interest_cash"],
        "h1_same_after_economic_sbc": r["h1_cfo"] - r["h1_ppe_cash"] - r["h1_intangible_cash"] - r["h1_lease_principal"] - r["h1_interest_cash"] - r["h1_sbc"],
        "q2_healthcare_revenue_per_reported_device_proxy_inr": r["q2_healthcare"] * 10 / r["q2_devices_million"],
        "largest_customer_share_of_fy26_revenue": r["fy26_largest_customer_revenue"] / r["fy26_revenue"],
        "year1_legacy_settlement_ex_prior_record_dividend": r["employee_provisions_current_and_noncurrent"] + r["current_tax_liabilities"] + r["annual_disputed_tax"] + max(0.0, r["other_current_financial_liabilities"] - dividend),
    }


def path(inputs, name, overrides=None):
    a = deepcopy(inputs["common_assumptions"])
    s = deepcopy(inputs["scenarios"][name])
    if overrides:
        a.update(overrides)
    for key in ("project_debt_cap", "equity_rescue_cap", "abu_dhabi_available_fraction"):
        if key in s and not (overrides and key in overrides):
            a[key] = s[key]
    o = opening(inputs)
    r = inputs["reported"]
    cash = o["initial_cash_after_known_equity_and_prior_record_dividend"]
    previous_nwc = o["opening_operating_nwc"]
    prior_revenue = 2 * r["h1_revenue"]
    previous_nonhealth = 2 * (r["h1_revenue"] - r["h1_healthcare"])
    fixed_assets = o["opening_fixed_asset_proxy"]
    term_debt = r["estimated_term_debt"]
    wc_debt = r["estimated_working_capital_debt"]
    project_debt = 0.0
    project_drawn = 0.0
    rescue_gross = 0.0
    shares = float(inputs["identity"]["model_starting_shares"])
    added_capacity = 0.0
    rows = []
    failure_year = None
    for ix in range(11):
        year = ix + 1
        start_cash, start_term, start_wc, start_project = cash, term_debt, wc_debt, project_debt
        start_shares = shares
        devices = s["devices_million"][ix]
        healthcare = devices * s["healthcare_revenue_per_device_proxy_inr"][ix] / 10
        nonhealth = s["nonhealth_revenue"][ix]
        revenue = healthcare + nonhealth
        margin = s["ebitda_margin"][ix] + a.get("margin_adjustment", 0.0)
        ebitda = revenue * margin
        rent = revenue * a["cash_rent_revenue"]
        da = revenue * a["owned_da_revenue"]
        nwc = revenue * (s["nwc_revenue"] + a.get("nwc_ratio_adjustment", 0.0))
        delta_nwc = nwc - previous_nwc
        operating_reserve = max(a["operating_cash_floor"], revenue * a["operating_cash_revenue"])
        available_capacity = a["india_nameplate_capacity_million"] + a["abu_dhabi_nameplate_capacity_million"] * a["abu_dhabi_available_fraction"][ix] + added_capacity
        if devices > available_capacity * a["mature_effective_utilization"] + 1e-9:
            raise AssertionError((name, year, "unfunded capacity", devices, available_capacity))
        next_ix = ix + 1
        required_next_capacity = s["devices_million"][next_ix] / a["mature_effective_utilization"]
        committed_next_capacity = a["india_nameplate_capacity_million"] + a["abu_dhabi_nameplate_capacity_million"] * a["abu_dhabi_available_fraction"][next_ix] + added_capacity
        add_capacity = max(0.0, required_next_capacity - committed_next_capacity)
        healthcare_growth_capex = add_capacity * a["new_capacity_cost_cr_per_million"] * (1 + a["capacity_cost_inflation"]) ** ix
        maintenance = revenue * a["maintenance_capex_revenue"]
        development = revenue * a["capitalized_development_revenue"]
        other_growth = a["electronics_and_other_expansion"][ix] + max(0.0, nonhealth - previous_nonhealth) * 0.35
        india_completion = a["india_completion_cash"][ix]
        abu_dhabi = a["abu_dhabi_build_cash"][ix] * a.get("abu_dhabi_cost_multiplier", 1.0)
        capex = maintenance + development + other_growth + india_completion + abu_dhabi + healthcare_growth_capex
        fixed_assets = fixed_assets + capex - da
        quality_cash = s["quality_and_exit_cash"][ix]
        legacy = (o["year1_legacy_settlement_ex_prior_record_dividend"] + a.get("extra_opening_settlement", 0.0)) if year == 1 else 0.0
        term_payment = min(term_debt, a["existing_term_repayment"][ix])
        wc_payment = wc_debt if year == a["existing_wc_maturity_year"] else 0.0
        if a["project_debt_amortization_start"] <= year <= a["project_debt_amortization_end"]:
            project_payment = project_debt / (a["project_debt_amortization_end"] - year + 1)
        else:
            project_payment = 0.0
        mandatory_principal = term_payment + wc_payment + project_payment
        # Existing debt receives a full opening-balance annual charge. New draws
        # bear a half-year charge. This is conservative on repayments.
        interest_existing = (term_debt + wc_debt) * a["debt_interest_rate"] + project_debt * a["project_debt_interest_rate"]
        new_wc = new_project = new_equity_gross = 0.0
        for _ in range(100):
            interest = interest_existing + new_wc * a["debt_interest_rate"] / 2 + new_project * a["project_debt_interest_rate"] / 2
            tax = max(0.0, ebitda - rent - da - interest) * a["cash_tax_rate"]
            operating_cash_after_investment = ebitda - rent - tax - interest - delta_nwc - capex - quality_cash - legacy
            pre_distribution = start_cash + operating_cash_after_investment - mandatory_principal + new_wc + new_project + new_equity_gross * (1 - a["equity_issue_cost_fraction"])
            need = max(0.0, operating_reserve - pre_distribution)
            if need < 1e-9:
                break
            increment = 0.0
            if year <= 2:
                take = min(need, max(0.0, a["project_debt_cap"] - project_drawn - new_project))
                new_project += take
                need -= take
                increment += take
            if year < a["existing_wc_maturity_year"]:
                take = min(need, max(0.0, a["working_capital_debt_cap"] - wc_debt - new_wc))
                new_wc += take
                need -= take
                increment += take
            take_gross = min(need / (1 - a["equity_issue_cost_fraction"]), max(0.0, a["equity_rescue_cap"] - rescue_gross - new_equity_gross))
            new_equity_gross += take_gross
            increment += take_gross * (1 - a["equity_issue_cost_fraction"])
            if increment < 1e-10:
                break
        # Recompute after the final draw, including its interest.
        interest = interest_existing + new_wc * a["debt_interest_rate"] / 2 + new_project * a["project_debt_interest_rate"] / 2
        tax = max(0.0, ebitda - rent - da - interest) * a["cash_tax_rate"]
        operating_cash_after_investment = ebitda - rent - tax - interest - delta_nwc - capex - quality_cash - legacy
        net_equity = new_equity_gross * (1 - a["equity_issue_cost_fraction"])
        pre_distribution = start_cash + operating_cash_after_investment - mandatory_principal + new_wc + new_project + net_equity
        project_debt = max(0.0, project_debt - project_payment + new_project)
        term_debt = max(0.0, term_debt - term_payment)
        wc_debt = max(0.0, wc_debt - wc_payment + new_wc)
        project_drawn += new_project
        rescue_gross += new_equity_gross
        new_shares = new_equity_gross * 1e7 / a["equity_rescue_issue_price_inr"]
        shares += new_shares
        distributable = max(0.0, min(pre_distribution - operating_reserve, operating_cash_after_investment - mandatory_principal))
        distribution = distributable * a["dividend_fraction_of_positive_cash"]
        cash = pre_distribution - distribution
        reserve_breach = cash < operating_reserve - 1e-6
        hard_failure = cash < -1e-6
        unlevered_tax = max(0.0, ebitda - rent - da) * a["cash_tax_rate"]
        unlevered_cash = ebitda - rent - unlevered_tax - capex - delta_nwc - quality_cash - legacy
        row = {
            "scenario": name, "year": year, "status": "FINANCING_FAILURE" if hard_failure else "RESERVE_BREACH" if reserve_breach else "FUNDED",
            "devices_million": devices, "healthcare_revenue_proxy": healthcare, "nonhealth_revenue": nonhealth,
            "revenue": revenue, "ebitda_margin": margin, "ebitda": ebitda, "owned_asset_da_proxy": da,
            "cash_rent": rent, "cash_tax": tax, "interest_cash": interest, "operating_nwc": nwc,
            "delta_nwc": delta_nwc, "opening_cash": start_cash, "operating_reserve": operating_reserve,
            "available_nameplate_capacity_million": available_capacity, "capacity_added_for_next_year_million": add_capacity,
            "maintenance_capex": maintenance, "capitalized_development": development,
            "india_completion_capex": india_completion, "abu_dhabi_build_capex": abu_dhabi,
            "healthcare_further_capacity_capex": healthcare_growth_capex, "nonhealth_growth_capex": other_growth,
            "total_capex": capex, "fixed_asset_book_proxy": fixed_assets,
            "quality_and_exit_cash": quality_cash, "legacy_obligation_cash": legacy,
            "cash_after_all_investment_before_principal": operating_cash_after_investment,
            "opening_term_debt": start_term, "opening_wc_debt": start_wc, "opening_project_debt": start_project,
            "term_principal_paid": term_payment, "wc_principal_paid": wc_payment, "project_principal_paid": project_payment,
            "new_project_debt": new_project, "new_wc_debt": new_wc,
            "equity_raised_gross": new_equity_gross, "equity_issue_cost": new_equity_gross - net_equity,
            "equity_raised_net": net_equity, "starting_shares": start_shares, "new_rescue_shares": new_shares,
            "ending_shares": shares, "distribution": distribution, "distribution_per_share": distribution * 1e7 / shares,
            "ending_cash": cash, "ending_term_debt": term_debt, "ending_wc_debt": wc_debt,
            "ending_project_debt": project_debt, "ending_debt": term_debt + wc_debt + project_debt,
            "unlevered_cash_after_all_investment": unlevered_cash,
            "operating_reserve_growth": max(0.0, operating_reserve - max(a["operating_cash_floor"], prior_revenue * a["operating_cash_revenue"])),
            "cumulative_equity_raised_gross": rescue_gross, "cumulative_project_debt_drawn": project_drawn,
        }
        rows.append(row)
        if hard_failure:
            failure_year = year
            break
        previous_nwc, previous_nonhealth, prior_revenue = nwc, nonhealth, revenue
        added_capacity += add_capacity
    return {"rows": rows, "failure_year": failure_year, "assumptions": a}


def terminal_and_returns(inputs, case, horizon, convention="normalized_cash", multiple=None, growth=None):
    a, rows = case["assumptions"], case["rows"]
    if case["failure_year"] is not None and case["failure_year"] <= horizon:
        return {"horizon": horizon, "status": "FINANCING_FAILURE", "failure_year": case["failure_year"], "irr": None, "zero_recovery_illustration_loss_fraction": 1.0, "reverse_entries": None}
    row = rows[horizon - 1]
    cash_multiple = a["terminal_cash_multiple"] if multiple is None else multiple
    terminal_growth = a["normalized_terminal_growth"] if growth is None else growth
    if convention == "normalized_cash":
        revenue = row["revenue"] * (1 + terminal_growth)
        ebitda = revenue * row["ebitda_margin"]
        rent = revenue * a["cash_rent_revenue"]
        da = revenue * a["owned_da_revenue"]
        tax = max(0.0, ebitda - rent - da) * a["cash_tax_rate"]
        maintenance = revenue * a["maintenance_capex_revenue"]
        development = revenue * a["capitalized_development_revenue"]
        growth_capex = row["revenue"] * terminal_growth * a["normalized_growth_capital_per_incremental_revenue"]
        delta_nwc = row["operating_nwc"] * terminal_growth
        reserve_growth = max(a["operating_cash_floor"], revenue * a["operating_cash_revenue"]) - row["operating_reserve"]
        terminal_cash = ebitda - rent - tax - maintenance - development - growth_capex - delta_nwc - reserve_growth
        enterprise_value = max(0.0, terminal_cash) * cash_multiple
        detail = {"next_revenue": revenue, "next_ebitda": ebitda, "next_rent": rent, "next_tax": tax, "next_maintenance": maintenance, "next_capitalized_development": development, "next_growth_capex": growth_capex, "next_delta_nwc": delta_nwc, "next_reserve_growth": reserve_growth, "cash_after_normalized_reinvestment": terminal_cash, "cash_multiple": cash_multiple, "normalized_growth": terminal_growth}
    elif convention == "continued_cash":
        forward = rows[horizon]
        terminal_cash = forward["unlevered_cash_after_all_investment"] - forward["operating_reserve_growth"]
        enterprise_value = max(0.0, terminal_cash) * cash_multiple
        detail = {"cash_after_continued_reinvestment": terminal_cash, "cash_multiple": cash_multiple}
    elif convention == "entry_ev_ebitda_retained":
        entry_multiple = opening(inputs)["entry_ev_to_ttm_core_ebitda"]
        enterprise_value = row["ebitda"] * entry_multiple
        detail = {"ev_to_ebitda": entry_multiple, "terminal_year_ebitda": row["ebitda"]}
    else:
        raise ValueError(convention)
    excess_cash = max(0.0, row["ending_cash"] - row["operating_reserve"])
    equity_value = max(0.0, enterprise_value + excess_cash - row["ending_debt"])
    terminal_per_share = equity_value * 1e7 / row["ending_shares"] * (1 - a["exit_cost_fraction"])
    flows = [-inputs["identity"]["close_inr"] * (1 + a["entry_cost_fraction"]) ] + [x["distribution_per_share"] for x in rows[:horizon]]
    flows[-1] += terminal_per_share
    reverse = {str(int(pref * 100)): sum(flows[y] / (1 + pref) ** y for y in range(1, len(flows))) / (1 + a["entry_cost_fraction"]) for pref in a["reverse_return_preferences"]}
    return {"horizon": horizon, "status": "FUNDED" if all(x["status"] == "FUNDED" for x in rows[:horizon]) else "RESERVE_BREACH", "convention": convention, "irr": irr(flows), "terminal_enterprise_value": enterprise_value, "terminal_debt": row["ending_debt"], "terminal_excess_cash": excess_cash, "terminal_equity_value": equity_value, "terminal_per_share_after_exit_cost": terminal_per_share, "annual_cash_per_share_including_entry_and_exit": flows, "reverse_entries": reverse, "terminal_bridge": detail}


def build(inputs):
    results = {"assessment_date": inputs["assessment_date"], "reference_price": inputs["identity"]["close_inr"], "reference_date": inputs["identity"]["close_date"], "unweighted_assumptions": True, "opening_bridge": opening(inputs), "scenarios": {}, "working_sensitivities": {}}
    cases = {}
    for name in inputs["scenarios"]:
        case = path(inputs, name)
        cases[name] = case
        results["scenarios"][name] = {"funding_failure_year": case["failure_year"], "annual_rows": case["rows"], "returns": {convention: {str(h): terminal_and_returns(inputs, case, h, convention) for h in (5, 10)} for convention in ("normalized_cash", "continued_cash", "entry_ev_ebitda_retained")}}
    for multiple in inputs["common_assumptions"]["terminal_cash_multiple_sensitivities"]:
        results["working_sensitivities"]["terminal_cash_" + str(multiple) + "x"] = {str(h): terminal_and_returns(inputs, cases["working"], h, multiple=multiple) for h in (5, 10)}
    for label, overrides in {
        "margin_minus_3pp": {"margin_adjustment": -0.03},
        "nwc_plus_5pp": {"nwc_ratio_adjustment": 0.05},
        "abu_dhabi_cost_plus_30pct": {"abu_dhabi_cost_multiplier": 1.3},
        "no_incremental_project_loan": {"project_debt_cap": 0},
        "no_incremental_project_loan_or_rescue_equity": {"project_debt_cap": 0, "equity_rescue_cap": 0},
        "opening_dividend_no_liability_overlap": {"extra_opening_settlement": opening(inputs)["prior_record_dividend_cash"]},
    }.items():
        c = path(inputs, "working", overrides)
        results["working_sensitivities"][label] = {"failure_year": c["failure_year"], "five_year_total_equity_raised": c["rows"][min(4, len(c["rows"]) - 1)]["cumulative_equity_raised_gross"], "returns": {str(h): terminal_and_returns(inputs, c, h) for h in (5, 10)}}
    results["working_sensitivities"]["terminal_normalized_growth_3pct"] = {str(h): terminal_and_returns(inputs, cases["working"], h, growth=0.03) for h in (5, 10)}
    required_multiples = {}
    for horizon in (5, 10):
        base = terminal_and_returns(inputs, cases["working"], horizon)
        row = cases["working"]["rows"][horizon - 1]
        result = {}
        for pref in inputs["common_assumptions"]["reverse_return_preferences"]:
            terminal_needed_per_share = inputs["identity"]["close_inr"] * (1 + inputs["common_assumptions"]["entry_cost_fraction"]) * (1 + pref) ** horizon
            terminal_needed_per_share -= sum(x["distribution_per_share"] * (1 + pref) ** (horizon - x["year"]) for x in cases["working"]["rows"][:horizon])
            needed_equity = terminal_needed_per_share / (1 - inputs["common_assumptions"]["exit_cost_fraction"]) * row["ending_shares"] / 1e7
            needed_ev = needed_equity + row["ending_debt"] - base["terminal_excess_cash"]
            result[str(int(pref * 100))] = needed_ev / base["terminal_bridge"]["cash_after_normalized_reinvestment"]
        required_multiples[str(horizon)] = result
    results["working_required_terminal_cash_multiples_at_current_price"] = required_multiples
    results["limits"] = [
        "No probabilities, benchmark outperformance or user-specific hurdle are assigned.",
        "Enterprise cash is unlevered after corporate tax, investment and reserve growth. Debt is deducted once at exit. Hold-period distributions are after interest and principal.",
        "Cash above the operating reserve is added once. Cash earns no forecast return. No royalty stream is separately added to healthcare revenue.",
        "Financing failure means the model's bounded sources cannot fund the path. Zero liquidation recovery is a severe assumption, not a reported Shaily insolvency or a universal recovery estimate.",
        "Personal capital-gains and dividend taxes are excluded. Entry and exit friction are each0.5%. Reference closes are not executable fills.",
    ]
    return results


def csv_bytes(results):
    all_rows = [row for case in results["scenarios"].values() for row in case["annual_rows"]]
    f = io.StringIO(newline="")
    writer = csv.DictWriter(f, fieldnames=list(all_rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(all_rows)
    return f.getvalue()


if __name__ == "__main__":
    inputs = json.loads((ROOT / "inputs.json").read_text())
    results = build(inputs)
    (ROOT / "results.json").write_text(dump(results))
    (ROOT / "annual.csv").write_text(csv_bytes(results))
    print(dump({name: {"failure_year": item["funding_failure_year"], "returns": {k: {h: v["irr"] for h, v in hs.items()} for k, hs in item["returns"].items()}} for name, item in results["scenarios"].items()}))
