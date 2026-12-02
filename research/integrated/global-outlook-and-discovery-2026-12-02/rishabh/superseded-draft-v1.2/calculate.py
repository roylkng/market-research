"""Rishabh financed scenarios. Standard library only, Python 3.12.14 reference.

Forward operating paths are unweighted assumptions. Reproduction checks cash
arithmetic and does not establish forecast calibration or investment alpha.
"""

from copy import deepcopy
import csv
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def dump(value):
    return json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def irr(flows):
    if not any(x > 0 for x in flows[1:]):
        return None

    def npv(rate):
        return sum(v / (1 + rate) ** t for t, v in enumerate(flows))

    low, high = -0.999, 3.0
    while npv(high) > 0:
        high *= 2
    for _ in range(180):
        mid = (low + high) / 2
        if npv(mid) > 0:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def opening(inputs, assumptions=None):
    r, i = inputs["reported"], inputs["identity"]
    a = assumptions or inputs["common_assumptions"]
    option_cash = (i["october_scheme_a_exercised"] * i["october_a_strike"]
                   + i["october_scheme_b_exercised"] * i["october_b_strike"]) / 1e7
    gross_cash = r["cash"] + r["other_current_bank_balances"]
    cash = gross_cash + option_cash - a["blocked_current_cash"] - a["nci_opening_cash_exclusion"]
    trade_nwc = r["inventory"] + r["receivables"] - r["trade_payables"]
    operating_nwc = (trade_nwc + r["other_current_assets"] + r["other_current_financial_assets"]
                     - r["other_current_liabilities"] - r["other_current_financial_liabilities"])
    debt = r["borrowings_current"] + r["borrowings_noncurrent"]
    reserve = max(a["operating_cash_floor"], 2 * r["h1_revenue"] * a["operating_cash_revenue_fraction"])
    excess = max(0, cash - reserve)
    issued_cap = i["issued_shares_current"] * i["close_inr"] / 1e7
    fd_cap = i["fully_diluted_existing_shares"] * i["close_inr"] / 1e7
    ttm_adjusted = r["fy26_adjusted_ebitda"] + r["h1_group_adjusted_ebitda"] - r["prior_h1_adjusted_ebitda"]
    ttm_reported = r["fy26_reported_ebitda"] + r["h1_group_reported_ebitda"] - r["prior_h1_reported_ebitda"]
    historical = r["h1_cfo"] - r["h1_capex"] - r["h1_lease_principal"] - r["h1_interest_cash"]
    return {
        "listed_market_capitalization": issued_cap,
        "fully_diluted_entry_equity_value": fd_cap,
        "gross_current_cash_and_bank": gross_cash,
        "cash_less_borrowings_face_statements": gross_cash - debt,
        "cash_including_all_noncurrent_financial_assets_less_borrowings": gross_cash + r["other_noncurrent_financial_assets"] - debt,
        "cash_including_all_other_financial_assets_less_borrowings": gross_cash + r["other_noncurrent_financial_assets"] + r["other_current_financial_assets"] - debt,
        "management_net_cash_claim": r["management_net_cash_claim"],
        "october_option_exercise_cash": option_cash,
        "available_starting_cash_after_reserves": cash,
        "opening_financial_debt": debt,
        "opening_trade_nwc": trade_nwc,
        "opening_operating_nwc": operating_nwc,
        "opening_net_income_tax_settlement": max(0, r["current_income_tax_liability"] - r["current_income_tax_asset"]),
        "opening_operating_reserve": reserve,
        "opening_excess_available_cash": excess,
        "ttm_adjusted_ebitda": ttm_adjusted,
        "ttm_reported_ebitda": ttm_reported,
        "entry_ev_to_ttm_adjusted_ebitda": (fd_cap + debt - excess) / ttm_adjusted,
        "entry_ev_to_ttm_reported_ebitda": (fd_cap + debt - excess) / ttm_reported,
        "h1_cash_after_capex_lease_and_interest": historical,
        "h1_same_after_subsidy_refund": historical - r["h1_capital_subsidy_refund"],
        "h1_same_after_economic_sbc": historical - r["h1_capital_subsidy_refund"] - r["h1_sbc_cfo_addback"],
        "all_march_sar_intrinsic_at_entry_if_still_outstanding": r["sar_units_at_march_31"] * max(0, i["close_inr"] - r["sar_strike"]) / 1e7
    }


def path(inputs, name, common_overrides=None, scenario_overrides=None, label=None):
    a = deepcopy(inputs["common_assumptions"])
    a.update(common_overrides or {})
    s = deepcopy(inputs["scenarios"][name])
    s.update(scenario_overrides or {})
    o = opening(inputs, a)
    r, i = inputs["reported"], inputs["identity"]
    cash, debt = o["available_starting_cash_after_reserves"], o["opening_financial_debt"]
    old_debt = debt
    eei, hpdc = 2 * r["h1_eei_revenue"], 2 * r["h1_hpdc_revenue"]
    nwc, reserve = o["opening_operating_nwc"], o["opening_operating_reserve"]
    shares = float(i["fully_diluted_existing_shares"])
    total_draws = total_equity = 0.0
    loans = []
    rows = []
    failure = None
    for t in range(a["horizon_years"]):
        year = t + 1
        start_cash, start_debt, start_shares, previous_reserve = cash, debt, shares, reserve
        old_eei, old_hpdc = eei, hpdc
        eei *= 1 + s["eei_growth"][t]
        hpdc *= 1 + s["hpdc_growth"][t]
        revenue = eei + hpdc
        eei_ebitda, hpdc_ebitda = eei * s["eei_margin"][t], hpdc * s["hpdc_margin"][t]
        eei_da, hpdc_da = eei * a["eei_da_revenue_fraction"], hpdc * a["hpdc_da_revenue_fraction"]
        # No automatic cross-border use of casting losses or financing shields.
        eei_tax = max(0, eei_ebitda - eei_da) * a["cash_tax_rate"]
        hpdc_tax = max(0, hpdc_ebitda - hpdc_da) * a["cash_tax_rate"]
        eei_maintenance = eei * a["eei_maintenance_revenue_fraction"]
        hpdc_maintenance = hpdc * a["hpdc_maintenance_revenue_fraction"]
        capacity_fraction = (a["growth_capex_fraction_year1"] if year == 1
                             else a["growth_capex_fraction_year2"] if year == 2 else 1.0)
        eei_growth_capex = max(0, eei - old_eei) / a["eei_incremental_fixed_asset_turns"] * capacity_fraction
        hpdc_growth_capex = max(0, hpdc - old_hpdc) / a["hpdc_incremental_fixed_asset_turns"] * capacity_fraction
        capex = eei_maintenance + hpdc_maintenance + eei_growth_capex + hpdc_growth_capex
        next_nwc = eei * s["eei_nwc_revenue_fraction"] + hpdc * s["hpdc_nwc_revenue_fraction"]
        nwc_investment = next_nwc - nwc
        nwc = next_nwc
        reserve = max(a["operating_cash_floor"], revenue * a["operating_cash_revenue_fraction"])
        lease = a["annual_cash_lease_y1"] * (1 + a["lease_growth"]) ** t
        nci = max(0, eei_ebitda - eei_tax - eei_maintenance - lease) * a["nci_positive_operating_cash_fraction"]
        claims = s["legal_tax_claim_cash"][t]
        subsidy = s["additional_subsidy_refund"][t]
        benefits = s["legacy_benefit_cash_timing"][t]
        sar = s["legacy_sar_cash"][t]
        opening_tax = o["opening_net_income_tax_settlement"] if year == 1 else 0.0
        interest_existing = start_debt * a["borrowing_rate"]
        operating_cash_pre_new_interest = (eei_ebitda + hpdc_ebitda - eei_tax - hpdc_tax - capex
                                          - nwc_investment - lease - nci - claims - subsidy - benefits - sar
                                          - interest_existing - opening_tax)
        treasury_interest = start_cash * a["cash_yield"] * (1 - a["cash_tax_rate"])
        old_principal = min(old_debt, a["opening_debt_principal_schedule"][t])
        old_debt -= old_principal
        new_principal = 0.0
        for loan in loans:
            if year > loan["year"]:
                principal = min(loan["balance"], loan["original"] * a["new_debt_annual_repayment_fraction"])
                loan["balance"] -= principal
                new_principal += principal
        cash = start_cash + operating_cash_pre_new_interest + treasury_interest - old_principal - new_principal
        gap = max(0, reserve - cash)
        # Half-year cash interest on a new draw is paid from the same finite draw.
        new_debt = min(max(0, a["new_debt_total_draw_cap"] - total_draws),
                       gap / (1 - a["borrowing_rate"] / 2))
        new_interest = new_debt * a["borrowing_rate"] / 2
        cash += new_debt - new_interest
        total_draws += new_debt
        if new_debt > 0:
            loans.append({"year": year, "original": new_debt, "balance": new_debt})
        rescue_equity = min(max(0, a["rescue_equity_total_cap"] - total_equity), max(0, reserve - cash))
        total_equity += rescue_equity
        cash += rescue_equity
        fresh_grant_shares = start_shares * s["future_annual_share_grant_fraction"]
        rescue_shares = rescue_equity * 1e7 / a["rescue_equity_price_inr"]
        shares = start_shares + fresh_grant_shares + rescue_shares
        debt = old_debt + sum(loan["balance"] for loan in loans)
        dividend = 0.0
        if new_debt < 1e-9 and rescue_equity < 1e-9 and cash >= reserve:
            dividend = (cash - reserve) * a["dividend_fraction_of_cash_above_reserve_after_financing"]
            cash -= dividend
        operating_cash = operating_cash_pre_new_interest - new_interest
        if cash + 1e-7 < reserve:
            failure = {"year": year, "type": "OPERATING_RESERVE_BREACH", "cash": cash,
                       "required_reserve": reserve, "funding_gap": reserve - cash,
                       "hard_cash_insolvency": cash < 0}
        row = {
            "scenario": label or name, "year": year, "eei_revenue": eei, "hpdc_revenue": hpdc,
            "revenue": revenue, "eei_margin": s["eei_margin"][t], "hpdc_margin": s["hpdc_margin"][t],
            "eei_adjusted_ebitda": eei_ebitda, "hpdc_adjusted_ebitda": hpdc_ebitda,
            "adjusted_ebitda": eei_ebitda + hpdc_ebitda, "cash_tax": eei_tax + hpdc_tax,
            "maintenance_capex": eei_maintenance + hpdc_maintenance,
            "growth_capex": eei_growth_capex + hpdc_growth_capex, "total_capex": capex,
            "operating_nwc": nwc, "nwc_investment": nwc_investment,
            "cash_lease": lease, "cash_interest": interest_existing + new_interest,
            "nci_cash": nci, "legacy_sar_cash": sar, "legal_tax_claim_cash": claims,
            "opening_income_tax_settlement": opening_tax,
            "subsidy_refund": subsidy, "legacy_benefit_cash_timing": benefits,
            "owner_cash_before_financing_and_reserve": operating_cash,
            "reserve_increase": reserve - previous_reserve,
            "owner_cash_after_reserve_increase": operating_cash - (reserve - previous_reserve),
            "treasury_interest_after_tax": treasury_interest,
            "opening_cash": start_cash, "old_debt_principal": old_principal,
            "new_debt_principal": new_principal, "new_debt": new_debt, "rescue_equity": rescue_equity,
            "dividend": dividend, "dividend_per_share": dividend * 1e7 / shares,
            "ending_cash": cash, "required_cash_reserve": reserve,
            "ending_debt": debt, "cumulative_new_debt_drawn": total_draws,
            "cumulative_rescue_equity": total_equity, "opening_shares": start_shares,
            "fresh_grant_shares": fresh_grant_shares, "rescue_shares": rescue_shares,
            "ending_shares": shares, "funded": failure is None,
            "cash_bridge_error": cash - (start_cash + operating_cash + treasury_interest - old_principal
                                           - new_principal + new_debt + rescue_equity - dividend),
            "debt_bridge_error": debt - (start_debt - old_principal - new_principal + new_debt),
            "share_bridge_error": shares - start_shares - fresh_grant_shares - rescue_shares
        }
        rows.append(row)
        if failure:
            break
    return {"assumptions": a, "scenario_assumptions": s, "opening": o, "rows": rows, "failure": failure}


def terminal(inputs, p, horizon, convention="normalized_owner_cash", multiple=None):
    if len(p["rows"]) < horizon or not p["rows"][horizon - 1]["funded"]:
        return {"funded": False, "irr": None, "failure": p["failure"]}
    a, s, r = p["assumptions"], p["scenario_assumptions"], p["rows"][horizon - 1]
    j = min(horizon, len(s["eei_growth"]) - 1)
    continued = convention == "continued_growth_owner_cash"
    ge = s["eei_growth"][j] if continued else a["terminal_normalized_growth"]
    gh = s["hpdc_growth"][j] if continued else a["terminal_normalized_growth"]
    eei, hpdc = r["eei_revenue"] * (1 + ge), r["hpdc_revenue"] * (1 + gh)
    eei_ebitda, hpdc_ebitda = eei * s["eei_margin"][j], hpdc * s["hpdc_margin"][j]
    eei_tax = max(0, eei_ebitda - eei * a["eei_da_revenue_fraction"]) * a["cash_tax_rate"]
    hpdc_tax = max(0, hpdc_ebitda - hpdc * a["hpdc_da_revenue_fraction"]) * a["cash_tax_rate"]
    em, hm = eei * a["eei_maintenance_revenue_fraction"], hpdc * a["hpdc_maintenance_revenue_fraction"]
    growth_capex = (max(0, eei - r["eei_revenue"]) / a["eei_incremental_fixed_asset_turns"]
                    + max(0, hpdc - r["hpdc_revenue"]) / a["hpdc_incremental_fixed_asset_turns"])
    next_nwc = eei * s["eei_nwc_revenue_fraction"] + hpdc * s["hpdc_nwc_revenue_fraction"]
    delta_nwc = next_nwc - r["operating_nwc"]
    lease = r["cash_lease"] * (1 + a["lease_growth"])
    nci = max(0, eei_ebitda - eei_tax - em - lease) * a["nci_positive_operating_cash_fraction"]
    next_reserve = max(a["operating_cash_floor"], (eei + hpdc) * a["operating_cash_revenue_fraction"])
    delta_reserve = next_reserve - r["required_cash_reserve"]
    reserve_interest = r["required_cash_reserve"] * a["cash_yield"] * (1 - a["cash_tax_rate"])
    cash = (eei_ebitda + hpdc_ebitda - eei_tax - hpdc_tax - em - hm - growth_capex
            - delta_nwc - lease - nci - delta_reserve + reserve_interest)
    excess = max(0, r["ending_cash"] - r["required_cash_reserve"])
    post_horizon_grant = s["future_annual_share_grant_fraction"]
    if convention == "entry_adjusted_ebitda_multiple":
        m = p["opening"]["entry_ev_to_ttm_adjusted_ebitda"]
        basis = r["adjusted_ebitda"]
        # EBITDA convention uses end-year earnings, as entry uses trailing EBITDA.
    else:
        m = multiple if multiple is not None else a["terminal_owner_cash_multiple"]
        basis = cash
    equity = max(0, (m * basis + excess - r["ending_debt"]) / (1 + m * post_horizon_grant))
    terminal_per_share = equity * 1e7 / r["ending_shares"]
    dividends = [row["dividend_per_share"] for row in p["rows"][:horizon]]
    flows = [-inputs["identity"]["close_inr"] * (1 + a["entry_cost_fraction"])] + dividends
    flows[-1] += terminal_per_share * (1 - a["exit_cost_fraction"])
    reverse = {}
    for preference in a["reverse_return_preferences"]:
        pv = sum(v / (1 + preference) ** t for t, v in enumerate(flows[1:], 1))
        reverse[str(preference)] = pv / (1 + a["entry_cost_fraction"])
    return {
        "funded": True, "convention": convention, "multiple": m, "horizon_years": horizon,
        "irr": irr(flows), "terminal_next_eei_growth": ge, "terminal_next_hpdc_growth": gh,
        "terminal_funded_operating_cash": cash, "terminal_growth_capex": growth_capex,
        "terminal_maintenance_capex": em + hm, "terminal_nwc_investment": delta_nwc,
        "terminal_operating_reserve_increase": delta_reserve,
        "terminal_operating_reserve_interest_after_tax": reserve_interest,
        "terminal_cash_lease": lease, "terminal_nci_cash": nci,
        "terminal_valuation_basis": basis, "post_horizon_annual_grant_fraction": post_horizon_grant,
        "excess_cash_at_exit": excess, "debt_at_exit": r["ending_debt"],
        "equity_value_at_exit": equity, "terminal_value_per_share_before_exit_cost": terminal_per_share,
        "cumulative_dividends_per_share": sum(dividends), "entry_price_illustrations": reverse,
        "cash_flows_per_share_after_costs": flows
    }


def evaluate(inputs):
    results = {
        "model_version": inputs["model_version"], "reference_python": "3.12.14",
        "classification": inputs["classification"], "assessment_date_ist": inputs["assessment_date_ist"],
        "opening": opening(inputs), "scenarios": {}, "sensitivities": {},
        "calibrated_probabilities": None, "benchmark_relative_forecast": None
    }
    all_rows = []
    paths = {}
    for name in inputs["scenarios"]:
        p = path(inputs, name)
        paths[name] = p
        all_rows.extend(p["rows"])
        results["scenarios"][name] = {
            "failure": p["failure"], "years_modeled": len(p["rows"]),
            "total_capex": sum(r["total_capex"] for r in p["rows"]),
            "total_growth_capex": sum(r["growth_capex"] for r in p["rows"]),
            "total_new_debt_drawn": p["rows"][-1]["cumulative_new_debt_drawn"],
            "total_rescue_equity": p["rows"][-1]["cumulative_rescue_equity"],
            "total_nci_cash": sum(r["nci_cash"] for r in p["rows"]),
            "year5_revenue": p["rows"][4]["revenue"] if len(p["rows"]) >= 5 else None,
            "year10_revenue": p["rows"][9]["revenue"] if len(p["rows"]) >= 10 else None,
            "year10_shares": p["rows"][9]["ending_shares"] if len(p["rows"]) >= 10 else None,
            "horizons": {
                str(h): {c: terminal(inputs, p, h, c) for c in (
                    "normalized_owner_cash", "continued_growth_owner_cash", "entry_adjusted_ebitda_multiple")}
                for h in (5, 10)
            }
        }
    results["working_multiple_grid"] = {
        str(h): {str(m): terminal(inputs, paths["working"], h, multiple=m)
                 for m in inputs["common_assumptions"]["terminal_multiple_grid"]}
        for h in (5, 10)
    }
    variants = {
        "only_known_ipo_cash_excluded": ({"blocked_current_cash": 2.149}, {}),
        "restricted_cash_30": ({"blocked_current_cash": 30.0}, {}),
        "no_unmeasured_spare_capacity": ({"growth_capex_fraction_year1": 1.0, "growth_capex_fraction_year2": 1.0}, {}),
        "working_capital_five_points_higher": ({}, {"eei_nwc_revenue_fraction": 0.32, "hpdc_nwc_revenue_fraction": 0.32}),
        "eei_margin_18_percent": ({}, {"eei_margin": [0.18] * 10}),
        "eei_margin_23_percent": ({}, {"eei_margin": [0.23] * 10}),
        "hpdc_no_margin_recovery": ({}, {"hpdc_margin": [-0.038] * 10}),
        "no_interim_dividends": ({"dividend_fraction_of_cash_above_reserve_after_financing": 0.0}, {}),
        "double_working_sar_budget": ({}, {"legacy_sar_cash": [6, 6, 4, 0, 0, 0, 0, 0, 0, 0]})
    }
    for label, (common, scenario) in variants.items():
        p = path(inputs, "working", common, scenario, label)
        all_rows.extend(p["rows"])
        results["sensitivities"][label] = {str(h): terminal(inputs, p, h) for h in (5, 10)}
    results["severe_financing_boundaries"] = {}
    for label, common in {
        "no_uncommitted_external_funding": {"new_debt_total_draw_cap": 0.0, "rescue_equity_total_cap": 0.0},
        "new_debt_only_no_rescue_equity": {"rescue_equity_total_cap": 0.0}
    }.items():
        p = path(inputs, "severe_continued_support", common, label=label)
        all_rows.extend(p["rows"])
        results["severe_financing_boundaries"][label] = {
            "failure": p["failure"], "years_modeled": len(p["rows"]),
            "horizons": {str(h): terminal(inputs, p, h) for h in (5, 10)}
        }
    results["illustrative_product_mix_not_reported"] = {
        "explanation": "Arithmetic only. A 25% established-product margin and 7% solar/EMS margin produce these blended margins. Actual product revenue and profit mix is undisclosed.",
        "blended_eei_margin_by_adjacent_revenue_share": {
            str(s): (1 - s) * 0.25 + s * 0.07 for s in (0.10, 0.20, 0.30)
        }
    }
    results["verification"] = {
        "annual_rows": len(all_rows),
        "maximum_absolute_cash_bridge_error": max(abs(r["cash_bridge_error"]) for r in all_rows),
        "maximum_absolute_debt_bridge_error": max(abs(r["debt_bridge_error"]) for r in all_rows),
        "maximum_absolute_share_bridge_error": max(abs(r["share_bridge_error"]) for r in all_rows),
        "independent_market_trials_added": 0,
        "investment_validation_evidence_added": 0
    }
    for row in all_rows:
        assert abs(row["cash_bridge_error"]) < 1e-8
        assert abs(row["debt_bridge_error"]) < 1e-8
        assert abs(row["share_bridge_error"]) < 1e-6
        assert row["cumulative_new_debt_drawn"] <= inputs["common_assumptions"]["new_debt_total_draw_cap"] + 1e-8
        assert row["cumulative_rescue_equity"] <= inputs["common_assumptions"]["rescue_equity_total_cap"] + 1e-8
        assert row["fresh_grant_shares"] >= 0
        if row["new_debt"] > 1e-8 or row["rescue_equity"] > 1e-8:
            assert row["dividend"] == 0
    return results, all_rows


def main():
    inputs = json.loads((ROOT / "inputs.json").read_text())
    results, rows = evaluate(inputs)
    (ROOT / "results.json").write_text(dump(results))
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    (ROOT / "annual.csv").write_text(out.getvalue())
    print(dump({name: {"five_year": item["horizons"]["5"]["normalized_owner_cash"]["irr"],
                       "ten_year": item["horizons"]["10"]["normalized_owner_cash"]["irr"],
                       "failure": item["failure"]}
                for name, item in results["scenarios"].items()}), end="")


if __name__ == "__main__":
    main()
