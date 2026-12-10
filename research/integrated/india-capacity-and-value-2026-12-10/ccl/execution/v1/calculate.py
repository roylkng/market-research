"""CCL finite capacity choice. Standard library, deterministic Python 3.12.14.

Year numbers denote end-of-year dates. A year-2 operating balance is funded at
time 1. Taxes and operating cash are paid at the operating year end. No project
cash flow is represented as a group shareholder forecast or approved plan.
"""
from __future__ import annotations

import argparse
import copy
import csv
import json
from pathlib import Path
import sys


STRATEGIES = (
    "build_now",
    "bridge_three_years_then_own",
    "bridge_one_year_then_own_gap",
    "bridge_one_year_fast_owned_ramp",
    "bridge_two_years_then_stop",
    "jv_half_of_build_now",
)


def npv(cash: list[float], rate: float) -> float:
    return sum(value / (1 + rate) ** year for year, value in enumerate(cash))


def irr(cash: list[float]) -> float | None:
    nonzero = [x for x in cash if abs(x) > 1e-10]
    changes = sum((a < 0) != (b < 0) for a, b in zip(nonzero, nonzero[1:]))
    if changes != 1:
        return None
    lo, hi = -0.99, 10.0
    if npv(cash, lo) * npv(cash, hi) > 0:
        return None
    for _ in range(180):
        mid = (lo + hi) / 2
        if npv(cash, mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def solve_increasing(function, lower=0.0, upper=1000.0) -> float | None:
    if function(lower) > 0 or function(upper) < 0:
        return None
    for _ in range(100):
        middle = (lower + upper) / 2
        if function(middle) < 0:
            lower = middle
        else:
            upper = middle
    return (lower + upper) / 2


def operating_path(p: dict, strategy: str, customer_loss=0.0):
    horizon = p["horizon_years"]
    demand = [0.0] * (horizon + 2)
    owned = [0.0] * (horizon + 2)
    contract = [0.0] * (horizon + 2)
    ramp = p["target_sales_tonnes"]
    for year in range(1, horizon + 1):
        demand[year] = float(ramp[min(year - 1, len(ramp) - 1)])
    plant_start = None if strategy == "bridge_two_years_then_stop" else 2
    if strategy.startswith("bridge_") and strategy != "bridge_two_years_then_stop":
        plant_start = 3
    for year in range(1, horizon + 1):
        if plant_start is not None and year >= plant_start:
            own_index = year - plant_start + 1
            if strategy == "bridge_one_year_fast_owned_ramp":
                own_index += 1
            owned[year] = float(ramp[min(own_index, len(ramp) - 1)])
            if strategy == "bridge_one_year_then_own_gap" and year >= 5:
                owned[year] *= 1 - customer_loss
        if strategy == "bridge_three_years_then_own" and 2 <= year <= 4:
            contract[year] = demand[year] - owned[year]
        elif strategy in ("bridge_one_year_then_own_gap", "bridge_one_year_fast_owned_ramp") and year == 2:
            contract[year] = demand[year]
        elif strategy == "bridge_two_years_then_stop" and year in (2, 3):
            contract[year] = demand[year]
        assert owned[year] + contract[year] <= demand[year] + 1e-9
    return demand, owned, contract, plant_start


def project(inputs, strategy, *, financing="cash_only", customer_loss=0.0,
            owner_spread=None, contract_spread=None, overrides=None):
    p = copy.deepcopy(inputs["project_assumptions"])
    if overrides:
        p.update(overrides)
    f = inputs["financing_assumptions"]
    if owner_spread is None:
        owner_spread = p["owned_mature_ebitda_per_kg_inr"]
    if contract_spread is None:
        contract_spread = p["contract_retained_spread_before_fixed_qa_per_kg_inr"]
    horizon = p["horizon_years"]
    demand, own_volume, contract_volume, plant_start = operating_path(p, strategy, customer_loss)
    mature_tonnes = p["target_sales_tonnes"][-1]
    fixed_per_kg_at_mature = p["owned_fixed_cash_cost_cr"] * 10000 / mature_tonnes
    variable_contribution = owner_spread + fixed_per_kg_at_mature
    unit_revenue = p["raw_material_per_finished_kg_inr"] + p["variable_processing_per_kg_inr"] + variable_contribution
    contract_buy_price = unit_revenue - contract_spread
    assert contract_buy_price > 0
    cost = 0.0 if plant_start is None else p["plant_initial_cost_cr"] * (1 + p["delayed_plant_cost_inflation_one_year"]) ** (plant_start - 2)
    tax_rate = p["tax_rate"]
    wc = [0.0] * (horizon + 2)
    deposits = [0.0] * (horizon + 2)
    component_rows = []
    for year in range(1, horizon + 1):
        oq, cq = own_volume[year] / 10000, contract_volume[year] / 10000
        raw = oq * p["raw_material_per_finished_kg_inr"]
        processing = oq * p["variable_processing_per_kg_inr"]
        fixed = p["owned_fixed_cash_cost_cr"] if oq else 0.0
        inventories_raw = raw * p["owned_raw_inventory_days"] / 365
        inventories_finished = (raw + processing + fixed) * p["owned_wip_and_finished_days"] / 365
        supplier_advances = raw * p["owned_supplier_advance_days"] / 365
        owned_payables = raw * p["owned_raw_supplier_credit_days"] / 365
        owned_receivables = oq * unit_revenue * p["customer_credit_days"] / 365
        contract_inventory = cq * contract_buy_price * p["contract_finished_inventory_days"] / 365
        contract_payables = cq * contract_buy_price * p["contract_supplier_credit_days"] / 365
        contract_receivables = cq * unit_revenue * p["customer_credit_days"] / 365
        wc[year] = inventories_raw + inventories_finished + supplier_advances + owned_receivables - owned_payables + contract_inventory + contract_receivables - contract_payables
        deposits[year] = p["contract_refundable_deposit_cr"] if cq else 0.0
        component_rows.append(dict(year=year, owned_raw_inventory_cr=inventories_raw,
                                   owned_finished_wip_inventory_cr=inventories_finished,
                                   owned_supplier_advances_cr=supplier_advances,
                                   owned_receivables_cr=owned_receivables,
                                   owned_supplier_payables_cr=owned_payables,
                                   contract_inventory_cr=contract_inventory,
                                   contract_receivables_cr=contract_receivables,
                                   contract_payables_cr=contract_payables,
                                   working_capital_cr=wc[year], contract_deposit_cr=deposits[year]))
    wc_fraction = 0.0 if financing == "cash_only" else f["conditional_wc_draw_fraction"]
    plant_fraction = f["conditional_plant_loan_fraction"] if financing == "conditional_wc_and_plant" else 0.0
    plant_draw_total = cost * plant_fraction
    instalment = plant_draw_total / f["plant_principal_equal_instalments"]
    first_contract = next((y for y in range(1, horizon + 1) if contract_volume[y] > 0), None)
    debt_term = debt_wc = 0.0
    cash = []
    annual = []
    for time in range(0, horizon + 1):
        oq, cq = own_volume[time] / 10000, contract_volume[time] / 10000
        own_fixed = p["owned_fixed_cash_cost_cr"] if oq else 0.0
        qa_fixed = p["contract_fixed_qa_cash_cost_cr"] if cq else 0.0
        own_ebitda = oq * variable_contribution - own_fixed
        contract_ebitda = cq * contract_spread - qa_fixed
        qualification = p["contract_qualification_cash_cost_cr"] if first_contract is not None and time == first_contract - 1 else 0.0
        depreciation = cost / p["depreciation_years"] if oq else 0.0
        sustaining = cost * p["annual_sustaining_capex_fraction"] if oq else 0.0
        if oq and time == 12:
            sustaining += p["additional_replacement_cash_year12_cr"]
        plant_payment = 0.0
        if plant_start is not None:
            payment_index = time - (plant_start - 2)
            if payment_index in (0, 1):
                plant_payment = cost * p["plant_payment_fractions"][payment_index]
        interest = (debt_term + debt_wc) * f["interest_rate"] if time else 0.0
        # No construction-interest capitalization or assumed tax-loss carryforward.
        tax = max(0.0, own_ebitda + contract_ebitda - qualification - depreciation - interest) * tax_rate
        delta_wc = wc[time + 1] - wc[time]
        delta_deposit = deposits[time + 1] - deposits[time]
        if time == horizon:
            delta_wc = -wc[time] * p["working_capital_recovery_fraction"]
            delta_deposit = -deposits[time] * p["working_capital_recovery_fraction"]
        wc_debt_target = wc[time + 1] * wc_fraction
        wc_debt_change = wc_debt_target - debt_wc
        term_draw = plant_payment * plant_fraction
        principal = 0.0
        if plant_start is not None and plant_start <= time < plant_start + f["plant_principal_equal_instalments"]:
            principal = min(instalment, debt_term)
        debt_term += term_draw - principal
        debt_wc = wc_debt_target
        terminal_salvage = p["plant_cash_salvage_at_common_horizon_cr"] if time == horizon and plant_start is not None else 0.0
        decommission = p["cash_decommissioning_cost_cr"] if time == horizon and plant_start is not None else 0.0
        equity_cash = own_ebitda + contract_ebitda - qualification - tax - interest - sustaining - plant_payment - delta_wc - delta_deposit + term_draw + wc_debt_change - principal + terminal_salvage - decommission
        cash.append(equity_cash)
        row = dict(time=time, customer_target_tonnes=demand[time], owned_tonnes=own_volume[time], contract_tonnes=contract_volume[time], unserved_tonnes=demand[time] - own_volume[time] - contract_volume[time],
                   owned_ebitda_cr=own_ebitda, contract_ebitda_cr=contract_ebitda, qualification_cost_cr=qualification,
                   depreciation_cr=depreciation, tax_cr=tax, interest_cr=interest, sustaining_capex_cr=sustaining,
                   plant_capex_cr=plant_payment, working_capital_change_for_next_year_cr=delta_wc,
                   deposit_change_for_next_year_cr=delta_deposit, new_term_loan_cr=term_draw,
                   working_capital_debt_change_cr=wc_debt_change, term_principal_paid_cr=principal,
                   closing_term_debt_cr=debt_term, closing_wc_debt_cr=debt_wc,
                   terminal_cash_salvage_cr=terminal_salvage, decommissioning_cash_cr=decommission,
                   equity_cash_cr=equity_cash)
        if time:
            row.update({key: value for key, value in component_rows[time-1].items() if key != "year"})
        annual.append(row)
    ownership = 0.5 if strategy == "jv_half_of_build_now" else 1.0
    if ownership != 1.0:
        cash = [value * ownership for value in cash]
        for row in annual:
            for key in row:
                if key.endswith("_cr"):
                    row[key] *= ownership
    cumulative = 0.0
    peak_need = 0.0
    peak_time = 0
    for t, value in enumerate(cash):
        cumulative += value
        if -cumulative > peak_need:
            peak_need, peak_time = -cumulative, t
    assert abs(sum(row["working_capital_change_for_next_year_cr"] for row in annual)) < 1e-7 or p["working_capital_recovery_fraction"] != 1.0
    assert abs(debt_term) < 1e-7 and abs(debt_wc) < 1e-7
    if strategy in ("build_now", "bridge_three_years_then_own", "bridge_one_year_fast_owned_ramp", "jv_half_of_build_now"):
        assert sum(row["unserved_tonnes"] for row in annual) < 1e-7
    return dict(strategy=strategy, financing=financing, ownership_fraction=ownership,
                owner_mature_ebitda_per_kg_inr=owner_spread, contract_spread_before_fixed_qa_inr=contract_spread,
                unit_revenue_inr=unit_revenue, contract_purchase_cost_inr=contract_buy_price,
                plant_commissioning_year=plant_start, full_plant_cost_cr=cost, cash=cash,
                npv_cr={str(rate):npv(cash,rate) for rate in p["discount_rates"]}, project_equity_irr=irr(cash),
                peak_cumulative_parent_cash_need_cr=peak_need, peak_need_time=peak_time,
                gross_parent_capital_calls_cr=-sum(min(0,x) for x in cash),
                customer_tonnes=sum(demand), delivered_tonnes=sum(own_volume)+sum(contract_volume),
                unserved_tonnes=sum(demand)-sum(own_volume)-sum(contract_volume),
                max_wc_balance_cr=max(wc)*ownership, max_eligible_wc_debt_cr=max(wc)*wc_fraction*ownership,
                assumed_term_loan_total_cr=plant_draw_total*ownership,
                nominal_sustaining_total_cr=sum(row["sustaining_capex_cr"] for row in annual),
                total_interest_cr=sum(row["interest_cr"] for row in annual),
                total_principal_cr=sum(row["term_principal_paid_cr"] for row in annual),
                annual=annual)


def summarize(result):
    return {key:value for key,value in result.items() if key != "annual"}


def calculate(inputs):
    p = inputs["project_assumptions"]
    a = inputs["reported_group"]
    d = inputs["diagnostic_assumptions"]
    normal_cash = 2 * (a["h1_cfo_cr"] - a["h1_wc_release_cr"] + a["h1_cash_tax_cr"] - (a["h1_pbt_cr"] - a["h1_fx_gain_cr"]) * d["tax_rate"] - a["h1_cash_finance_cr"] - a["h1_lease_principal_cr"] - a["h1_employee_award_charge_cr"]) - d["annual_sustaining_capex_cr"]
    day_proxies = dict(raw_inventory_days=a["fy26_raw_stock_cr"] / a["fy26_raw_purchases_cr"] * 365,
                       supplier_advance_days=a["fy26_supplier_advances_cr"] / a["fy26_raw_purchases_cr"] * 365,
                       receivable_days=a["fy26_receivables_cr"] / a["fy26_revenue_cr"] * 365,
                       payable_proxy_days=a["fy26_trade_payables_cr"] / a["fy26_raw_purchases_cr"] * 365)
    baseline = [project(inputs, strategy) for strategy in STRATEGIES]
    financing = [project(inputs, strategy, financing=fin)
                 for strategy in ("build_now", "bridge_three_years_then_own")
                 for fin in ("conditional_wc_only", "conditional_wc_and_plant")]
    spread_grid = [summarize(project(inputs,strategy,owner_spread=own,contract_spread=contract))
                   for own in inputs["predeclared_sensitivities"]["owned_mature_ebitda_per_kg_inr"]
                   for contract in inputs["predeclared_sensitivities"]["contract_retained_spread_per_kg_inr"]
                   for strategy in ("build_now","bridge_three_years_then_own")]
    threshold_rows = []
    for rate in p["discount_rates"]:
        for own in inputs["predeclared_sensitivities"]["owned_mature_ebitda_per_kg_inr"]:
            reference = project(inputs, "build_now",owner_spread=own)["npv_cr"][str(rate)]
            required = solve_increasing(lambda spread: project(inputs,"bridge_three_years_then_own",owner_spread=own,contract_spread=spread)["npv_cr"][str(rate)] - reference, upper=500.0)
            threshold_rows.append(dict(discount_rate=rate,owner_ebitda_per_kg_inr=own,
                                       bridge_spread_needed_to_match_build_now_inr=required,
                                       value_at_zero_bridge_spread_cr=project(inputs,"bridge_three_years_then_own",owner_spread=own,contract_spread=0)["npv_cr"][str(rate)]-reference))
    owner_breakeven = []
    for rate in p["discount_rates"]:
        owner_breakeven.append(dict(discount_rate=rate, owned_ebitda_per_kg_for_zero_npv_inr=solve_increasing(lambda spread:project(inputs,"build_now",owner_spread=spread)["npv_cr"][str(rate)])))
    terms = [summarize(project(inputs,"bridge_three_years_then_own",overrides={"contract_supplier_credit_days":days}))
             | {"contract_supplier_credit_days":days} for days in inputs["predeclared_sensitivities"]["contract_supplier_credit_days"]]
    customer_loss = [summarize(project(inputs,"bridge_one_year_then_own_gap",customer_loss=loss))
                     | {"permanent_customer_loss_from_year5":loss} for loss in inputs["predeclared_sensitivities"]["permanent_customer_loss_after_unfilled_ramp"]]
    capital_sensitivities=[]
    for key, values in (
        ("annual_sustaining_capex_fraction",inputs["predeclared_sensitivities"]["annual_sustaining_capex_fraction"]),
        ("plant_cash_salvage_at_common_horizon_cr",inputs["predeclared_sensitivities"]["plant_cash_salvage_cr"]),
        ("additional_replacement_cash_year12_cr",inputs["predeclared_sensitivities"]["additional_replacement_cash_year12_cr"]),
    ):
        for value in values:
            for strategy in ("build_now","bridge_three_years_then_own"):
                capital_sensitivities.append(summarize(project(inputs,strategy,overrides={key:value}))|{"parameter":key,"value":value})
    working_capital_sensitivities=[]
    for coffee_factor in inputs["predeclared_sensitivities"]["coffee_input_cost_factor"]:
        for additional_days in inputs["predeclared_sensitivities"]["receivable_days_addition"]:
            for strategy in ("build_now","bridge_three_years_then_own"):
                item=summarize(project(inputs,strategy,overrides={"raw_material_per_finished_kg_inr":p["raw_material_per_finished_kg_inr"]*coffee_factor,"customer_credit_days":p["customer_credit_days"]+additional_days}))
                item.update(coffee_input_cost_factor=coffee_factor,additional_customer_credit_days=additional_days)
                working_capital_sensitivities.append(item)
    price=inputs["price"]
    market_cap=price["close_inr"]*price["issued_shares"]/1e7
    v=inputs["valuation_assumptions"]
    reverse=[]
    for horizon in v["horizons"]:
        for growth in v["cash_growth_rates"]:
            for rate in v["investor_discount_rates"]:
                for multiple in v["terminal_cash_multiples"]:
                    for costs in (False,True):
                        entry=v["entry_cost_fraction"] if costs else 0.0
                        exit_=v["exit_cost_fraction"] if costs else 0.0
                        factor=sum(((1+growth)/(1+rate))**y for y in range(1,horizon+1))
                        factor+=(1-exit_)*multiple*((1+growth)/(1+rate))**horizon
                        required=market_cap*(1+entry)/factor
                        reverse.append(dict(horizon=horizon,cash_growth=growth,investor_return=rate,terminal_multiple=multiple,
                                            dealing_costs_included=costs,required_starting_fully_funded_owner_cash_cr=required,
                                            required_year1_fully_funded_owner_cash_cr=required*(1+growth),
                                            required_starting_cash_per_issued_share_inr=required*1e7/price["issued_shares"]))
    result=dict(scope=inputs["scope"],runtime="CPython 3.12.14",price=price,market_cap_cr=market_cap,
                group_diagnostic_pre_growth_pre_principal_cash_cr=normal_cash,
                sep_cash_less_assumed_operating_reserve_cr=a["sep26_cash_cr"]-d["operating_cash_reserve_cr"],
                historical_working_capital_day_proxies=day_proxies,
                strategies=[summarize(x) for x in baseline],conditional_financing=[summarize(x) for x in financing],
                margin_grid=spread_grid,bridge_indifference_thresholds=threshold_rows,owned_zero_npv_thresholds=owner_breakeven,
                contract_credit_terms=terms,customer_continuity_sensitivities=customer_loss,
                sustaining_and_salvage_sensitivities=capital_sensitivities,
                working_capital_sensitivities=working_capital_sensitivities,group_reverse_cash=reverse,
                limitations=["All new project economics and financing terms are analyst assumptions, not quotations or approvals.",
                             "The same physical target is matched only for identified strategies. Short contract plus slow ramp explicitly loses volume.",
                             "A JV halves capital and cash entitlement. It does not retain all project economics.",
                             "Zero base plant salvage at a common calendar date penalizes the younger delayed asset. Sensitivity is cash value, not a fair-value assertion.",
                             "Recurring replacement spending is funded. Its amount and the separate year12 overhaul are sensitivities, not a plant survey.",
                             "Annual cash timing misses intra-year seasonality and covenant liquidity. Dealing costs apply only to stock reverse calculations, not project NPVs.",
                             "No foreign-exchange, transfer-pricing or entity-specific tax forecast. Flat nominal unit cash inputs are comparison assumptions.",
                             "No listed-share dilution is invented. All negative project-equity flows are contributions from parent resources or new financing, not automatically cash available to the parent."])
    annual_rows=[]
    for item in baseline+financing:
        for row in item["annual"]:
            annual_rows.append(dict(strategy=item["strategy"],financing=item["financing"],**row))
    return result, annual_rows


if __name__=="__main__":
    if sys.version_info[:3] != (3,12,14):
        raise SystemExit(f"Required Python 3.12.14, found {sys.version}")
    parser=argparse.ArgumentParser()
    parser.add_argument("--output-dir",type=Path,default=Path(__file__).resolve().parent)
    args=parser.parse_args()
    inputs=json.loads(Path(__file__).with_name("input.json").read_text())
    result, annual=calculate(inputs)
    out=args.output_dir
    out.mkdir(parents=True,exist_ok=True)
    for filename in ("results.json","annual-paths.csv"):
        if (out/filename).exists():
            raise RuntimeError(f"Refusing to overwrite retained output {out/filename}")
    (out/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    keys=list(dict.fromkeys(key for row in annual for key in row))
    with (out/"annual-paths.csv").open("w",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=keys)
        writer.writeheader()
        writer.writerows(annual)
    print(json.dumps({"strategies":len(result["strategies"]),"financing_paths":len(result["conditional_financing"]),"annual_rows":len(annual),"market_cap_cr":result["market_cap_cr"]}))
