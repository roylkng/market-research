#!/usr/bin/env python3
"""Deterministic, standard-library Rainbow hospital-cohort underwriting.

Run with Python 3.12.14: python calculator.py
Inputs: assumptions.json. Outputs: results.json, summary.csv, annual_paths.csv,
cohort_paths.csv, sensitivities.csv, reverse_entries.csv, price_implied.csv.

Amounts are INR crore. One crore is 10,000,000 rupees. Shares are whole-share
claims represented as floats where a prospective dilution convention requires it.
No downloads, random numbers, proprietary packages or probability estimates.
"""
from __future__ import annotations

import copy
import csv
import json
import math
import platform
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUPEES_PER_CRORE = 10_000_000


def interpolate(start: float, five: float, ten: float, year: int) -> float:
    return start + (five - start) * year / 5 if year <= 5 else five + (ten - five) * (year - 5) / 5


def prepare(a: dict) -> dict:
    """Calibrate to twice H1 revenue, doctors and cash-rent EBITDA, not to LTM."""
    r, c = a["reference"], a["common"]
    revenue = 2 * r["h1_revenue"]
    ebitda = 2 * r["h1_after_rent_ebitda"]
    raw = sum(x["operational_beds"] * x["occupancy"] * x["arpob"] * 365 / RUPEES_PER_CRORE for x in a["existing_cohorts"])
    scale = revenue / raw
    fixed_doctor_per_opbed = (2 * r["h1_doctor_fees"] - c["doctor_variable_revenue_fraction"] * revenue) / r["h1_group_operational_beds"]
    rent_per_capacity = 2 * (r["h1_lease_interest_cash"] + r["h1_lease_principal_cash"]) / sum(x["capacity"] for x in a["existing_cohorts"])
    cohorts = copy.deepcopy(a["existing_cohorts"])
    for x in cohorts:
        x["base_revenue"] = x["operational_beds"] * x["occupancy"] * x["arpob"] * 365 / RUPEES_PER_CRORE * scale
    residual = ebitda - sum(x["base_revenue"] * x["ebitda_margin_rounded"] for x in cohorts)
    for x in cohorts:
        x["calibrated_margin"] = x["ebitda_margin_rounded"] + (residual / x["base_revenue"] if x["id"] == "mature" else 0)
        doctors = x["base_revenue"] * c["doctor_variable_revenue_fraction"] + x["operational_beds"] * fixed_doctor_per_opbed
        variable = x["base_revenue"] * (c["materials_variable_revenue_fraction"] + c["other_variable_revenue_fraction"])
        rent = rent_per_capacity * x["capacity"]
        fixed_other = x["base_revenue"] * (1 - x["calibrated_margin"]) - doctors - variable - rent
        assert fixed_other > 0
        x["fixed_other_per_opbed"] = fixed_other / x["operational_beds"]
    return {"revenue_scale":scale, "fixed_doctor_per_opbed":fixed_doctor_per_opbed,
            "rent_per_capacity":rent_per_capacity, "rounded_cohort_ebitda_residual":residual,
            "cohorts":cohorts, "base_revenue":revenue, "base_ebitda":ebitda}


def cohort_economics(a: dict, p: dict, s: dict, x: dict, year: int,
                     opening: int | None = None, occupancy_shift: float = 0.0,
                     arpob_multiplier: float = 1.0) -> dict:
    c = a["common"]
    new_project = opening is not None
    owner = x["owner_fraction"]
    if x.get("owner_fraction_after_put") and year >= c["put_settlement_year"]:
        owner = x["owner_fraction_after_put"]
    price_factor = math.prod(1 + g for g in s["arpob_growth"][:year])
    if not new_project:
        prefix = "mature" if x["id"] == "mature" else "emerging" if x["id"].startswith("emerging") else "existing_new"
        occupancy = interpolate(x["occupancy"], s[prefix+"_occupancy_5"], s[prefix+"_occupancy_10"], year)
        start_ratio = x["operational_beds"] / x["capacity"]
        target_ratio = start_ratio if prefix == "mature" else c["new_project_census_ratio"]
        ratio = start_ratio + (target_ratio - start_ratio) * min(year / 2, 1)
        if prefix == "existing_new" and year > 5:
            ratio += (s["new_operational_ratio_late"] - c["new_project_census_ratio"]) * (year-5)/5
        fraction = 1.0
        arpob = x["arpob"] * price_factor * arpob_multiplier
        fixed_other_rate = x["fixed_other_per_opbed"]
        doctor_multiplier = 1.0
        rent_factor = 1.0
        preopening = 0.0
        margin_cap = s["mature_margin_cap" if prefix == "mature" else "emerging_margin_cap" if prefix == "emerging" else "new_margin_cap"]
    else:
        age = year - opening
        fraction = 0.0 if age < 0 else c["new_project_first_year_fraction"] if age == 0 else 1.0
        occupancy = 0 if age < 0 else s["new_occupancy_curve"][min(age,9)]
        ratio = c["new_project_census_ratio"]
        if age >= 5:
            ratio += (s["new_operational_ratio_late"] - ratio) * min((age-4)/5,1)
        arpob = x["arpob_2026"] * price_factor * arpob_multiplier
        fixed_other_rate = c["new_project_fixed_other_cost_per_operational_bed"]
        doctor_multiplier = c["new_project_doctor_retainer_multiplier"]
        rent_factor = x["rent_factor"]
        preopening = x["funded_cost"] * c["preopening_cost_project_fraction"] if year == max(1,opening-1) else 0.0
        margin_cap = s["new_margin_cap"]
    occupancy = min(0.85, max(0.0, occupancy + occupancy_shift)) if fraction else 0
    op_beds = x["capacity"] * ratio * fraction
    revenue = op_beds * occupancy * arpob * 365 / RUPEES_PER_CRORE * p["revenue_scale"]
    doctors = revenue * c["doctor_variable_revenue_fraction"] + op_beds * p["fixed_doctor_per_opbed"] * doctor_multiplier * (1+s["doctor_wage_growth"])**year
    materials = revenue * c["materials_variable_revenue_fraction"]
    other_variable = revenue * (c["other_variable_revenue_fraction"] + (s["variable_cost_extra"] if year else 0))
    other_fixed = op_beds * fixed_other_rate * (1+s["other_fixed_cost_growth"])**year
    cash_rent = x["capacity"] * fraction * p["rent_per_capacity"] * rent_factor * (1+c["rent_annual_escalation"])**year
    ebitda_before_reinvestment = revenue - doctors - materials - other_variable - other_fixed - cash_rent - preopening
    quality_reinvestment = max(ebitda_before_reinvestment - revenue * margin_cap, 0) if year else 0.0
    ebitda = ebitda_before_reinvestment - quality_reinvestment
    depreciation = revenue * c["nonlease_depreciation_revenue_fraction"]
    ebit = ebitda - depreciation
    tax_rate = s["tax_early"] if year <= 3 else s["tax_late"]
    cash_tax = max(ebit, 0) * tax_rate
    nopat = ebit - cash_tax
    maintenance = revenue * s["maintenance_fraction"]
    return {"year":year, "cohort":x["id"], "opening_year":opening,
            "capacity":x["capacity"] if fraction else 0, "annual_operating_fraction":fraction,
            "operational_beds":op_beds, "occupancy":occupancy, "arpob":arpob,
            "owner_fraction":owner, "revenue":revenue, "doctor_cost":doctors,
            "materials":materials, "other_variable_cost":other_variable, "other_fixed_cost":other_fixed,
            "cash_rent":cash_rent, "preopening_cost":preopening,
            "quality_reinvestment":quality_reinvestment, "after_rent_ebitda":ebitda,
            "after_rent_ebitda_margin":ebitda/revenue if revenue else None,
            "nonlease_depreciation":depreciation, "ebit":ebit,
            "cash_operating_tax":cash_tax, "nopat":nopat, "maintenance_capex":maintenance,
            "owner_revenue":owner*revenue, "owner_ebitda":owner*ebitda,
            "owner_depreciation":owner*depreciation, "owner_nopat":owner*nopat,
            "owner_maintenance_capex":owner*maintenance}


def project_plan(a: dict, s: dict) -> list[dict]:
    c = a["common"]
    projects = []
    for x in a["projects"]:
        if x["id"] in s["cancel_projects"]:
            continue
        x = copy.deepcopy(x)
        x["open_year"] += s["project_delay_years"]
        x["funded_cost"] = (x["remaining_capex_before_cwip"] - x["cwip_credit"]) * s["project_capex_multiplier"] * (1+c["project_capex_inflation"])**max(x["open_year"]-1,0)
        projects.append(x)
    for q in s["option_projects"]:
        x = copy.deepcopy(q)
        x.update(owner_fraction=1.0, rent_factor=1.05, arpob_2026=57000,
                 funded_cost=q["capacity"]*c["additional_option_bed_cost_2026"]*(1+c["project_capex_inflation"])**(q["open_year"]-1))
        projects.append(x)
    for x in projects:
        schedule = {}
        for lag, proportion in [(2,0.30),(1,0.50),(0,0.20)]:
            year = max(1,x["open_year"]-lag)
            schedule[year] = schedule.get(year,0) + x["funded_cost"]*proportion
        x["cash_schedule"] = schedule
    return projects


def simulate(a: dict, scenario: str, *, tweaks: dict | None = None) -> dict:
    a = copy.deepcopy(a)
    tweaks = tweaks or {}
    s = a["scenarios"][scenario]
    for key in ["project_capex_multiplier","maintenance_fraction","put_payment_multiple","working_capital_fraction"]:
        if key in tweaks:
            s[key] = tweaks[key]
    if "arpob_growth" in tweaks:
        s["arpob_growth"] = [tweaks["arpob_growth"]]*10
    r,c = a["reference"],a["common"]
    if "opening_cash" in tweaks:
        c["opening_owner_liquidity"] = tweaks["opening_cash"]
    if "future_dilution_per_year" in tweaks:
        c["future_dilution_per_year"] = tweaks["future_dilution_per_year"]
    p = prepare(a)
    projects = project_plan(a,s)
    cash = c["opening_owner_liquidity"]
    debt = 0.0
    shares = float(r["issued_shares"])
    owner_wc = c["opening_owner_working_capital"]
    cumulative_equity = 0.0
    cumulative_dividend = 0.0
    cumulative_growth = 0.0
    prior_cohort_working_capital = {}
    prior_cohort_ownership = {}
    funding_failed = False
    failure_year = None
    annual, all_cohorts = [],[]
    max_rescue_equity = 300.0
    baseline = [cohort_economics(a,p,s,x,0) for x in p["cohorts"]]
    base_owner_nopat = sum(x["owner_nopat"] for x in baseline)
    base_owner_revenue = sum(x["owner_revenue"] for x in baseline)
    opening_reserve = c["cash_reserve_owner_revenue_fraction"] * base_owner_revenue
    starting_operating_multiple = (r["price"]*shares/RUPEES_PER_CRORE - max(cash-opening_reserve,0) + r["put_liability_proxy"]) / base_owner_nopat
    if "extra_starting_shares" in tweaks:
        shares += tweaks["extra_starting_shares"]
    for year in range(1,11):
        if funding_failed:
            row = {k:0.0 for k in annual[-1] if isinstance(annual[-1][k],(float,int))}
            row.update(scenario=scenario,year=year,anniversary=f"{2026+year}-11-30",funding_failed=True,
                       financial_debt=debt,shares=shares,cumulative_equity_raised=cumulative_equity,
                       cumulative_dividends=cumulative_dividend,cumulative_owner_growth_capex=cumulative_growth,
                       unfinanced_requirement=0.0, debt_borrowed=0.0, debt_repaid=0.0, cash_begin=cash, cash_end=cash)
            annual.append(row)
            continue
        rows = [cohort_economics(a,p,s,x,year,occupancy_shift=tweaks.get("occupancy_shift",0),arpob_multiplier=tweaks.get("arpob_multiplier",1)) for x in p["cohorts"]]
        rows += [cohort_economics(a,p,s,x,year,opening=x["open_year"],occupancy_shift=tweaks.get("occupancy_shift",0),arpob_multiplier=tweaks.get("arpob_multiplier",1)) for x in projects]
        all_cohorts.extend(rows)
        total = lambda key: sum(x[key] for x in rows)
        owner_revenue, owner_ebitda, owner_nopat = total("owner_revenue"),total("owner_ebitda"),total("owner_nopat")
        owner_operational_beds = sum(x["operational_beds"]*x["owner_fraction"] for x in rows)
        cohort_wc = {x["cohort"]:max(x["revenue"]*s["working_capital_fraction"],x["operational_beds"]*0.035) for x in rows}
        wc_target = sum(cohort_wc[x["cohort"]]*x["owner_fraction"] for x in rows)
        # Buying a minority stake transfers its already-funded working capital.
        # The put price pays for that claim. Do not fund the same stock twice.
        ownership_wc_transfer = sum(prior_cohort_working_capital.get(x["cohort"],0)*(x["owner_fraction"]-prior_cohort_ownership.get(x["cohort"],x["owner_fraction"])) for x in rows)
        wc_change = wc_target-owner_wc-ownership_wc_transfer
        owner_wc = wc_target
        prior_cohort_working_capital = cohort_wc
        prior_cohort_ownership = {x["cohort"]:x["owner_fraction"] for x in rows}
        growth_group = sum(x["cash_schedule"].get(year,0) for x in projects)
        growth_owner = sum(x["cash_schedule"].get(year,0)*x["owner_fraction"] for x in projects)
        maintenance_owner = total("owner_maintenance_capex")
        if tweaks.get("parent_funds_all_minorities"):
            growth_owner,maintenance_owner=growth_group,total("maintenance_capex")
        owner_depreciation=total("owner_depreciation")
        put_payment = r["put_liability_proxy"]*s["put_payment_multiple"] if year==c["put_settlement_year"] else 0
        contingent_acquisition_payment = 1.33 if year==1 else 0.0
        tax_rate = s["tax_early"] if year<=3 else s["tax_late"]
        interest_gross = debt*s["debt_interest_rate"]
        interest_tax_shield = min(interest_gross*tax_rate,max(owner_nopat,0)*tax_rate)
        interest_after_tax = interest_gross-interest_tax_shield
        reserve = owner_revenue*c["cash_reserve_owner_revenue_fraction"]
        cash_interest = max(cash-reserve,0)*c["cash_investment_yield_before_tax"]*(1-tax_rate)
        shares_begin = shares
        exercise_cash = 0.0
        if year==1:
            shares += r["stock_units_2023_remaining_upper_bound"]
            exercise_cash = r["stock_units_2023_remaining_upper_bound"]*10/RUPEES_PER_CRORE
        else:
            shares *= (1+c["future_dilution_per_year"])
        owner_operating_cash = owner_nopat + owner_depreciation - wc_change
        cash_before_financing = cash+owner_operating_cash+cash_interest-interest_after_tax-maintenance_owner-growth_owner-put_payment-contingent_acquisition_payment+exercise_cash
        debt_capacity=max(0,owner_ebitda*s["debt_capacity_ebitda"])
        need=max(reserve-cash_before_financing,0)
        borrowed=min(need,max(debt_capacity-debt,0))
        debt+=borrowed
        after_debt=cash_before_financing+borrowed
        equity_raised=0.0
        issue_price=None
        if after_debt<reserve:
            equity_needed=(reserve-after_debt)/(1-c["equity_issuance_cost_fraction"])
            equity_raised=min(equity_needed,max(max_rescue_equity-cumulative_equity,0))
            indicative_value=max(owner_nopat,0)*c["equity_issue_operating_multiple"]+max(after_debt,0)-debt
            issue_price=max(10.0,min(r["price"],max(indicative_value,0)*RUPEES_PER_CRORE/shares*(1-c["equity_issue_discount"])))
            if equity_raised>0:
                shares+=equity_raised*RUPEES_PER_CRORE/issue_price
                cumulative_equity+=equity_raised
        equity_issuance_cost=equity_raised*c["equity_issuance_cost_fraction"]
        pre_distribution=after_debt+equity_raised-equity_issuance_cost
        unfinanced_requirement=max(-pre_distribution,0)
        funding_failed=unfinanced_requirement>1e-8
        if funding_failed:
            failure_year=year
        repay=min(debt,max(pre_distribution-reserve,0))
        debt-=repay
        available=pre_distribution-repay
        dividend=min(max(owner_nopat-interest_after_tax,0)*c["dividend_payout_fraction"],max(available-reserve,0))
        cash_end=available-dividend
        if funding_failed:
            cash_end=0.0
            dividend=0.0
        cumulative_dividend+=dividend
        cumulative_growth+=growth_owner
        group_op=total("operational_beds")
        occupied_beds=sum(x["operational_beds"]*x["occupancy"] for x in rows)
        put_remaining = r["put_liability_proxy"]*(1+(s["put_payment_multiple"]-1)*year/c["put_settlement_year"]) if year<c["put_settlement_year"] else 0.0
        row={"scenario":scenario,"year":year,"anniversary":f"{2026+year}-11-30",
             "capacity_ex_managed":total("capacity"),"operational_beds":group_op,
             "occupied_beds":occupied_beds,"occupancy":occupied_beds/group_op if group_op else 0,
             "group_revenue":total("revenue"),"owner_revenue":owner_revenue,
             "group_doctor_cost":total("doctor_cost"),"cash_rent":total("cash_rent"),
             "preopening_cost":total("preopening_cost"),"quality_reinvestment":total("quality_reinvestment"),
             "group_after_rent_ebitda":total("after_rent_ebitda"),"owner_after_rent_ebitda":owner_ebitda,
             "group_margin":total("after_rent_ebitda")/total("revenue") if total("revenue") else 0,
             "owner_nonlease_depreciation":owner_depreciation,"owner_operating_earnings":owner_nopat,
             "owner_operating_cash":owner_operating_cash,"owner_working_capital":owner_wc,
             "owner_working_capital_change":wc_change,"working_capital_acquired_with_put":ownership_wc_transfer,"cash_operating_tax_group":total("cash_operating_tax"),
             "group_maintenance_capex":total("maintenance_capex"),"owner_maintenance_capex":maintenance_owner,
             "group_growth_capex":growth_group,"owner_growth_capex":growth_owner,
             "minority_growth_capital":growth_group-growth_owner,"put_buyout_cash":put_payment,
             "contingent_acquisition_cash":contingent_acquisition_payment,
             "cash_begin":cash,"cash_interest_after_tax":cash_interest,
             "debt_interest_before_tax":interest_gross,"debt_interest_tax_shield":interest_tax_shield,
             "debt_interest_after_tax":interest_after_tax,"stock_unit_exercise_cash":exercise_cash,
             "cash_before_financing":cash_before_financing,"debt_borrowed":borrowed,"debt_repaid":repay,
             "financial_debt":debt,"equity_raised":equity_raised,"equity_issue_price":issue_price,
             "equity_issuance_cost":equity_issuance_cost,
             "dividends":dividend,"dividend_per_share":dividend*RUPEES_PER_CRORE/shares,
             "shares_begin":shares_begin,"shares":shares,"cash_end":cash_end,
             "minimum_operating_cash":reserve,"surplus_cash":max(cash_end-reserve,0),
             "put_liability_remaining_proxy":put_remaining,
             "cumulative_equity_raised":cumulative_equity,"cumulative_dividends":cumulative_dividend,
             "cumulative_owner_growth_capex":cumulative_growth,"funding_failed":funding_failed,
             "unfinanced_requirement":unfinanced_requirement,
             "reserve_shortfall":max(reserve-cash_end,0),"reserve_breached":cash_end+1e-8<reserve}
        # Cash movement must reconcile even when unavailable rescue funding causes failure.
        check=cash+owner_operating_cash+cash_interest-interest_after_tax-maintenance_owner-growth_owner-put_payment-contingent_acquisition_payment+exercise_cash+borrowed+equity_raised-equity_issuance_cost-repay-dividend+unfinanced_requirement
        assert abs(check-cash_end)<1e-6,(scenario,year,check,cash_end)
        assert debt>=-1e-8 and shares>=shares_begin and cash_end>=-1e-8
        annual.append(row)
        cash=cash_end
    return {"scenario":scenario,"assumptions":s,"calibration":{k:v for k,v in p.items() if k!="cohorts"},
            "baseline_owner_operating_earnings":base_owner_nopat,"baseline_owner_revenue":base_owner_revenue,
            "starting_operating_multiple":starting_operating_multiple,
            "projects":projects,"annual":annual,"cohorts":all_cohorts,
            "funding_failure_year":failure_year,"maximum_rescue_equity_assumed":max_rescue_equity}


def irr(cashflows: list[float]) -> float | None:
    if not any(x>0 for x in cashflows[1:]):
        return -1.0
    def npv(rate: float)->float:
        return sum(v/(1+rate)**i for i,v in enumerate(cashflows))
    lo,hi=-0.999,2.0
    while npv(hi)>0 and hi<1e5:
        hi*=2
    if npv(lo)*npv(hi)>0:
        return None
    for _ in range(120):
        mid=(lo+hi)/2
        if npv(mid)>0:lo=mid
        else:hi=mid
    return (lo+hi)/2


def value(a: dict, model: dict, horizon: int, multiple: float | None=None, entry_price:float|None=None) -> dict:
    row=model["annual"][horizon-1]
    s=model["assumptions"]
    multiple=multiple if multiple is not None else s[f"terminal_multiple_{horizon}"]
    terminal=0.0 if row["funding_failed"] else max(0,row["owner_operating_earnings"]*multiple+row["surplus_cash"]-row["financial_debt"]-row["put_liability_remaining_proxy"])
    terminal_price=terminal*RUPEES_PER_CRORE/row["shares"]
    dividends=[x["dividend_per_share"] for x in model["annual"][:horizon]]
    flows=[-(entry_price if entry_price is not None else a["reference"]["price"])]+dividends
    flows[-1]+=terminal_price
    entry_values={str(int(r*100)):sum(d/(1+r)**t for t,d in enumerate(dividends,1))+terminal_price/(1+r)**horizon for r in a["common"]["entry_return_sensitivities"]}
    return {"scenario":model["scenario"],"horizon":horizon,"terminal_multiple":multiple,
            "revenue":row["group_revenue"],"revenue_cagr_from_h1_annualized":(row["group_revenue"]/(2*a["reference"]["h1_revenue"]))**(1/horizon)-1 if row["group_revenue"] else -1,
            "capacity_ex_managed":row["capacity_ex_managed"],"operational_beds":row["operational_beds"],"occupancy":row["occupancy"],
            "after_rent_ebitda":row["group_after_rent_ebitda"],"after_rent_margin":row["group_margin"],
            "owner_operating_earnings":row["owner_operating_earnings"],"owner_growth_capex_to_date":row["cumulative_owner_growth_capex"],
            "maintenance_capex_to_date":sum(x["owner_maintenance_capex"] for x in model["annual"][:horizon]),
            "debt":row["financial_debt"],"cash":row["cash_end"],"surplus_cash":row["surplus_cash"],
            "rescue_equity_to_date":row["cumulative_equity_raised"],"shares":row["shares"],
            "terminal_equity_value":terminal,"terminal_price":terminal_price,
            "cumulative_dividend_per_original_share":sum(dividends),"total_value_per_original_share":terminal_price+sum(dividends),
            "undiscounted_original_capital_recovery_fraction":(terminal_price+sum(dividends))/a["reference"]["price"],
            "reserve_breach_year":next((x["year"] for x in model["annual"][:horizon] if x.get("reserve_breached")),None),
            "cash_exhaustion_year":model["funding_failure_year"] if model["funding_failure_year"] and model["funding_failure_year"]<=horizon else None,
            "terminal_reserve_shortfall":row["reserve_shortfall"],
            "annualized_shareholder_return":irr(flows),"entry_values_by_return_percent":entry_values,
            "funding_failed":row["funding_failed"]}


def solve_growth(a:dict,scenario:str,horizon:int,target_return:float)->dict:
    """Required constant ARPOB growth, fixed scenario beds/occupancy/costs/multiple."""
    lo,hi=-0.02,0.25
    def evaluate(g):
        m=simulate(a,scenario,tweaks={"arpob_growth":g})
        v=value(a,m,horizon)
        return v["annualized_shareholder_return"],m,v
    low,*_=evaluate(lo)
    high,*_=evaluate(hi)
    if low is None or high is None or not low<=target_return<=high:
        return {"scenario":scenario,"horizon":horizon,"target_return":target_return,"metric":"required_constant_arpob_growth","bracketed":False,"low_return":low,"high_return":high}
    for _ in range(65):
        mid=(lo+hi)/2
        achieved,_,_=evaluate(mid)
        if achieved<target_return:lo=mid
        else:hi=mid
    growth=(lo+hi)/2
    achieved,m,v=evaluate(growth)
    assert abs(achieved-target_return)<1e-9
    return {"scenario":scenario,"horizon":horizon,"target_return":target_return,"metric":"required_constant_arpob_growth","bracketed":True,
            "required_value":growth,"achieved_return":achieved,"terminal_revenue":v["revenue"],"terminal_owner_operating_earnings":v["owner_operating_earnings"],
            "occupancy":v["occupancy"],"terminal_multiple":v["terminal_multiple"],"interpretation":"Constant ARPOB/mix growth required with every other scenario input unchanged, including funded bed additions. Not pure tariff inflation or a forecast."}


def solve_occupancy(a:dict,scenario:str,horizon:int,target_return:float)->dict:
    lo,hi=-0.10,0.25
    def evaluate(shift):
        m=simulate(a,scenario,tweaks={"occupancy_shift":shift})
        return value(a,m,horizon)
    low,high=evaluate(lo),evaluate(hi)
    result={"scenario":scenario,"horizon":horizon,"target_return":target_return,"metric":"required_occupancy_shift_all_open_cohorts"}
    if not low["annualized_shareholder_return"]<=target_return<=high["annualized_shareholder_return"]:
        result.update(bracketed=False)
        return result
    for _ in range(65):
        mid=(lo+hi)/2
        if evaluate(mid)["annualized_shareholder_return"]<target_return:lo=mid
        else:hi=mid
    shift=(lo+hi)/2
    v=evaluate(shift)
    shifted_model=simulate(a,scenario,tweaks={"occupancy_shift":shift})
    terminal_cohorts=[x for x in shifted_model["cohorts"] if x["year"]==horizon and x["operational_beds"]>0]
    maximum_cohort_occupancy=max(x["occupancy"] for x in terminal_cohorts)
    assert abs(v["annualized_shareholder_return"]-target_return)<1e-9
    result.update(bracketed=True,required_value=shift,terminal_group_occupancy=v["occupancy"],
                  achieved_return=v["annualized_shareholder_return"],terminal_revenue=v["revenue"],
                  terminal_multiple=v["terminal_multiple"],
                  maximum_terminal_cohort_occupancy=maximum_cohort_occupancy,
                  any_terminal_cohort_above_60_percent=maximum_cohort_occupancy>0.60,
                  exceeds_management_60_percent_ceiling=v["occupancy"]>0.60,
                  interpretation="Diagnostic uniform percentage-point shift at every operating year. Values above60% challenge the issuer's system occupancy ceiling. No additional beds, capex or ARPOB growth are created.")
    return result


def write_csv(path:Path, rows:list[dict])->None:
    if not rows:return
    fields=list(dict.fromkeys(k for row in rows for k in row))
    with path.open("w",newline="")as f:
        writer=csv.DictWriter(f,fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k:json.dumps(v,sort_keys=True) if isinstance(v,(dict,list)) else v for k,v in row.items()})


def main()->None:
    a=json.loads((ROOT/"assumptions.json").read_text())
    p=prepare(a)
    assert abs(p["base_revenue"]-2036.016)<1e-8
    assert abs(sum(x["base_revenue"]*x["calibrated_margin"] for x in p["cohorts"])-501.3)<1e-8
    assert abs(sum(x["cwip_credit"] for x in a["projects"])-102.91)<1e-8
    assert sum(x["capacity"] for x in a["projects"])==1190
    models={name:simulate(a,name) for name in a["scenarios"]}
    summaries=[value(a,m,h) for m in models.values() for h in [5,10]]
    sensitivities=[]
    for name,m in models.items():
        for h in [5,10]:
            for multiple in a["common"]["exit_multiple_sensitivities"]+[m["starting_operating_multiple"]]:
                v=value(a,m,h,multiple=multiple)
                sensitivities.append({"scenario":name,"horizon":h,"test":"constant_starting_multiple" if multiple==m["starting_operating_multiple"] else "exit_multiple","assumption":multiple,
                                      "terminal_price":v["terminal_price"],"shareholder_return":v["annualized_shareholder_return"]})
    cases={
        "strict_parent_liquidity":{"opening_cash":311.347},
        "all_headline_group_liquidity_upper_bound":{"opening_cash":542.8},
        "maintenance_6_percent":{"maintenance_fraction":0.06},
        "growth_capex_plus_30_percent":{"project_capex_multiplier":1.30},
        "put_paid_at_3x_book":{"put_payment_multiple":3.0},
        "parent_funds_all_minorities":{"parent_funds_all_minorities":True},
        "authorized_fresh_share_envelope":{"extra_starting_shares":max(a["reference"]["esop_2025_authorized"]-a["reference"]["treasury_shares"]-a["reference"]["esop_2025_delivered_h1"],0)},
        "arpob_4_percent":{"arpob_growth":0.04},
        "occupancy_minus_5pp":{"occupancy_shift":-0.05}
        ,"no_incremental_future_award_dilution":{"future_dilution_per_year":0.0}
    }
    for test,tweaks in cases.items():
        m=simulate(a,"working",tweaks=tweaks)
        for h in [5,10]:
            v=value(a,m,h)
            sensitivities.append({"scenario":"working","horizon":h,"test":test,"assumption":tweaks,"terminal_price":v["terminal_price"],"shareholder_return":v["annualized_shareholder_return"],"rescue_equity":v["rescue_equity_to_date"]})
    reverse=[]
    for v in summaries:
        for rate,price in v["entry_values_by_return_percent"].items():
            reverse.append({"scenario":v["scenario"],"horizon":v["horizon"],"return_percent":int(rate),"entry_price":price})
    implied=[solve_growth(a,"working",h,ret) for h in [5,10] for ret in [0,0.08,0.12]]
    implied += [solve_occupancy(a,"working",h,ret) for h in [5,10] for ret in [0.08,0.12]]
    results={"as_of":a["as_of"],"model_version":a["model_version"],"python_version":platform.python_version(),
             "price":a["reference"]["price"],"issued_market_cap":a["reference"]["price"]*a["reference"]["issued_shares"]/RUPEES_PER_CRORE,
             "ltm_reported_owner_pe":a["reference"]["price"]*a["reference"]["issued_shares"]/RUPEES_PER_CRORE/a["reference"]["ltm_owner_pat"],
             "calibration":p,"summaries":summaries,"models":models,"sensitivities":sensitivities,"reverse_entries":reverse,"price_implied":implied,
             "validation":{"cash_identities":"passed for every active annual path","cwip_credit_once":102.91,"named_additions_ex_managed":1190,
                           "lease_double_deduction":"none: after-rent operating economics, no lease-liability EV deduction",
                           "rescue_equity_cap":300,"reverse_solvers":"brackets and achieved-return residual asserted",
                           "limitations":"Cohort/cost allocations and non-Mumbai current project budgets are assumptions. No probabilities, no terminal franchise value after funding failure. All headline group liquidity sensitivity knowingly includes minority/restricted cash and is only an upper bound."}}
    (ROOT/"results.json").write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
    write_csv(ROOT/"summary.csv",summaries)
    write_csv(ROOT/"annual_paths.csv",[r for m in models.values()for r in m["annual"]])
    write_csv(ROOT/"cohort_paths.csv",[{"scenario":name,**r}for name,m in models.items()for r in m["cohorts"]])
    write_csv(ROOT/"sensitivities.csv",sensitivities)
    write_csv(ROOT/"reverse_entries.csv",reverse)
    write_csv(ROOT/"price_implied.csv",implied)
    for v in summaries:
        print(f"{v['scenario']:13} Y{v['horizon']:2} revenue {v['revenue']:8.1f} owner earn {v['owner_operating_earnings']:7.1f} debt {v['debt']:6.1f} cash {v['cash']:7.1f} equity {v['rescue_equity_to_date']:6.1f} terminal {v['terminal_price']:8.2f} IRR {v['annualized_shareholder_return']:7.2%}")


if __name__=="__main__":
    main()
