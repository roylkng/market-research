#!/usr/bin/env python3
"""CAMS funded cash scenarios, research begun 28 November 2026.

Standard library only. INR crore, shares crore, prices INR. This model does not
retrieve prices or overwrite source evidence. Scenarios are analyst assumptions,
not forecasts with assigned probabilities. Run to print reproducible JSON.
"""
import json
from copy import deepcopy

PRICE = 740.0
ISSUED_SHARES = 24.8418378  # 30 September, not an exact 27 November count
Q2_DILUTED_CLAIM_PROXY = 131.4922 / 5.27  # rounded reported EPS, weighted period proxy
SHARES = 25.0  # conservative rounded starting claims, before future annual dilution
TTM = {
    'revenue_cr': 1516.249 - 730.8898 + 809.4952,
    'owner_pat_cr': 476.0057 - 224.0336 + 259.5081,
    'cfo_cr': 584.2614 - 324.3426 + 253.614,
    'cash_before_wc_before_tax_cr': 705.5942 - 335.5455 + 382.9172,
    'cash_tax_cr': 164.0401 - 82.5036 + 84.6684,
    'all_ppe_software_capex_cr': 140.5483 - 52.956 + 73.7459,
    'lease_principal_cr': 33.2211 - 15.7959 + 17.0722,
    'lease_interest_cr': 6.9391 - 3.7552 + 2.8579,
    'borrowing_interest_cr': 0.0193 + 0.0134,
    'cash_dividends_cr': 304.5274 - 148.4243 + 161.3562,
}
TTM['selected_cash_cr'] = TTM['cfo_cr'] - sum(TTM[k] for k in
    ['all_ppe_software_capex_cr','lease_principal_cr','lease_interest_cr','borrowing_interest_cr'])
TTM['pre_wc_after_tax_cash_cr'] = TTM['cash_before_wc_before_tax_cr'] - TTM['cash_tax_cr']
TTM['pre_wc_after_tax_cash_margin'] = TTM['pre_wc_after_tax_cash_cr'] / TTM['revenue_cr']
TTM['pre_wc_after_tax_after_capex_and_leases_cr'] = TTM['pre_wc_after_tax_cash_cr'] - sum(TTM[k] for k in
    ['all_ppe_software_capex_cr','lease_principal_cr','lease_interest_cr','borrowing_interest_cr'])

BASE = dict(
    # FY26 reported weights applied to TTM total as a dated approximation.
    revenue_weights=[0.74,0.12,0.14],
    asset_growth_y1=0.12, asset_growth_later=0.12,
    fee_yield_change_y1=-0.03, fee_yield_change_later=-0.03,
    other_mf_growth_y1=0.08, other_mf_growth_later=0.08,
    non_mf_growth_y1=0.18, non_mf_growth_later=0.18,
    after_tax_pre_wc_margin_y1=TTM['pre_wc_after_tax_cash_margin'],
    after_tax_pre_wc_margin_y5=0.375,
    capex_revenue_ratio_first3=0.10, capex_revenue_ratio_later=0.08,
    annual_capex_floor_cr=161.3382,
    lease_cash_y1_cr=(TTM['lease_principal_cr']+TTM['lease_interest_cr'])*1.04,
    lease_growth=0.04, incremental_wc_ratio=0.10,
    first_year_collection_shock_cr=0.0, annual_extra_cloud_cash_cr=0.0,
    acquisition_jv_budget_y1_cr=22.0, acquisition_jv_budget_growth=0.05,
    minority_cash_reserve_y1_cr=1.0, minority_reserve_growth=0.15,
    annual_dilution=0.005, opening_excess_treasury_cr=640.0,
    cash_payout_ratio=0.75, exit_owner_cash_multiple=25.0,
    terminal_cash_realization=1.0,
)
SCENARIOS = {
    'adverse': dict(BASE,asset_growth_y1=-0.10,asset_growth_later=0.06,
        fee_yield_change_y1=-0.05,fee_yield_change_later=-0.03,
        other_mf_growth_y1=0.0,other_mf_growth_later=0.04,
        non_mf_growth_y1=0.10,non_mf_growth_later=0.12,
        after_tax_pre_wc_margin_y1=0.33,after_tax_pre_wc_margin_y5=0.35,
        capex_revenue_ratio_first3=0.12,capex_revenue_ratio_later=0.10,
        lease_growth=0.06,incremental_wc_ratio=0.20,
        first_year_collection_shock_cr=35.0,
        acquisition_jv_budget_y1_cr=30.0,annual_dilution=0.01,
        opening_excess_treasury_cr=500.0,exit_owner_cash_multiple=20.0),
    'base': BASE,
    'favorable': dict(BASE,asset_growth_y1=0.16,asset_growth_later=0.16,
        fee_yield_change_y1=-0.02,fee_yield_change_later=-0.02,
        other_mf_growth_y1=0.12,other_mf_growth_later=0.12,
        non_mf_growth_y1=0.22,non_mf_growth_later=0.22,
        after_tax_pre_wc_margin_y1=0.38,after_tax_pre_wc_margin_y5=0.40,
        capex_revenue_ratio_first3=0.10,capex_revenue_ratio_later=0.07,
        incremental_wc_ratio=0.08,exit_owner_cash_multiple=30.0),
}

def npv(rate, flows):
    return sum(v / (1+rate)**t for t,v in enumerate(flows))

def irr(flows):
    lo,hi=-0.9999,10.0
    if npv(lo,flows)*npv(hi,flows)>0:
        return None
    for _ in range(150):
        m=(lo+hi)/2
        if npv(m,flows)>0:lo=m
        else:hi=m
    return (lo+hi)/2

def run(params, horizon=10, price=PRICE):
    p=deepcopy(params)
    groups=[TTM['revenue_cr']*w for w in p['revenue_weights']]
    retained=p['opening_excess_treasury_cr']
    flows=[-price]
    rows=[]
    for y in range(1,horizon+1):
        suffix='y1' if y==1 else 'later'
        prior=sum(groups)
        groups[0]*=(1+p['asset_growth_'+suffix])*(1+p['fee_yield_change_'+suffix])
        groups[1]*=(1+p['other_mf_growth_'+suffix])
        groups[2]*=(1+p['non_mf_growth_'+suffix])
        rev=sum(groups)
        progress=min((y-1)/4,1)
        margin=p['after_tax_pre_wc_margin_y1']*(1-progress)+p['after_tax_pre_wc_margin_y5']*progress
        pre_wc_cash=rev*margin
        capex=max(p['annual_capex_floor_cr'],rev*p['capex_revenue_ratio_first3' if y<=3 else 'capex_revenue_ratio_later'])
        lease=p['lease_cash_y1_cr']*(1+p['lease_growth'])**(y-1)
        # No assumed working-capital release in the adverse revenue contraction.
        wc=max(0.0,rev-prior)*p['incremental_wc_ratio']
        if y==1:wc+=p['first_year_collection_shock_cr']
        acq=p['acquisition_jv_budget_y1_cr']*(1+p['acquisition_jv_budget_growth'])**(y-1)
        minority=p['minority_cash_reserve_y1_cr']*(1+p['minority_reserve_growth'])**(y-1)
        cash=pre_wc_cash-capex-lease-wc-acq-minority-p['annual_extra_cloud_cash_cr']
        dividend=max(0.0,cash*p['cash_payout_ratio'])
        retained+=cash-dividend
        shares=SHARES*(1+p['annual_dilution'])**y
        rows.append(dict(year=y,revenue_cr=rev,asset_linked_mf_revenue_cr=groups[0],
            other_mf_revenue_cr=groups[1],non_mf_revenue_cr=groups[2],
            after_tax_pre_wc_margin=margin,after_tax_pre_wc_cash_cr=pre_wc_cash,
            all_capex_cr=capex,lease_cash_cr=lease,incremental_wc_cash_cr=wc,
            acquisition_jv_budget_cr=acq,minority_cash_reserve_cr=minority,
            extra_cloud_cash_cr=p['annual_extra_cloud_cash_cr'],owner_cash_cr=cash,
            dividend_cr=dividend,dividend_per_share=dividend/shares,
            retained_cash_cr=retained,diluted_shares_cr=shares))
        flows.append(dividend/shares)
    terminal_business=max(0,rows[-1]['owner_cash_cr'])*p['exit_owner_cash_multiple']
    terminal_cash=retained*p['terminal_cash_realization']
    exit_price=(terminal_business+terminal_cash)/rows[-1]['diluted_shares_cr']
    flows[-1]+=exit_price
    values={str(int(r*100)):npv(r,[0]+flows[1:]) for r in [0.08,0.10,0.12]}
    return dict(horizon_years=horizon,parameters=p,years=rows,
        revenue_cagr=(rows[-1]['revenue_cr']/TTM['revenue_cr'])**(1/horizon)-1,
        equity_cash_flows_per_share=flows,implied_annual_return=irr(flows),
        value_at_return_preferences_inr=values,terminal_price_inr=exit_price,
        terminal_business_value_cr=terminal_business,terminal_cash_value_cr=terminal_cash,
        terminal_business_share_of_pv_at_10pct=(terminal_business/rows[-1]['diluted_shares_cr']/1.1**horizon)/values['10'],
        maximum_funding_shortfall_cr=max(0,-min(r['retained_cash_cr'] for r in rows)))

def required_parameter(parameter,rate,horizon,low,high):
    def f(v):return npv(rate,run(dict(BASE,**{parameter:v}),horizon)['equity_cash_flows_per_share'])
    if f(low)*f(high)>0:return None
    for _ in range(100):
        mid=(low+high)/2
        if f(mid)>0:high=mid
        else:low=mid
    return (low+high)/2

def calculate():
    scenarios={s:{str(h):run(p,h) for h in [5,10]} for s,p in SCENARIOS.items()}
    sensitivities={}
    variants={
        'terminal_cash_multiple_20':dict(BASE,exit_owner_cash_multiple=20),
        'terminal_cash_multiple_30':dict(BASE,exit_owner_cash_multiple=30),
        'terminal_cash_multiple_35':dict(BASE,exit_owner_cash_multiple=35),
        'terminal_cash_multiple_40':dict(BASE,exit_owner_cash_multiple=40),
        'capex_10pct_of_revenue_all_years':dict(BASE,capex_revenue_ratio_later=0.10),
        'extra_cloud_cash_20cr_each_year':dict(BASE,annual_extra_cloud_cash_cr=20),
        'fee_erosion_5pct_all_years':dict(BASE,fee_yield_change_y1=-0.05,fee_yield_change_later=-0.05),
        'no_post_tax_margin_improvement':dict(BASE,after_tax_pre_wc_margin_y5=TTM['pre_wc_after_tax_cash_margin']),
        'non_mf_growth_12pct':dict(BASE,non_mf_growth_y1=0.12,non_mf_growth_later=0.12),
        'opening_treasury_500':dict(BASE,opening_excess_treasury_cr=500),
        'annual_dilution_1pct':dict(BASE,annual_dilution=0.01),
        'zero_acquisition_spend':dict(BASE,acquisition_jv_budget_y1_cr=0),
        'terminal_retained_cash_realized_75pct':dict(BASE,terminal_cash_realization=0.75),
        'full_cash_payout':dict(BASE,cash_payout_ratio=1.0),
    }
    for name,p in variants.items():
        sensitivities[name]={str(h):{'implied_annual_return':run(p,h)['implied_annual_return'],
            'value_at_10pct_inr':run(p,h)['value_at_return_preferences_inr']['10']} for h in [5,10]}
    reverse={str(h):{str(int(r*100)):{
        'required_terminal_cash_multiple':required_parameter('exit_owner_cash_multiple',r,h,0,100),
        'required_after_tax_pre_wc_margin_by_year5':required_parameter('after_tax_pre_wc_margin_y5',r,h,0.1,0.75),
    } for r in [0.08,0.10,0.12]} for h in [5,10]}
    return {'price_inr':PRICE,'issued_shares_cr_at_sep30':ISSUED_SHARES,
        'q2_diluted_claim_proxy_cr':Q2_DILUTED_CLAIM_PROXY,'starting_diluted_claim_assumption_cr':SHARES,
        'share_anchor_date':'2026-09-30',
        'ttm_ending_sep2026':TTM,'scenarios':scenarios,'sensitivity':sensitivities,'reverse':reverse,
        'base_values_covering_both_5_and_10year_horizons_inr':{
            str(r):min(scenarios['base'][str(h)]['value_at_return_preferences_inr'][str(r)] for h in [5,10]) for r in [8,10,12]},
        'notes':['Treasury investment income excluded from operating cash. Opening and retained cash credited once at exit.',
          'Full future leases deducted. Lease debt is not subtracted a second time.',
          'Stock compensation is handled by dilution. No repeated cash expense deduction or assumed option exercise inflow.',
          'Cloud commitments are included in operating and capital budgets. Extra20 stress is incremental only.',
          'Capex ratio improvement after year3 is an assumption, not a company promise.',
          'Annual acquisition and minority allowances are assumptions, not full subsidiary valuation.',
          'No probabilities assigned. Returns exclude investor taxes, fees, transaction costs and currency conversion.']}

if __name__=='__main__':
    print(json.dumps(calculate(),indent=2))
