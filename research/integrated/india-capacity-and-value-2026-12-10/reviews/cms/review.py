"""Independent CMS reconstruction. Does not import or run the author calculator.

Optional original-byte checks are available for this session's custody audit.
The reproducible numerical output does not imply that a later replay re-opened
the financial pages or independently adjudicated the operating assumptions.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import math
from pathlib import Path
import re
import sys


def present_value(flows, rate):
    return math.fsum(amount * math.exp(-time * math.log1p(rate)) for time, amount in enumerate(flows))


def annual_return(flows):
    low, high = -0.9, 2.0
    assert present_value(flows, low) > 0 and present_value(flows, high) < 0
    for _ in range(180):
        middle = (low + high) / 2
        if present_value(flows, middle) > 0:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def forward_periods(data, parameters):
    facts, common = data["reported"], data["common"]
    initial_treasury = math.fsum((facts["cash_cr"], facts["current_investments_cr"], facts["noncurrent_investments_cr"]))
    reserve0 = parameters.get("operating_reserve", common["opening_operating_reserve_cr"])
    opening_surplus = initial_treasury - reserve0 - parameters.get("opening_risk_reserve", 0.0)
    rows = []
    cash_changes = []
    for year in range(1, 11):
        early, late = min(year - 1, 4), max(year - 5, 0)
        sales = parameters["revenue_y1"] * (1+parameters["growth_years2to5"])**early * (1+parameters["growth_years6to10"])**late
        investment = parameters["capex_y1"] * (1+parameters["capex_growth_early"])**early * (1+parameters["capex_growth_late"])**late
        if year == 1:
            investment = parameters.get("year1_only_capex", investment)
        if year == 6:
            investment += parameters.get("extra_refresh_year6", 0.0)
        margin = parameters["cash_margin"] + (parameters.get("margin_reset_year6",0.0) if year >= 6 else 0.0)
        operating_profit = sales * margin
        lease_cash = parameters["lease_y1"] * (1+common["lease_growth"])**(year-1)
        depreciation = parameters.get("tax_depreciation_y1",common["cash_tax_depreciation_y1_cr"]) * (1+common["tax_depreciation_growth"])**(year-1)
        tax = max(0.0, operating_profit - lease_cash - depreciation) * common["tax_rate"]
        working_cash = parameters["wc_y1"] if year == 1 else (sales - rows[-1]["revenue"]) * parameters["incremental_wc_ratio"]
        working_cash += parameters.get("extra_annual_wc",0.0)
        reserve_rate = parameters.get("reserve_growth", common["reserve_growth"])
        reserve = reserve0 * (1+reserve_rate)**(year-1)
        reserve_increment = reserve - (rows[-1]["operating_cash_reserve"] if year > 1 else reserve0)
        owner = math.fsum((operating_profit,-lease_cash,-tax,-investment,-working_cash,-reserve_increment))
        intended = parameters["dividend_y1"] * (1+parameters["dividend_growth"])**(year-1)
        prior_surplus = opening_surplus + math.fsum(cash_changes)
        actual_dividend = max(0.0,min(intended,prior_surplus + owner))
        cash_changes.append(owner - actual_dividend)
        surplus = opening_surplus + math.fsum(cash_changes)
        shares = facts["issued_shares"] / 1e7 * (1+parameters["dilution"])**year
        rows.append(dict(year=year,revenue=sales,cash_margin=margin,cash_ebitda=operating_profit,
                         full_leases_and_other_finance=lease_cash,cash_tax=tax,cash_capex=investment,
                         nonlease_tax_depreciation_proxy=depreciation,
                         incremental_operating_working_capital_including_customer_finance=working_cash,
                         incremental_cash_reserve=reserve_increment,owner_cash=owner,intended_dividend=intended,
                         dividend=actual_dividend,retained_surplus=surplus,operating_cash_reserve=reserve,
                         shares_crore=shares,dividend_per_share=actual_dividend/shares))
    return rows


def equity_value(data, parameters, rows, horizon, multiple, operating_basis=False):
    c = data["common"]
    final = rows[horizon-1]
    operating_metric = final["cash_ebitda"] - final["full_leases_and_other_finance"] if operating_basis else final["owner_cash"]
    terminal_business = max(0.0,operating_metric) * multiple
    terminal_cash = max(0.0,final["retained_surplus"]) * parameters.get("terminal_cash_realization",c["terminal_cash_realization"])
    gross_exit = (terminal_business+terminal_cash)/final["shares_crore"]
    flows = [-data["price"]["close"]*(1+c["entry_cost"])] + [row["dividend_per_share"] for row in rows[:horizon]]
    flows[-1] += gross_exit*(1-c["exit_cost"])
    return dict(irr=annual_return(flows),cash_flows=flows,gross_exit_price=gross_exit,
                terminal_operating_metric=operating_metric,terminal_business_value=terminal_business,
                terminal_surplus_cash_value=terminal_cash,
                all_intended_dividends_funded=all(abs(row["dividend"]-row["intended_dividend"])<1e-8 for row in rows[:horizon]),
                funded_without_new_external_capital=all(row["retained_surplus"] >= -1e-8 for row in rows[:horizon]))


def rbi_total(payload):
    assert "Value (in Rs'000)" in payload
    assert "The data is provisional" in payload
    candidates = re.findall(r"<tr\b[^>]*>(.*?)</tr>",payload,re.I|re.S)
    for row in candidates:
        cells = re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>",row,re.I|re.S)
        values = [" ".join(html.unescape(re.sub(r"<[^>]+>"," ",x)).split()) for x in cells]
        if values and values[0] == "Total":
            numbers = [int(x.replace(",","")) for x in values[1:] if re.fullmatch(r"[0-9,]+",x)]
            assert len(numbers) == 26, len(numbers)
            return dict(onsite_atms_crms=numbers[0],offsite_atms_crms=numbers[1],
                        debit_atm_cash_volume=numbers[22],debit_atm_cash_value_inr_thousand=numbers[23])
    raise AssertionError("RBI Total row missing")


def review(repo, config, check_originals=False):
    for relative, expected in config["author_file_sha256"].items():
        assert hashlib.sha256((repo/relative).read_bytes()).hexdigest() == expected, relative
    data = json.loads((repo/config["input_path"]).read_text())
    author = json.loads((repo/config["result_path"]).read_text())
    f,c = data["reported"],data["common"]
    errors=[]
    def close(actual,expected,label,tolerance=1e-7):
        error=abs(actual-expected)
        errors.append((error,label))
        assert error < tolerance,(label,actual,expected,error)
    # Reconstruct the trailing cash/operating bridge from the independently
    # inspected original figures, respecting signed SBC and full lease cash.
    historical={}
    for period in ("fy26","h1fy26","h1fy27"):
        r=f[period]
        cash_operating=math.fsum((r["pbt_before_exceptional"],r["finance_cost"],r["depreciation"],-r["other_income"],r["sbc_cashflow_adjustment"]))
        full_finance=r["full_lease_cash"]+r["other_finance_cash"]
        historical[period]=dict(cash_operating=cash_operating,after_full_leases=cash_operating-full_finance,
                                selected_cash=math.fsum((r["cfo"],-r["cash_capex"],-full_finance,-r["net_customer_financing"])),
                                acquisitions=r["acquisition_cash"])
    trailing={key:historical["fy26"][key]-historical["h1fy26"][key]+historical["h1fy27"][key] for key in historical["fy26"]}
    close(trailing["selected_cash"],author["historical_cash_and_operating_bridge"]["ttm_sep2026"]["cash_after_selected_uses"],"trailing selected cash")
    close(trailing["after_full_leases"],author["historical_cash_and_operating_bridge"]["ttm_sep2026"]["cash_earnings_after_full_leases_and_other_finance"],"trailing operating denominator")
    treasury=math.fsum((f["cash_cr"],f["current_investments_cr"],f["noncurrent_investments_cr"]))
    market_cap=data["price"]["close"]*f["issued_shares"]/1e7
    operating_multiple=(market_cap-treasury+c["opening_operating_reserve_cr"])/trailing["after_full_leases"]
    close(operating_multiple,author["current_selected_ev_to_after_lease_cash_earnings"],"retained operating multiple")
    scenarios=dict(data["scenarios"])
    base=data["scenarios"]["working"]
    scenarios.update({
        "capex250_recurring":dict(base,capex_y1=250),
        "low_capex125_recurring_unverified":dict(base,capex_y1=125),
        "year1_capex125_then_normal_budget":dict(base,year1_only_capex=125),
        "year1_capex125_with55_fss_reserve":dict(base,year1_only_capex=125,opening_risk_reserve=55),
        "renewal_margin_reset2pp_and100_refresh_year6":dict(base,margin_reset_year6=-0.02,extra_refresh_year6=100),
        "joint_margin245_capex250_extra25finance_exit10":dict(base,cash_margin=0.245,capex_y1=250,extra_annual_wc=25,terminal_multiple=10),
        "cash_reserve_grows_with_late_sales4pct":dict(base,reserve_growth=0.04),
        "tax_depreciation150":dict(base,tax_depreciation_y1=150),
        "full_fss55_reserve":dict(base,opening_risk_reserve=55),
        "labour9244_reserve_if_fully_unpaid":dict(base,opening_risk_reserve=9.244),
        "terminal_surplus_cash75pct":dict(base,terminal_cash_realization=0.75),
    })
    reconstructed={}
    for name,params in scenarios.items():
        published=author["main_scenarios"].get(name) or author["challenges"][name]
        rows=forward_periods(data,params)
        for row,old in zip(rows,published["years"]):
            for key in row:
                close(row[key],old[key],f"{name}/year{row['year']}/{key}")
        valuations={}
        for horizon_text, old in published["values"].items():
            horizon=int(horizon_text)
            current=equity_value(data,params,rows,horizon,params["terminal_multiple"])
            for key in ("irr","gross_exit_price","terminal_operating_metric","terminal_business_value","terminal_surplus_cash_value"):
                close(current[key],old[key],f"{name}/{horizon}/{key}")
            assert current["funded_without_new_external_capital"] == old["funded_without_new_external_capital"]
            assert current["all_intended_dividends_funded"] == old["all_intended_dividends_funded"]
            for time,(flow,oldflow) in enumerate(zip(current["cash_flows"],old["cash_flows_per_share_after_dealing_costs"])):
                close(flow,oldflow,f"{name}/{horizon}/cash{time}")
            valuations[horizon_text]=current
        alternative={}
        if name in data["scenarios"]:
            for horizon in (5,10):
                current=equity_value(data,params,rows,horizon,operating_multiple,True)
                close(current["irr"],published["retained_operating_valuation"][str(horizon)]["irr"],f"{name}/{horizon}/retained valuation")
                alternative[str(horizon)]=current
        reconstructed[name]=dict(years=rows,values=valuations,retained_valuation=alternative)
    reverse={}
    # The reverse-capex answer has a closed form while all dividends are funded.
    # Capex changes do not alter the model's separate tax depreciation proxy.
    # Savings accumulate without interest and alter horizon owner cash too.
    for horizon in (5,10):
        row=reconstructed["working"]["years"][horizon-1]
        factors=[(1+base["capex_growth_early"])**min(year-1,4)*(1+base["capex_growth_late"])**max(year-5,0) for year in range(1,horizon+1)]
        reverse[str(horizon)]={}
        for rate in (0.08,0.10,0.12):
            slope=(math.fsum(factors)+base["terminal_multiple"]*factors[-1])/row["shares_crore"]*(1-c["exit_cost"])/(1+rate)**horizon
            npv_base=present_value(reconstructed["working"]["values"][str(horizon)]["cash_flows"],rate)
            allowance=base["capex_y1"]+npv_base/slope
            old=author["reverse_cash_budget"][str(horizon)][str(round(rate*100))]
            close(allowance,old["maximum_initial_cash_capex"],f"reverse capex {horizon}/{rate}")
            check_params=dict(base,capex_y1=allowance)
            check_rows=forward_periods(data,check_params)
            check=equity_value(data,check_params,check_rows,horizon,base["terminal_multiple"])
            assert check["funded_without_new_external_capital"] and check["all_intended_dividends_funded"]
            close(present_value(check["cash_flows"],rate),0.0,f"closed form residual{horizon}/{rate}")
            reverse[str(horizon)][str(round(rate*100))]=allowance
    share_bridge=f["march_shares"]-f["june_buyback_shares"]+f["net_esop_shares_in_bridge"]
    assert share_bridge == 160063415 == f["issued_shares"] == author["share_count_bridge"]
    old,new=f["rbi_oct2025"],f["rbi_oct2026"]
    rbi=dict(onsite_offsite_oct2025=old["onsite_atms_crms"]+old["offsite_atms_crms"],
             onsite_offsite_oct2026=new["onsite_atms_crms"]+new["offsite_atms_crms"],
             volume_change=new["debit_atm_cash_volume"]/old["debit_atm_cash_volume"]-1,
             value_change=new["debit_atm_cash_value_inr_thousand"]/old["debit_atm_cash_value_inr_thousand"]-1,
             value_oct2025_cr=old["debit_atm_cash_value_inr_thousand"]*1000/1e7,
             value_oct2026_cr=new["debit_atm_cash_value_inr_thousand"]*1000/1e7)
    close(rbi["volume_change"],author["rbi"]["debit_atm_cash_volume_yoy"],"RBI volume percent")
    close(rbi["value_change"],author["rbi"]["debit_atm_cash_value_yoy"],"RBI value percent")
    close(rbi["value_oct2026_cr"],author["rbi"]["oct2026_debit_atm_value_cr"],"RBI thousand to crore")
    if check_originals:
        for path,expected in config["original_file_sha256"].items():
            assert hashlib.sha256((repo/path).read_bytes()).hexdigest()==expected,path
        for period in ("oct2025","oct2026"):
            original=(repo/f"work/india-capacity-value/originals/cms/rbi_{period}.html").read_text()
            assert rbi_total(original)==f[f"rbi_{period}"]
    return dict(status="PASS",independence="Separate reviewer formulas and closed-form reverse-capex solve. Author calculator not imported or executed.",
                reviewed_author_inputs_sha256=config["author_file_sha256"][config["input_path"]],
                reviewed_author_output_sha256=config["author_file_sha256"][config["result_path"]],
                annual_paths_checked=len(reconstructed),annual_rows_checked=len(reconstructed)*10,
                numeric_comparisons=len(errors),maximum_absolute_numeric_difference=max(x[0] for x in errors),
                maximum_difference_field=max(errors)[1],
                selected_operating_multiple=operating_multiple,share_bridge=share_bridge,
                trailing_cash_bridge=trailing,rbi_units_and_comparison=rbi,
                reverse_capex_closed_form=reverse,reconstructed=reconstructed,
                unresolved_economic_assumptions=[
                    "Persistent125cr capex is not established by one fiscal year's guidance and may fail replacement needs.",
                    "Separate tax depreciation can exceed recurring capex. A sustainable long-run depreciation/capex link needs asset and tax evidence.",
                    "Working cash growth, renewal margins and capital intensity are unvalidated scenario assumptions.",
                    "Cash at par receives substantial terminal value. Treasury reinvestment and distribution are not known.",
                    "The current operating multiple excludes leases through full cash costs and is an analytical convention, not a conventional quoted EV/EBITDA.",
                    "RBI series is provisional bank/card activity, not CMS same-machine revenue or service calls.",
                ],
                source_review="Original financial cash pages and SBI capital page visually checked, June allotment and profit/balance text read, RBI header and totals inspected during the review. Later numerical replay alone does not repeat this manual source adjudication.",
                independent_market_trials=0,new_fdr_evidence=0)


if __name__=="__main__":
    assert sys.version_info[:3]==(3,12,14),sys.version
    parser=argparse.ArgumentParser()
    parser.add_argument("--repo-root",type=Path,default=Path(__file__).resolve().parents[5])
    parser.add_argument("--out-dir",type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument("--check-originals",action="store_true")
    args=parser.parse_args()
    cfg=json.loads(Path(__file__).with_name("input.json").read_text())
    outcome=review(args.repo_root,cfg,args.check_originals)
    args.out_dir.mkdir(parents=True,exist_ok=True)
    target=args.out_dir/"review-results.json"
    if target.exists():
        raise RuntimeError("Retain each execution separately, do not overwrite the review output")
    target.write_text(json.dumps(outcome,indent=2)+"\n")
    print(json.dumps({key:outcome[key] for key in ("status","annual_paths_checked","numeric_comparisons","maximum_absolute_numeric_difference")}))
