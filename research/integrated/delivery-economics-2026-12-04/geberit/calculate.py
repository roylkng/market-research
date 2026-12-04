#!/usr/bin/env python3
"""Conditional Geberit owner-cash model. Python 3.12 stdlib only.

Usage: python calculate.py [--inputs PATH] [--output-dir DIRECTORY]
No network, external data, probabilities, portfolio weights or capital actions.
Amounts are CHF million. Year-end cash is distributed only after all modeled
investment, claims, maturity payments and next-year principal reserves are funded.
"""

import argparse
import copy
import csv
import hashlib
import json
from pathlib import Path
import sys


def irr(flows):
    """Unique IRR for one initial outlay followed by nonnegative receipts."""
    if not flows or flows[0] >= 0 or any(x < -1e-9 for x in flows[1:]):
        raise ValueError("IRR needs one negative initial flow and positive receipts")
    if sum(flows[1:]) <= 0:
        return -1.0
    lo, hi = -0.999, 1.0
    def npv(rate):
        return sum(x / (1.0 + rate) ** i for i, x in enumerate(flows))
    while npv(hi) > 0:
        hi = 2.0 * hi + 1.0
    for _ in range(180):
        mid = (lo + hi) / 2.0
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def opening(d):
    o = d["opening_assumptions"]
    r = d["reported"]
    net = (r["nine_months2026"]["net_debt_including_leases"]
           - o["lease_liability_estimate_chf_m"]
           + r["post_september_programme_to_december1"]["transaction_consideration_chf_m"]
           + o["unobserved_q4_net_debt_change_chf_m"])
    cash = o["synthetic_cash_chf_m"]
    gross = net + cash
    bonds = copy.deepcopy(o["bond_schedule"])
    other = gross - sum(x["principal"] for x in bonds)
    if other < -1e-8:
        raise ValueError("Synthetic gross debt cannot be less than known bond principal")
    return {"net_financial_debt": net, "gross_financial_debt": gross,
            "cash": cash, "other_financial_debt": other, "bonds": bonds}


def terminal_cash(d, sc, sales):
    """Next-year unlevered cash at explicit perpetual growth, fully reinvested."""
    c = d["common_assumptions"]
    o = d["opening_assumptions"]
    growth = sc["terminal_growth"]
    next_sales = sales * (1.0 + growth)
    added = next_sales - sales
    margin = sc["ebitda_margins"][-1]
    ebitda = next_sales * margin
    leases = next_sales * c["cash_lease_rate"]
    nonlease_da = next_sales * c["nonlease_da_rate"]
    ebit = ebitda - leases - nonlease_da
    maintenance = next_sales * sc["maintenance_rate"]
    if sc["maintenance_floor_base_sales"]:
        maintenance = max(maintenance, o["base_sales_chf_m"] * sc["maintenance_rate"])
    growth_capex = added * sc["growth_capex_per_added_sales"]
    nwc = added * c["nwc_rate"]
    cash_reserve = added * c["operating_cash_reserve_rate"]
    financing_admin = o["other_financing_cost_annual_chf_m"]
    tax = max(0.0, ebit - financing_admin) * c["tax_rate"]
    cash = ebitda - leases - tax - maintenance - growth_capex - nwc - cash_reserve - financing_admin
    return {"next_year_sales": next_sales, "ebitda": ebitda, "cash_leases": leases,
            "nonlease_da_for_tax": nonlease_da, "ebit": ebit, "tax": tax,
            "maintenance": maintenance, "growth_capex": growth_capex,
            "nwc_investment": nwc, "operating_cash_investment": cash_reserve,
            "other_financing_admin": financing_admin, "funded_unlevered_cash": cash}


def retained_multiple(d):
    o = opening(d)
    a = d["opening_assumptions"]
    c = d["common_assumptions"]
    norm = terminal_cash(d, d["scenarios"]["working"], a["base_sales_chf_m"])
    equity = d["price"]["value"] * a["model_diluted_shares_m"]
    op_cash = a["base_sales_chf_m"] * c["operating_cash_reserve_rate"]
    enterprise = (equity + o["net_financial_debt"] + op_cash
                  + a["legacy_pension_claim_chf_m"] + a["legacy_closure_cash_chf_m"])
    return {"equity_value_proxy": equity, "cash_needed_for_operations": op_cash,
            "enterprise_value_proxy": enterprise, "normalized_cash": norm,
            "multiple": enterprise / norm["funded_unlevered_cash"]}


def run_path(d, scenario, current_multiple, cash_call=0.0):
    a, c = d["opening_assumptions"], d["common_assumptions"]
    sc = d["scenarios"][scenario]
    op = opening(d)
    bonds = op["bonds"]
    other = op["other_financial_debt"]
    shares = a["model_diluted_shares_m"]
    cash = op["cash"]
    sales = a["base_sales_chf_m"]
    nwc = a["initial_nwc_chf_m"]
    pension = a["legacy_pension_claim_chf_m"]
    rows = []
    for i in range(c["years"]):
        year = c["first_year"] + i
        opening_cash = cash
        opening_sales = sales
        opening_debt = other + sum(x["principal"] for x in bonds)
        sales *= 1.0 + sc["growth"][i]
        ebitda = sales * sc["ebitda_margins"][i]
        leases = sales * c["cash_lease_rate"]
        nonlease_da = sales * c["nonlease_da_rate"]
        ebit = ebitda - leases - nonlease_da
        interest = sum(x["principal"] * x["coupon"] for x in bonds) + other * a["other_debt_rate"]
        fees = a["other_financing_cost_annual_chf_m"]
        taxes = max(0.0, ebit - interest - fees) * c["tax_rate"]
        maintenance = sales * sc["maintenance_rate"]
        if sc["maintenance_floor_base_sales"]:
            maintenance = max(maintenance, a["base_sales_chf_m"] * sc["maintenance_rate"])
        growth_capex = max(0.0, sales - opening_sales) * sc["growth_capex_per_added_sales"]
        strategic_capex = (max(0.0, c["strategic_gross_capex_floor_chf_m"] - maintenance - growth_capex)
                           if year <= c["strategic_floor_through_year"] else 0.0)
        next_nwc = max(nwc, sales * c["nwc_rate"])
        nwc_investment = next_nwc - nwc
        nwc = next_nwc
        legacy_pension_payment = min(pension, a["legacy_pension_claim_chf_m"] / c["years"])
        pension = max(0.0, pension - legacy_pension_payment)
        closure_payment = a["legacy_closure_cash_chf_m"] if i == 0 else 0.0
        unknown_call = cash_call if i == 0 else 0.0
        funded_operating_cash = (ebitda - leases - taxes - interest - fees
                                 - maintenance - growth_capex - strategic_capex - nwc_investment
                                 - legacy_pension_payment - closure_payment - unknown_call)
        principal = sum(x["principal"] for x in bonds if x["due_year"] == year)
        if a["other_debt_due_year"] == year:
            principal += other
            other = 0.0
        bonds = [x for x in bonds if x["due_year"] != year]
        closing_debt = other + sum(x["principal"] for x in bonds)
        op_reserve = sales * c["operating_cash_reserve_rate"]
        maturity_reserve = sum(x["principal"] for x in bonds if x["due_year"] == year + 1)
        if a["other_debt_due_year"] == year + 1:
            maturity_reserve += other
        maturity_reserve *= c["prefund_next_year_principal_fraction"]
        required_cash = op_reserve + maturity_reserve
        available = cash + funded_operating_cash - principal
        distribution = max(0.0, available - required_cash)
        cash = available - distribution
        funding_gap = max(0.0, required_cash - cash)
        assert abs(opening_cash + funded_operating_cash - principal - distribution - cash) < 1e-7
        assert abs(opening_debt - principal - closing_debt) < 1e-7
        rows.append({"scenario": scenario, "period": i+1, "year": year,
                     "opening_sales": opening_sales, "sales": sales,
                     "growth": sc["growth"][i], "ebitda_margin": sc["ebitda_margins"][i],
                     "ebitda": ebitda, "cash_leases": leases, "nonlease_da_for_tax": nonlease_da,
                     "ebit": ebit, "interest": interest, "other_financing_admin": fees,
                     "corporate_cash_tax": taxes, "maintenance_capex": maintenance,
                     "growth_capex": growth_capex, "nwc_investment": nwc_investment,
                     "strategic_capex_topup": strategic_capex,
                     "closing_nwc": nwc, "legacy_pension_payment": legacy_pension_payment,
                     "legacy_pension_remaining": pension, "closure_payment": closure_payment,
                     "illustrative_unanticipated_cash_call": unknown_call,
                     "funded_operating_cash_before_principal": funded_operating_cash,
                     "opening_cash": opening_cash, "opening_financial_debt": opening_debt,
                     "principal_paid": principal, "closing_financial_debt": closing_debt,
                     "operating_cash_required": op_reserve, "next_year_principal_reserved": maturity_reserve,
                     "required_closing_cash": required_cash, "closing_cash": cash,
                     "funding_gap": funding_gap, "distribution": distribution,
                     "distribution_per_share": distribution / shares})
    out = {"opening": op, "annual": rows, "funded_all_years": all(x["funding_gap"] < 1e-7 for x in rows), "horizons": {}}
    for horizon in (5,10):
        row = rows[horizon-1]
        term = terminal_cash(d, sc, row["sales"])
        primary_multiple = 1.0 / (sc["terminal_discount_rate"] - sc["terminal_growth"])
        cases = {}
        for name, mult in (("primary", primary_multiple), ("retained_current", current_multiple)):
            ev = term["funded_unlevered_cash"] * mult
            equity = ev - row["closing_financial_debt"] + row["closing_cash"] - row["operating_cash_required"] - row["legacy_pension_remaining"]
            exit_per_share = max(0.0,equity) / shares * (1.0-c["exit_cost"])
            flows = [-d["price"]["value"] * (1.0+c["entry_cost"])] + [x["distribution_per_share"] for x in rows[:horizon]]
            flows[-1] += exit_per_share
            funded = all(x["funding_gap"] < 1e-7 for x in rows[:horizon])
            cases[name] = {"terminal_forward_cash_multiple":mult,"terminal_enterprise_value":ev,
                           "terminal_equity_value":equity,"terminal_exit_per_share_after_cost":exit_per_share,
                           "cashflows_chf_per_share":flows,"funded_to_horizon":funded,
                           "irr_chf":irr(flows) if funded else None,
                           "terminal_share_of_undiscounted_receipts":exit_per_share/sum(flows[1:]),
                           "price_for_hurdle": {str(int(h*100)):sum(v/(1.0+h)**i for i,v in enumerate(flows) if i)/(1.0+c["entry_cost"]) for h in c["analytical_hurdles"]},
                           "fx_translation_irr":{str(fx):irr([flows[0]]+[v*(1.0+fx)**i for i,v in enumerate(flows[1:],1)]) if funded else None for fx in c["fx_translation_rates"]}}
        out["horizons"][str(horizon)] = {"terminal_cash_bridge":term,"conventions":cases,
          "cumulative_maintenance":sum(x["maintenance_capex"] for x in rows[:horizon]),
          "cumulative_growth_capex":sum(x["growth_capex"] for x in rows[:horizon]),
          "cumulative_strategic_capex_topup":sum(x["strategic_capex_topup"] for x in rows[:horizon]),
          "cumulative_distribution_per_share":sum(x["distribution_per_share"] for x in rows[:horizon]),
          "cumulative_principal_paid":sum(x["principal_paid"] for x in rows[:horizon]),
          "maximum_funding_gap":max(x["funding_gap"] for x in rows[:horizon])}
    return out


def cash_bridges(d):
    r = d["reported"]
    rows = {}
    keys = ("cfo","gross_cash_capex","lease_principal","interest_paid","other_financing_paid","asset_disposals","government_grants","income_tax_expense","income_taxes_paid")
    for period in ("fy2025","h12025","h12026"):
        rows[period] = {k:r[period][k] for k in keys}
    rows["ttm_to_june2026"] = {k:r["fy2025"][k]+r["h12026"][k]-r["h12025"][k] for k in keys}
    for row in rows.values():
        row["cash_after_gross_spend"] = row["cfo"]-sum(row[k] for k in ("gross_cash_capex","lease_principal","interest_paid","other_financing_paid"))
        row["issuer_fcf_reconciled"] = row["cash_after_gross_spend"]+row["asset_disposals"]+row["government_grants"]
    return rows


def compact_path(p):
    return {"funded_all_years":p["funded_all_years"],"maximum_funding_gap":max(x["funding_gap"] for x in p["annual"]),
            "horizons":{h:{"primary_irr":v["conventions"]["primary"]["irr_chf"],"retained_irr":v["conventions"]["retained_current"]["irr_chf"]} for h,v in p["horizons"].items()}}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--inputs",type=Path,default=Path(__file__).with_name("inputs.json"))
    ap.add_argument("--output-dir",type=Path,default=Path(__file__).parent)
    args=ap.parse_args()
    raw=args.inputs.read_bytes()
    d=json.loads(raw)
    calibration=retained_multiple(d)
    current=calibration["multiple"]
    paths={name:run_path(d,name,current) for name in d["scenarios"]}
    assert all(p["funded_all_years"] for p in paths.values()), "A core case is not funded"
    sensitivity={}
    for label,section,key,value in (
        ("q4_net_debt_lower_150m","opening_assumptions","unobserved_q4_net_debt_change_chf_m",-150.0),
        ("q4_net_debt_higher_150m","opening_assumptions","unobserved_q4_net_debt_change_chf_m",150.0),
        ("gross_split_cash_150m","opening_assumptions","synthetic_cash_chf_m",150.0),
        ("gross_split_cash_450m","opening_assumptions","synthetic_cash_chf_m",450.0),
        ("lease_liability_40m","opening_assumptions","lease_liability_estimate_chf_m",40.0),
        ("lease_liability_80m","opening_assumptions","lease_liability_estimate_chf_m",80.0),
        ("share_denominator_33m","opening_assumptions","model_diluted_shares_m",33.0),
        ("residual_debt_due_2027","opening_assumptions","other_debt_due_year",2027),
        ("nwc_16_percent","common_assumptions","nwc_rate",0.16)):
        variant=copy.deepcopy(d)
        variant[section][key]=value
        sensitivity[label]=compact_path(run_path(variant,"working",current))
    for claim in (100.0,300.0):
        sensitivity[f"illustrative_cash_call_{int(claim)}m"]=compact_path(run_path(d,"working",current,cash_call=claim))
    maturity_risk={}
    variant=copy.deepcopy(d)
    variant["opening_assumptions"]["other_debt_due_year"]=2027
    for name in d["scenarios"]:
        path=run_path(variant,name,current)
        maturity_risk[name]=compact_path(path)
        maturity_risk[name]["funding_shortfalls"]=[
            {"year":row["year"],"gap_to_required_cash":row["funding_gap"],
             "cash_remaining":row["closing_cash"],"required_closing_cash":row["required_closing_cash"],
             "principal_paid":row["principal_paid"]}
            for row in path["annual"] if row["funding_gap"]>1e-7]
    variant=copy.deepcopy(d)
    sc=variant["scenarios"]["working"]
    sc["ebitda_margins"]=[x-0.02 for x in sc["ebitda_margins"]]
    sc["maintenance_rate"]+=0.0075
    sc["growth_capex_per_added_sales"]+=0.25
    sc["terminal_discount_rate"]+=0.01
    sc["terminal_growth"]-=0.005
    sensitivity["joint_lower_margin_costlier_capital_and_terminal"]=compact_path(run_path(variant,"working",current))
    reverse={}
    reverse_limits={}
    for h in (5,10):
        reverse[str(h)]={}
        for hurdle in d["common_assumptions"]["analytical_hurdles"]:
            def growth_irr(growth):
                variant=copy.deepcopy(d)
                variant["scenarios"]["working"]["growth"]=[growth]*10
                path=run_path(variant,"working",current)
                return path["horizons"][str(h)]["conventions"]["primary"]["irr_chf"]
            # A high-growth endpoint may fail funding even though a lower
            # funded growth rate reaches the hurdle. Search the feasible domain.
            grid=[(i/1000.0,growth_irr(i/1000.0)) for i in range(251)]
            funded=[(g,value) for g,value in grid if value is not None]
            reverse_limits[str(h)]={"searched_growth_range":[0.0,0.25],
                "grid_step":0.001,"maximum_funded_grid_growth":max(g for g,_ in funded),
                "maximum_funded_grid_irr":max(value for _,value in funded)}
            candidates=[(g,value) for g,value in funded if value>=hurdle]
            if not candidates:
                reverse[str(h)][str(int(hurdle*100))]=None
                continue
            high=candidates[0][0]
            low=max(0.0,high-0.001)
            for _ in range(70):
                mid=(low+high)/2
                value=growth_irr(mid)
                if value is not None and value<hurdle:
                    low=mid
                else:
                    high=mid
            reverse[str(h)][str(int(hurdle*100))]=(low+high)/2
    result={"status":"CONDITIONAL_RESEARCH_MODEL_NOT_FORECAST_OR_CAPITAL_AUTHORITY",
      "model_version":d["model_version"],"inputs_sha256":hashlib.sha256(raw).hexdigest(),
      "calculator_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
      "python_version":sys.version.split()[0],"units":d["units"],"price":d["price"],
      "cash_bridges":cash_bridges(d),"opening":opening(d),"retained_current_calibration":calibration,
      "scenarios":paths,"sensitivity":sensitivity,"reverse_constant_chf_sales_growth_for_hurdle":reverse,
      "reverse_search_domain":reverse_limits,
      "early_residual_debt_maturity_all_scenarios":maturity_risk,
      "funding_gate":{"status":"OPEN_CONDITIONAL_ON_CURRENT_BALANCE_AND_MATURITIES",
        "disclosed_facility_chf_m":500.0,"disclosed_facility_expiry":"2030-11",
        "unused_capacity_observation_date":"2025-12-31","current_available_capacity":None,
        "source":"G01 consolidated note 14, read with G02 balance sheet and G03 net debt",
        "limits":"Residual debt is synthetic. Facility expiry is a modeling proxy, not proof of residual-debt maturity. Early-2027 acceleration fails the adverse required-cash reserve. Old undrawn facility capacity is not credited as new borrowing or verified current liquidity."},
      "limitations":["Opening balance is synthetic, not a verified December balance sheet.","Annual funding does not prove intra-year liquidity or credit availability. Funding gate stays open because residual-debt identity and maturity are unverified.","No quantified competition-law remedy is included. Review gate remains open.","Terminal discount and growth assumptions compound the operating scenarios.","Reverse-growth calculations are dependent sensitivities, not additional evidence or probabilities.","Personal tax excluded, transaction costs are analytical assumptions."]}
    args.output_dir.mkdir(parents=True,exist_ok=True)
    (args.output_dir/"results.json").write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
    all_rows=[r for p in paths.values() for r in p["annual"]]
    with (args.output_dir/"annual-cash-paths.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(all_rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(all_rows)
    print(json.dumps({"python":sys.version.split()[0],"retained_multiple":current,
       "scenarios":{name:compact_path(path) for name,path in paths.items()},"reverse":reverse},indent=2))


if __name__=="__main__":
    main()
