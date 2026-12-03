#!/usr/bin/env python3
"""Funded, deterministic Veralto scenarios. USD millions except per-share values.

No probability, price feed, trade or portfolio action. Reads inputs.json next to
this file and writes results.json and annual-cash-ledger.csv there.
"""
import csv
import hashlib
import json
from copy import deepcopy
from pathlib import Path


HERE = Path(__file__).resolve().parent


def irr(cashflows):
    def npv(rate):
        return sum(value / (1.0 + rate) ** t for t, value in enumerate(cashflows))
    low, high = -0.95, 1.0
    while npv(high) > 0 and high < 100:
        high *= 2
    assert npv(low) > 0 and npv(high) < 0
    for _ in range(160):
        mid = (low + high) / 2
        if npv(mid) > 0:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def interpolate(start, finish, t, finish_year):
    return start + (finish - start) * min(t / finish_year, 1.0)


def opening(data):
    f = data['reported']
    a = data['assumptions']
    fy26_sales = f['fy25_sales'] * (1 + a['fy26_guidance_sales_growth_midpoint'])
    extra_cw_sales = f['cleanwater_ltm_sales'] * a['cleanwater_extra_annualization_fraction']
    sales = fy26_sales + extra_cw_sales
    fy25_adjusted_margin = f['fy25_adjusted_ebit'] / f['fy25_sales']
    fy26_adjusted_margin = fy25_adjusted_margin + a['fy26_guidance_margin_expansion']
    fy26_no_refund_ebita = fy26_sales * fy26_adjusted_margin - f['ytd_tariff_refunds']
    cw_ebitda = f['cleanwater_tax_adjusted_price'] / f['cleanwater_entry_ebitda_multiple']
    cw_margin = cw_ebitda / f['cleanwater_ltm_sales'] - a['depreciation_sales_ratio']
    extra_cw_ebita = extra_cw_sales * cw_margin
    cash_before_cp = (f['q3_cash'] - f['cleanwater_gross_purchase_price']
                      - f['q4_buybacks_disclosed_through_oct28']
                      - f['quarterly_dividend_per_share'] * f['q3_common_shares'])
    cash_after_cp = cash_before_cp - f['commercial_paper_face']
    legacy_claim_reserve = (f['fy25_pension_obligation'] - f['fy25_pension_plan_assets']
                            + f['q3_deferred_compensation_liability']
                            + f['q3_derivative_liabilities'] - f['q3_derivative_assets'])
    tax_reserve = a['legacy_tax_repatriation_risk_reserve']
    cash = cash_after_cp - legacy_claim_reserve - tax_reserve
    debt = f['q3_debt_carrying'] + f['debt_issuance_costs_discount'] - f['commercial_paper_face']
    shares = f['common_shares_oct20'] + a['opening_dilution_allowance_million']
    minimum_cash = sales * a['minimum_cash_sales_ratio']
    market_equity = data['reference_price']['usd'] * shares
    analytical_ev = market_equity + debt - max(0, cash - minimum_cash)
    return {
        'fy26_guidance_midpoint_sales': fy26_sales,
        'fy25_adjusted_ebit_margin': fy25_adjusted_margin,
        'fy26_guidance_adjusted_ebit_margin': fy26_adjusted_margin,
        'fy26_ebita_ex_tariff_refunds': fy26_no_refund_ebita,
        'incremental_cleanwater_annualized_sales': extra_cw_sales,
        'incremental_cleanwater_annualized_ebita': extra_cw_ebita,
        'annualized_sales_basis': sales,
        'annualized_ebita_margin_ex_refunds': (fy26_no_refund_ebita + extra_cw_ebita) / sales,
        'cleanwater_implied_ltm_adjusted_ebitda': cw_ebitda,
        'cash_after_disclosed_uses_before_cp_assumption': cash_before_cp,
        'cash_after_assumed_cp_repayment': cash_after_cp,
        'legacy_claim_reserve': legacy_claim_reserve,
        'analyst_legacy_tax_repatriation_reserve': tax_reserve,
        'cash_available_after_legacy_reserves': cash,
        'gross_debt_after_assumed_cp_repayment': debt,
        'pro_forma_net_debt_after_disclosed_uses_and_cp_assumption': debt - cash_after_cp,
        'analytical_net_debt_after_legacy_reserves': debt - cash,
        'minimum_operating_cash': minimum_cash,
        'excess_cash': max(0, cash - minimum_cash),
        'analytical_diluted_shares': shares,
        'basic_market_cap_at_latest_reported_common_count': data['reference_price']['usd'] * f['common_shares_oct20'],
        'analytical_diluted_equity_value': market_equity,
        'analytical_enterprise_value_ex_required_cash': analytical_ev,
        'ttm_sales': f['fy25_sales'] + f['ytd26_sales'] - f['ytd25_sales'],
        'ttm_cfo': f['fy25_cfo'] + f['ytd26_cfo'] - f['ytd25_cfo'],
        'ttm_capex': f['fy25_capex'] + f['ytd26_capex'] - f['ytd25_capex'],
        'ttm_sbc': f['fy25_sbc'] + f['ytd26_sbc'] - f['ytd25_sbc'],
    }


def normalized_cash(sales, margin, scenario, assumptions):
    """Next-year enterprise cash after funding stated perpetual organic growth.

    Margin includes R&D, operating rent and economic share-pay compensation.
    No financing expense here, so debt is deducted once from terminal EV.
    Required operating cash is part of the operating asset base, not added back.
    """
    growth = assumptions['terminal_growth']
    next_sales = sales * (1 + growth)
    strategic_cost = next_sales * assumptions['recurring_adjustment_reserve_ratio']
    nopat = (next_sales * margin - strategic_cost) * (1 - scenario['tax_rate'])
    depreciation = next_sales * assumptions['depreciation_sales_ratio']
    capex = next_sales * scenario['capex_sales_ratio']
    delta_nwc = (next_sales - sales) * scenario['incremental_nwc_ratio']
    delta_required_cash = (next_sales - sales) * assumptions['minimum_cash_sales_ratio']
    return {
        'next_sales': next_sales, 'nopat': nopat, 'depreciation': depreciation,
        'capex': capex, 'delta_nwc': delta_nwc,
        'delta_required_cash': delta_required_cash,
        'funded_enterprise_cash': nopat + depreciation - capex - delta_nwc - delta_required_cash,
    }


def run_path(data, scenario, growth_override=None):
    a = data['assumptions']
    o = opening(data)
    debt = o['gross_debt_after_assumed_cp_repayment']
    cash = o['cash_available_after_legacy_reserves']
    sales = o['annualized_sales_basis']
    loans = deepcopy(data['debt_schedule'])
    assert abs(sum(x['principal_usd_m'] for x in loans) - debt) < 1e-8
    bridge_debt = 0.0
    rows = []
    for t in range(1, 11):
        prior_sales = sales
        growth = (growth_override if growth_override is not None
                  else scenario['growth_years_1_5'] if t <= 5
                  else scenario['growth_years_6_10'])
        sales *= 1 + growth
        if t <= 5:
            margin = interpolate(scenario['margin_year1'], scenario['margin_year5'], t-1, 4)
        else:
            margin = interpolate(scenario['margin_year5'], scenario['margin_year10'], t-5, 5)
        beginning_debt, beginning_cash = debt, cash
        cash_compensation = sales * a['economic_sbc_ratio_included_in_margin']
        rd_expense = sales * a['rd_ratio_included_in_margin']
        strategic_reserve = sales * a['recurring_adjustment_reserve_ratio']
        ebita = sales * margin - strategic_reserve
        gross_interest = sum(x['principal_usd_m'] * x['coupon'] *
                             (x['coupon_fraction_in_maturity_year'] if x['repay_year'] == t else 1.0)
                             for x in loans if x['repay_year'] >= t)
        gross_interest += bridge_debt * scenario['bridge_interest_rate']
        early_principal_cash_drag = sum(x['principal_usd_m'] * (1-x['coupon_fraction_in_maturity_year'])
                                       for x in loans if x['repay_year'] == t
                                       and x.get('reserve_at_prior_year_end'))
        cash_interest = max(0.0, beginning_cash-early_principal_cash_drag) * a['cash_interest_rate']
        taxable_profit = max(0.0, ebita - gross_interest + cash_interest)
        tax = taxable_profit * scenario['tax_rate']
        depreciation = sales * a['depreciation_sales_ratio']
        capex = sales * scenario['capex_sales_ratio']
        nwc = (sales - prior_sales) * scenario['incremental_nwc_ratio']
        nwc += scenario.get('temporary_nwc_drag', {}).get(str(t), 0.0)
        restructuring = a['remaining_restructuring_cash_schedule'].get(str(t), 0.0)
        # No tax shield is credited to restructuring cash, a conservative convention.
        after_interest_cash = (ebita - gross_interest + cash_interest - tax
                               + depreciation - capex - nwc - restructuring)
        scheduled_principal = sum(x['principal_usd_m'] for x in loans if x['repay_year'] == t)
        available_cash = beginning_cash + after_interest_cash - scheduled_principal
        debt -= scheduled_principal
        required_cash = sales * a['minimum_cash_sales_ratio']
        prefund_years = a['january_maturity_prefunding_years']
        early_maturity_reserve = sum(x['principal_usd_m'] * (prefund_years+1-(x['repay_year']-t))/prefund_years
                                    for x in loans if 1 <= x['repay_year']-t <= prefund_years
                                    and x.get('reserve_at_prior_year_end'))
        liquidity_floor = required_cash + early_maturity_reserve
        new_bridge = max(0.0, liquidity_floor - available_cash)
        available_cash += new_bridge
        debt += new_bridge
        bridge_debt += new_bridge
        bridge_repayment = min(bridge_debt, max(0.0, available_cash - liquidity_floor))
        bridge_debt -= bridge_repayment
        debt -= bridge_repayment
        available_cash -= bridge_repayment
        distribution = max(0.0, available_cash - liquidity_floor)
        cash = available_cash - distribution
        balance_residual = (beginning_cash + after_interest_cash + new_bridge
                            - scheduled_principal - bridge_repayment - distribution - cash)
        assert abs(balance_residual) < 1e-7
        assert abs(debt - beginning_debt + scheduled_principal + bridge_repayment - new_bridge) < 1e-7
        assert cash + 1e-7 >= liquidity_floor and debt >= -1e-7
        assert bridge_debt <= a['credit_facility_limit'] + 1e-7
        rows.append({
            'scenario': scenario['name'], 'year': t, 'operating_year_label': 2026+t,
            'sales': sales, 'organic_growth': growth, 'ebita_margin_before_reserve': margin,
            'cash_compensation_included_not_added_back': cash_compensation,
            'rd_expense_included_not_added_back': rd_expense,
            'recurring_adjustment_cost_reserve': strategic_reserve,
            'ebita_after_reserve': ebita, 'beginning_cash': beginning_cash,
            'beginning_debt': beginning_debt, 'gross_interest': gross_interest,
            'cash_interest': cash_interest, 'cash_tax': tax,
            'depreciation': depreciation, 'total_capex': capex,
            'incremental_nwc': nwc, 'remaining_program_cash': restructuring,
            'cash_after_interest_tax_reinvestment': after_interest_cash,
            'scheduled_debt_repayment': scheduled_principal,
            'new_bridge_debt': new_bridge, 'bridge_debt_repayment': bridge_repayment,
            'owner_distribution': distribution, 'owner_distribution_per_share': distribution / o['analytical_diluted_shares'],
            'ending_debt': debt, 'ending_bridge_debt': bridge_debt,
            'required_operating_cash': required_cash,
            'cash_earmarked_for_next_january_maturity': early_maturity_reserve,
            'ending_cash': cash, 'cash_balance_residual': balance_residual,
        })
    return rows


def valuation(data, scenario, rows, horizon, multiple):
    a = data['assumptions']
    o = opening(data)
    end = rows[horizon-1]
    terminal = normalized_cash(end['sales'], end['ebita_margin_before_reserve'], scenario, a)
    terminal_ev = terminal['funded_enterprise_cash'] * multiple
    excess_cash = max(0.0, end['ending_cash'] - end['required_operating_cash'])
    terminal_equity = max(0.0, terminal_ev - end['ending_debt'] + excess_cash)
    terminal_per_share_gross = terminal_equity / o['analytical_diluted_shares']
    terminal_per_share_net = terminal_per_share_gross * (1 - a['exit_cost_rate'])
    price = data['reference_price']['usd']
    cashflows = [-price * (1 + a['entry_cost_rate'])] + [r['owner_distribution_per_share'] for r in rows[:horizon]]
    cashflows[-1] += terminal_per_share_net
    annual_irr = irr(cashflows)
    target_prices = {}
    for hurdle in a['analytical_hurdles']:
        target_prices[str(hurdle)] = sum(cf/(1+hurdle)**t for t,cf in enumerate(cashflows) if t>0)/(1+a['entry_cost_rate'])
    terminal_pv = terminal_per_share_net / (1 + annual_irr)**horizon
    return {
        'horizon_years': horizon, 'terminal_multiple': multiple,
        'terminal_growth_funded': a['terminal_growth'], 'terminal_cash_bridge': terminal,
        'terminal_enterprise_value': terminal_ev, 'terminal_debt_deducted_once': end['ending_debt'],
        'terminal_equity_value': terminal_equity, 'terminal_price_gross': terminal_per_share_gross,
        'terminal_price_after_exit_cost': terminal_per_share_net,
        'cumulative_owner_distributions_per_share': sum(r['owner_distribution_per_share'] for r in rows[:horizon]),
        'cashflows_per_share_after_entry_exit_cost': cashflows,
        'annualized_usd_irr': annual_irr,
        'terminal_value_fraction_of_discounted_inflows_at_irr': terminal_pv / (-cashflows[0]),
        'reference_prices_for_analytical_hurdles': target_prices,
        'inr_return_sensitivity_constant_annual_fx_change': {
            str(fx): (1+annual_irr)*(1+fx)-1 for fx in a['usd_inr_annual_change_sensitivities']
        },
    }


def reverse_growth(data, scenario, horizon, multiple, hurdle):
    lo, hi = -0.03, 0.30
    for _ in range(90):
        mid=(lo+hi)/2
        rows=run_path(data,scenario,mid)
        r=valuation(data,scenario,rows,horizon,multiple)['annualized_usd_irr']
        if r < hurdle:lo=mid
        else:hi=mid
    return (lo+hi)/2


def main():
    source=HERE/'inputs.json'
    data=json.loads(source.read_text())
    o=opening(data)
    o['ttm_reported_fcf']=o['ttm_cfo']-o['ttm_capex']
    o['ttm_fcf_less_economic_sbc']=o['ttm_reported_fcf']-o['ttm_sbc']
    o['ttm_fcf_less_sbc_and_after_tax_refunds']=o['ttm_fcf_less_economic_sbc']-data['reported']['ytd_tariff_refunds']*(1-data['scenarios']['working']['tax_rate'])
    base_normal=normalized_cash(o['annualized_sales_basis'],o['annualized_ebita_margin_ex_refunds'],data['scenarios']['working'],data['assumptions'])
    retained_multiple=o['analytical_enterprise_value_ex_required_cash']/base_normal['funded_enterprise_cash']
    out={
        'as_of':data['as_of'],'status':'CONDITIONAL_UNCALIBRATED_SCENARIOS',
        'unit':'USD millions except per-share values and ratios',
        'inputs_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'calculator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'opening':o, 'base_normalized_funded_cash':base_normal,
        'retained_current_analytical_ev_to_funded_cash_multiple':retained_multiple,
        'scenario_results':{},'annual_rows':[],
        'calibration':{'probabilities':None,'benchmark_excess_return':None,'investment_validation_increment':0},
    }
    for name,scenario in data['scenarios'].items():
        rows=run_path(data,scenario)
        core={str(h):valuation(data,scenario,rows,h,data['assumptions']['common_terminal_multiple']) for h in [5,10]}
        retained={str(h):valuation(data,scenario,rows,h,retained_multiple) for h in [5,10]}
        grid={str(m):{str(h):valuation(data,scenario,rows,h,m)['annualized_usd_irr'] for h in [5,10]} for m in data['assumptions']['terminal_multiple_grid']}
        out['scenario_results'][name]={'common_terminal_convention':core,'retained_current_valuation':retained,'terminal_multiple_grid_usd_irr':grid,'max_additional_bridge_debt_draw':max(r['new_bridge_debt'] for r in rows),'max_outstanding_bridge_debt':max(r['ending_bridge_debt'] for r in rows),'total_funded_capex':sum(r['total_capex'] for r in rows),'total_funded_nwc':sum(r['incremental_nwc'] for r in rows),'total_economic_share_pay_not_added_back':sum(r['cash_compensation_included_not_added_back'] for r in rows),'total_owner_distributions':sum(r['owner_distribution'] for r in rows)}
        out['annual_rows'].extend(rows)
    working=data['scenarios']['working']
    out['working_required_constant_organic_growth_for_12pct_usd_irr']={str(h):reverse_growth(data,working,h,data['assumptions']['common_terminal_multiple'],0.12) for h in [5,10]}
    out['legacy_tax_reserve_sensitivity_working']={}
    for reserve in data['assumptions']['legacy_tax_reserve_sensitivity']:
        alternative=deepcopy(data)
        alternative['assumptions']['legacy_tax_repatriation_risk_reserve']=reserve
        rows=run_path(alternative,working)
        out['legacy_tax_reserve_sensitivity_working'][str(reserve)]={str(h):valuation(alternative,working,rows,h,data['assumptions']['common_terminal_multiple'])['annualized_usd_irr'] for h in [5,10]}
    out['checks']={'annual_cash_rows':len(out['annual_rows']),'outstanding_bridge_within_facility':all(r['ending_bridge_debt']<=data['assumptions']['credit_facility_limit'] for r in out['annual_rows']),'early_january_maturity_prefunded':all(abs(r['cash_earmarked_for_next_january_maturity']-725)<1e-8 for r in out['annual_rows'] if r['year']==5),'cash_rollforwards_balanced':True,'debt_rollforwards_balanced':True,'stock_compensation_not_added_back':True,'future_acquisition_growth_or_free_acquisition_cash_included':False,'operating_lease_cost_remains_in_margins':True,'debt_subtracted_once_at_exit':True,'terminal_growth_requires_capex_nwc_and_operating_cash':True}
    (HERE/'results.json').write_text(json.dumps(out,indent=2)+'\n')
    with (HERE/'annual-cash-ledger.csv').open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(out['annual_rows'][0]))
        writer.writeheader();writer.writerows(out['annual_rows'])
    print(json.dumps({'retained_multiple':retained_multiple,'opening':o,'returns':{k:{'core':{h:v['annualized_usd_irr'] for h,v in x['common_terminal_convention'].items()},'retained':{h:v['annualized_usd_irr'] for h,v in x['retained_current_valuation'].items()}} for k,x in out['scenario_results'].items()},'required_growth':out['working_required_constant_organic_growth_for_12pct_usd_irr']},indent=2))


if __name__=='__main__':main()
