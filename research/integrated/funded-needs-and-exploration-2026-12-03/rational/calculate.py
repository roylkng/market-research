"""Reproduce a conditional Rational owner-cash model using only the adjacent JSON.

All cash is in EUR millions except per-share cash flows. No data retrieval,
security trading, portfolio changes, calibrated probabilities or test promotion.
"""
from copy import deepcopy
import csv
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


def irr(cashflows):
    def npv(rate):
        return sum(value / ((1 + rate) ** year) for year, value in enumerate(cashflows))
    lo, hi = -0.95, 1.0
    while npv(hi) > 0 and hi < 1024:
        hi *= 2
    if npv(lo) < 0 or npv(hi) > 0:
        return None
    for _ in range(180):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def historical(data):
    h = data["historical"]
    ttm = {key: h["fy2025"][key] + h["nine_months2026"][key] - h["nine_months2025"][key]
           for key in h["fy2025"]}
    rows = {key: deepcopy(h[key]) for key in ["fy2025", "nine_months2025", "nine_months2026"]}
    rows["ttm_september2026"] = ttm
    for row in rows.values():
        row["gross_capex_cash"] = row["cfo"] - row["gross_capex"]
        row["net_disposal_capex_cash"] = row["gross_capex_cash"] + row["disposal_proceeds"]
        row["selected_after_lease_and_interest_cash"] = row["gross_capex_cash"] - row["lease_principal"] - row["interest_paid"]
        row["including_interest_receipts"] = row["selected_after_lease_and_interest_cash"] + row["interest_received"]
    return rows


def cash_bridge(data):
    b = data["opening_cash_bridge"]
    gross = b["reported_cash"] + b["reported_current_other_financial_assets"]
    deductions = sum(b[key] for key in ["noncash_or_unverified_asset_haircut", "restricted_currency_reserve",
        "pension_reserve", "opening_net_tax_settlement_reserve", "remaining_2026_capex_reserve"])
    return gross - deductions


def terminal_cash(sales, margin, growth, nwc_ratio, common):
    next_sales = sales * (1 + growth)
    increment = next_sales - sales
    nopat = next_sales * margin * (1 - common["tax_rate"])
    da = next_sales * common["nonlease_da_sales_ratio"]
    maintenance = next_sales * common["maintenance_capex_sales_ratio"]
    fixed_growth = max(0.0, increment) * common["growth_fixed_capital_per_incremental_sales"]
    nwc_growth = increment * nwc_ratio
    reserve_growth = increment * common["minimum_cash_sales_ratio"]
    return {"next_sales": next_sales, "nopat": nopat, "nonlease_da": da,
        "maintenance_capex": maintenance, "growth_capex": fixed_growth,
        "nwc_growth": nwc_growth, "cash_reserve_growth": reserve_growth,
        "funded_owner_cash": nopat + da - maintenance - fixed_growth - nwc_growth - reserve_growth}


def current_multiple(data, h):
    c = data["common"]
    sales = h["ttm_september2026"]["sales"]
    w = data["scenarios"]["working"]
    base_cash = terminal_cash(sales, w["cash_lease_ebit_margin"][0], w["terminal_growth"], w["nwc_sales_ratio"][0], c)
    equity_value = data["reference_price"]["price"] * data["shares_million"]
    excess_cash = cash_bridge(data) - sales * c["minimum_cash_sales_ratio"]
    operating_value = equity_value - excess_cash
    return {"equity_value": equity_value, "opening_analytical_cash": cash_bridge(data),
        "opening_operating_cash_reserve": sales * c["minimum_cash_sales_ratio"],
        "opening_excess_cash": excess_cash, "operating_value": operating_value,
        "base_forward_owner_cash": base_cash["funded_owner_cash"],
        "multiple": operating_value / base_cash["funded_owner_cash"], "base_cash_detail": base_cash}


def run(data, scenario_name, scenario=None, retained=False, share_increment=0.0):
    h = historical(data)
    c = data["common"]
    s = deepcopy(scenario or data["scenarios"][scenario_name])
    sales = h["ttm_september2026"]["sales"]
    nwc = c["initial_operating_nwc"]
    operating_cash = sales * c["minimum_cash_sales_ratio"]
    cash = cash_bridge(data)
    shares = data["shares_million"] + share_increment
    rows = []
    for index in range(10):
        prior_sales, prior_cash, prior_operating_cash, prior_nwc = sales, cash, operating_cash, nwc
        sales *= 1 + s["growth"][index]
        shares *= 1 + c["annual_dilution"]
        margin = s["cash_lease_ebit_margin"][index]
        ebit = sales * margin
        tax = ebit * c["tax_rate"]
        nopat = ebit - tax
        da = sales * c["nonlease_da_sales_ratio"]
        maintenance = sales * c["maintenance_capex_sales_ratio"]
        growth_capex = max(0.0, sales - prior_sales) * c["growth_fixed_capital_per_incremental_sales"]
        nwc = sales * s["nwc_sales_ratio"][index]
        delta_nwc = nwc - prior_nwc
        operating_cash = sales * c["minimum_cash_sales_ratio"]
        delta_operating_cash = operating_cash - prior_operating_cash
        cash_before_reserve = nopat + da - maintenance - growth_capex - delta_nwc
        funded_cash = cash_before_reserve - delta_operating_cash
        desired_dividend = max(0.0, nopat * c["dividend_nopat_payout"])
        dividend_capacity = max(0.0, cash + cash_before_reserve - operating_cash)
        dividend = min(desired_dividend, dividend_capacity)
        cash += cash_before_reserve - dividend
        assert cash >= operating_cash - 1e-8, "Unfunded cash reserve"
        assert abs((cash-prior_cash) - (cash_before_reserve-dividend)) < 1e-8
        rows.append({"scenario": scenario_name, "period": index+1, "growth": s["growth"][index],
            "sales": sales, "cash_lease_ebit_margin": margin, "cash_lease_ebit": ebit,
            "corporate_tax": tax, "nopat": nopat, "nonlease_da": da,
            "maintenance_capex": maintenance, "growth_capex": growth_capex,
            "total_capex": maintenance+growth_capex, "operating_nwc": nwc,
            "change_operating_nwc": delta_nwc, "cash_before_reserve": cash_before_reserve,
            "operating_cash_reserve": operating_cash, "change_cash_reserve": delta_operating_cash,
            "funded_owner_cash": funded_cash, "funded_owner_cash_per_share": funded_cash/shares,
            "desired_dividend": desired_dividend, "paid_dividend": dividend,
            "dividend_per_share": dividend/shares, "closing_cash": cash,
            "excess_cash": cash-operating_cash, "shares_million": shares,
            "new_debt": 0.0, "new_equity_proceeds": 0.0})
    outputs = {}
    for horizon in [5, 10]:
        end = rows[horizon-1]
        t = terminal_cash(end["sales"], end["cash_lease_ebit_margin"], s["terminal_growth"],
            s["nwc_sales_ratio"][horizon-1], c)
        multiple = current_multiple(data, h)["multiple"] if retained else 1/(s["terminal_required_return"]-s["terminal_growth"])
        value = t["funded_owner_cash"] * multiple + end["excess_cash"]
        exit_price = value/end["shares_million"]
        flows = [-data["reference_price"]["price"]*(1+c["entry_cost_fraction"])]
        flows.extend(row["dividend_per_share"]*(1-c["dividend_personal_tax_fraction"]) for row in rows[:horizon])
        flows[-1] += exit_price*(1-c["exit_cost_fraction"])
        outputs[str(horizon)] = {"horizon_years": horizon, "cashflows_per_share": flows,
            "irr": irr(flows), "terminal_growth": s["terminal_growth"],
            "terminal_required_return": None if retained else s["terminal_required_return"],
            "terminal_multiple_forward_funded_cash": multiple, "terminal_cash_detail": t,
            "exit_equity_value": value, "exit_price": exit_price,
            "cash_dividends_per_share": sum(row["dividend_per_share"] for row in rows[:horizon]),
            "total_capex": sum(row["total_capex"] for row in rows[:horizon]),
            "total_growth_capex": sum(row["growth_capex"] for row in rows[:horizon]),
            "closing_excess_cash": end["excess_cash"],
            "minimum_excess_cash": min(row["excess_cash"] for row in rows[:horizon]),
            "entry_prices_for_hurdles": {str(hurdle): sum(flows[t]/((1+hurdle)**t) for t in range(1,len(flows)))/(1+c["entry_cost_fraction"])
                for hurdle in [0.08,0.10,0.12]},
            "fx_translation_irr": {str(fx): (1+irr(flows))*(1+fx)-1 for fx in [-0.03,0.0,0.03]}}
    return {"scenario": scenario_name, "convention": "retained_current_multiple" if retained else "funded_gordon_terminal", "annual": rows, "horizons": outputs}


def reverse_growth(data, horizon, hurdle):
    lo, hi = -0.05, 0.35
    for _ in range(100):
        growth = (lo+hi)/2
        scenario = deepcopy(data["scenarios"]["working"])
        scenario["growth"][:5] = [growth]*5
        result = run(data, "working", scenario)["horizons"][str(horizon)]["irr"]
        if result < hurdle: lo = growth
        else: hi = growth
    return (lo+hi)/2


def main():
    data = json.loads((BASE/"model-inputs.json").read_text())
    h = historical(data)
    primary = [run(data,name) for name in data["scenarios"]]
    retained = [run(data,name,retained=True) for name in data["scenarios"]]
    output = {"as_of":data["as_of"], "status":"Conditional scenario arithmetic, not calibrated predictions",
        "historical_cash_bridge":h,"reference_valuation":current_multiple(data,h),
        "scenarios":primary,"retained_current_valuation":retained,
        "reverse_growth_first_five_periods":{str(years):{str(hurdle):reverse_growth(data,years,hurdle) for hurdle in [0.08,0.10,0.12]} for years in [5,10]}}
    sensitivity=[]
    for terminal_rate in [0.08,0.09,0.10]:
        for growth in [0.02,0.03,0.04]:
            s=deepcopy(data["scenarios"]["working"])
            s["terminal_required_return"],s["terminal_growth"]=terminal_rate,growth
            result=run(data,"working",s)
            sensitivity.append({"terminal_required_return":terminal_rate,"terminal_growth":growth,
                "multiple":1/(terminal_rate-growth),"irr5":result["horizons"]["5"]["irr"],"irr10":result["horizons"]["10"]["irr"]})
    output["working_terminal_sensitivity"]=sensitivity
    stress=deepcopy(data)
    stress["common"]["growth_fixed_capital_per_incremental_sales"]=0.40
    stress["scenarios"]["working"]["cash_lease_ebit_margin"]=[0.23]*10
    stress["scenarios"]["working"]["nwc_sales_ratio"]=[0.28]*10
    output["joint_margin_capital_stress"]=run(stress,"working")["horizons"]
    output["unused_option_capacity_sensitivity"]=run(data,"working",share_increment=0.131)["horizons"]
    delay={}
    for years in [5,10]:
        flows=primary[1]["horizons"][str(years)]["cashflows_per_share"]
        for haircut in [0.15,0.25]:
            taxed=flows.copy()
            for index,row in enumerate(primary[1]["annual"][:years],1):taxed[index]-=row["dividend_per_share"]*haircut
            delay[f"{years}_years_dividend_haircut_{haircut}"]=irr(taxed)
    output["illustrative_dividend_tax_sensitivity_not_legal_rates"]=delay
    required_multiples={}
    for years in [5,10]:
        end=primary[1]["annual"][years-1]
        terminal=primary[1]["horizons"][str(years)]["terminal_cash_detail"]["funded_owner_cash"]
        required_multiples[str(years)]={}
        for hurdle in [0.08,0.10,0.12]:
            initial=data["reference_price"]["price"]*(1+data["common"]["entry_cost_fraction"])
            dividends=sum(row["dividend_per_share"]/(1+hurdle)**row["period"] for row in primary[1]["annual"][:years])
            required_exit=(initial-dividends)*(1+hurdle)**years/(1-data["common"]["exit_cost_fraction"])
            required_multiples[str(years)][str(hurdle)]=(required_exit*end["shares_million"]-end["excess_cash"])/terminal
    output["required_terminal_multiple_working_operations"]=required_multiples
    (BASE/"results.json").write_text(json.dumps(output,indent=2)+"\n")
    allrows=[row for result in primary for row in result["annual"]]
    with (BASE/"annual-cash-paths.csv").open("w",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=list(allrows[0]));writer.writeheader();writer.writerows(allrows)
    print(json.dumps({"reference":output["reference_valuation"],
        "returns":{x["scenario"]:{y:x["horizons"][y]["irr"] for y in ["5","10"]} for x in primary},
        "retained":{x["scenario"]:{y:x["horizons"][y]["irr"] for y in ["5","10"]} for x in retained},
        "working_hurdle_prices":{y:primary[1]["horizons"][y]["entry_prices_for_hurdles"] for y in ["5","10"]},
        "reverse_growth":output["reverse_growth_first_five_periods"]},indent=2))


if __name__=="__main__": main()
