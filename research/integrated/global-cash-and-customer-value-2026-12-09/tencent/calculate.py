"""Tencent cash-budget feasibility and valuation conditions. No network or trades."""
from __future__ import annotations

import copy
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def total(*values: float) -> float:
    return math.fsum(values)


def irr(flows: list[float]) -> float | None:
    if not any(x > 0 for x in flows[1:]):
        return None
    low, high = -0.999, 10.0
    def npv(rate: float) -> float:
        return math.fsum(v / (1.0 + rate) ** i for i, v in enumerate(flows))
    while npv(high) > 0 and high < 1e6:
        high *= 2
    if npv(low) * npv(high) > 0:
        return None
    for _ in range(160):
        middle = (low + high) / 2
        if npv(middle) > 0:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def base_values(inp: dict) -> dict:
    r, a, fx = inp['reported'], inp['assumptions'], inp['reference_fx']
    hkd_per_cny = fx['HKD_per_EUR'] / fx['CNY_per_EUR']
    cny_per_usd = fx['CNY_per_EUR'] / fx['USD_per_EUR']
    oct_debt = total(r['october_notes_cny'], r['october_notes_usd'] * cny_per_usd)
    cash_all = total(r['september_cash_and_equivalents'], r['september_term_deposits_and_other_treasury_assets'])
    current_cash = total(cash_all, -r['september_noncurrent_term_deposits'], oct_debt * (1-a['october_issue_cost_fraction']), -a['post_september_net_cash_use_bridge'], -a['ring_fenced_liquidity_allowance'])
    debt = total(r['september_bank_debt_current'], r['september_bank_debt_noncurrent'], r['september_notes'], oct_debt)
    shares = total(r['issued_shares_billion_20261204'],r['november_outstanding_options_billion'],r['september_outstanding_awards_billion'])
    revenue = total(r['revenue_fy2025'],-r['revenue_9m2025'],r['revenue_9m2026'])
    ebitda = total(r['adjusted_ebitda_fy2025'],-r['adjusted_ebitda_9m2025'],r['adjusted_ebitda_9m2026'])
    bond = list(a['older_bond_principal_by_year'])
    bond[9] = total(r['june_notes_usd_due2036'],r['tencent_music_notes_usd_due2036'],r['october_notes_usd_due2036']) * cny_per_usd + total(r['june_notes_cny_due2036'],r['october_notes_cny_due2036'])
    bank = [r['september_bank_debt_current']] + [a['bank_noncurrent_principal_years_2_5_each']]*4 + [0.0]*5
    principal = [total(x,y) for x,y in zip(bank,bond)]
    portfolio = total(r['september_listed_investments_attributable_fair_value']*a['listed_portfolio_residual_fraction'],r['september_unlisted_investments_attributable_book_value']*a['unlisted_portfolio_residual_fraction'])
    reserve = max(a['operating_cash_reserve_minimum'],revenue*a['operating_cash_reserve_fraction_of_revenue'])
    equity = shares*inp['price_hkd']/hkd_per_cny
    analytic_ev = (equity+debt-max(0,current_cash-reserve)-portfolio)/(1-a['nci_terminal_fraction_of_operating_enterprise_value'])
    current_multiple = analytic_ev/(ebitda-revenue*0.01)
    return dict(hkd_per_cny=hkd_per_cny,cny_per_usd=cny_per_usd,october_debt=oct_debt,opening_current_available_cash=current_cash,opening_noncurrent_term_deposit=r['september_noncurrent_term_deposits'],opening_debt=debt,opening_shares=shares,ttm_revenue=revenue,ttm_adjusted_ebitda=ebitda,principal=principal,portfolio=portfolio,current_analytical_cash_ebitda_multiple=current_multiple,opening_equity_proxy=equity)


def terminal(inp: dict, b: dict, path: dict, row: dict, horizon: int, mode: str) -> dict:
    a = inp['assumptions']
    g = path['terminal_cash_growth']
    rev = row['revenue']*(1+g)
    eb = rev*row['cash_ebitda_margin']
    tax = rev*path['cash_operating_tax_fraction']
    lease = rev*path['lease_cash_fraction']
    content = rev*path['media_content_cash_fraction']
    next_budget = path['cash_capex_budget_by_year'][horizon] if horizon < 10 else 0
    capex = max(row['cash_capex']*(1+g), next_budget, rev*path['cash_capex_floor_fraction'])
    wc = (rev-row['revenue'])*path['incremental_working_capital_fraction']
    prepay = row['net_new_compute_prepayments']*(1+g)
    new_investments = row['discretionary_investment_cash']*(1+g)
    forward_reserve = max(a['operating_cash_reserve_minimum'],rev*a['operating_cash_reserve_fraction_of_revenue'])
    incremental_reserve = max(0,forward_reserve-row['operating_reserve'])
    fcff = total(eb,-tax,-lease,-content,-capex,-wc,-prepay,-new_investments,-incremental_reserve)
    if mode == 'funded_cash':
        enterprise = max(0,fcff)*path['terminal_cash_multiple']
        multiple = path['terminal_cash_multiple']
    elif mode == 'scenario_cash_ebitda':
        multiple = path['terminal_core_cash_ebitda_multiple']
        enterprise = (eb-lease)*multiple
    else:
        multiple = b['current_analytical_cash_ebitda_multiple']
        enterprise = (eb-lease)*multiple
    nci = enterprise*a['nci_terminal_fraction_of_operating_enterprise_value']
    surplus = max(0,row['cash_end']-row['operating_reserve'])
    equity = max(0,total(enterprise,-row['debt_end'],-nci,surplus,b['portfolio']))
    return dict(mode=mode,forward_revenue=rev,forward_cash_ebitda=eb,forward_cash_tax=tax,forward_content_cash=content,forward_lease_cash=lease,forward_cash_capex=capex,forward_net_compute_prepayment=prepay,forward_incremental_working_capital=wc,forward_operating_reserve=forward_reserve,incremental_operating_cash_reserve=incremental_reserve,forward_discretionary_investment_cash=new_investments,forward_funded_unlevered_cash=fcff,terminal_multiple=multiple,operating_enterprise_value=enterprise,nci_value_claim=nci,remaining_debt=row['debt_end'],retained_cash_above_reserve=surplus,discounted_investment_portfolio=b['portfolio'],common_equity=equity,terminal_hkd_per_share=equity/row['shares_end']*b['hkd_per_cny'])


def run_path(inp: dict, name: str, modifications: dict | None = None) -> dict:
    inp = copy.deepcopy(inp)
    if modifications:
        for key,value in modifications.get('assumptions',{}).items():
            inp['assumptions'][key] = value
    b = base_values(inp)
    a = inp['assumptions']
    p = copy.deepcopy(a['scenarios'][name])
    if modifications:
        p.update(modifications.get('path',{}))
    cash,debt,shares,prev_rev = b['opening_current_available_cash'],b['opening_debt'],b['opening_shares'],b['ttm_revenue']
    if modifications and modifications.get('share_convention') == 'issued_only':
        shares = inp['reported']['issued_shares_billion_20261204']
    if modifications and modifications.get('share_convention') == 'q3_weighted':
        shares = inp['reported']['q3_diluted_weighted_shares_billion']
    principal = list(b['principal'])
    if modifications and modifications.get('accelerate_bank'):
        principal[1] = total(principal[1],3*a['bank_noncurrent_principal_years_2_5_each'])
        for j in [2,3,4]: principal[j] -= a['bank_noncurrent_principal_years_2_5_each']
    refinancing = (modifications or {}).get('refinancing')
    refinancing_cash = [0.0]*10
    refinancing_fees = [0.0]*10
    refinancing_outstanding = 0.0
    refinancing_maturity_year = None
    if refinancing:
        j=refinancing['year']-1
        refinancing_cash[j]=refinancing['principal']
        refinancing_fees[j]=refinancing['principal']*refinancing['issue_fee']
        refinancing_maturity_year=refinancing['year']+refinancing['term_years']
        if refinancing_maturity_year<=10:
            principal[refinancing_maturity_year-1]+=refinancing['principal']
    rows=[]
    failure=None
    for t in range(1,11):
        i=t-1
        revenue=prev_rev*(1+p['growth_by_year'][i])
        shares_end=shares*(1+a['future_equity_award_dilution'])
        eb=revenue*p['cash_ebitda_margin_by_year'][i]
        tax=revenue*p['cash_operating_tax_fraction']
        lease=revenue*p['lease_cash_fraction']
        content=revenue*p['media_content_cash_fraction']
        capex=max(p['cash_capex_budget_by_year'][i],revenue*p['cash_capex_floor_fraction'])
        wc=(revenue-prev_rev)*p['incremental_working_capital_fraction']
        prepay=p['net_compute_prepayment_by_year'][i]
        investment=p['discretionary_investment_cash_by_year'][i]
        refinancing_interest_spread = refinancing_outstanding*(refinancing['coupon']-a['cash_interest_on_debt']) if refinancing else 0.0
        interest_paid=total(debt*a['cash_interest_on_debt'],refinancing_interest_spread)
        interest_received=max(0,cash)*a['cash_interest_on_liquidity']
        net_interest_after_tax=(interest_received-interest_paid)*(1-a['cash_interest_tax_rate'])
        minority_cash=a['minority_cash_dividend_start']*revenue/b['ttm_revenue']
        unlevered=total(eb,-tax,-lease,-content,-capex,-wc,-prepay,-investment)
        owner_cash=total(unlevered,net_interest_after_tax,-minority_cash)
        release=b['opening_noncurrent_term_deposit'] if t==a['noncurrent_term_deposit_release_year'] else 0.0
        principal_paid=min(debt,principal[i])
        other_claims=a['opening_other_claims_payment'] if t==a['other_claims_payment_year'] else 0.0
        new_borrowing=refinancing_cash[i]
        refinancing_fee=refinancing_fees[i]
        before_dividend=total(cash,owner_cash,release,new_borrowing,-refinancing_fee,-principal_paid,-other_claims)
        reserve=max(a['operating_cash_reserve_minimum'],revenue*a['operating_cash_reserve_fraction_of_revenue'])
        next_principal=max(0,total(principal[t],-refinancing_cash[t])) if t<10 else 0.0
        required_reserve=total(reserve,next_principal)
        desired_dps=a['desired_ordinary_dps_hkd_start']*(1+a['desired_dps_growth'])**i
        desired_distribution=max(desired_dps*shares_end/b['hkd_per_cny'],max(0,owner_cash)*a['desired_payout_fraction_of_positive_owner_cash'])
        ordinary_distribution=min(desired_distribution,max(0,before_dividend-required_reserve))
        cash_end=before_dividend-ordinary_distribution
        row=dict(scenario=name,year=t,planning_year=2026+t,revenue=revenue,growth=p['growth_by_year'][i],cash_ebitda_margin=p['cash_ebitda_margin_by_year'][i],cash_ebitda=eb,cash_operating_tax=tax,cash_capex=capex,media_content_cash=content,lease_cash=lease,incremental_working_capital=wc,net_new_compute_prepayments=prepay,discretionary_investment_cash=investment,unlevered_cash_after_investment=unlevered,cash_interest_paid=interest_paid,cash_interest_received=interest_received,net_interest_after_tax=net_interest_after_tax,minority_cash_dividends=minority_cash,common_owner_cash_before_principal=owner_cash,cash_begin=cash,noncurrent_deposit_release=release,principal_payment=principal_paid,new_borrowing=new_borrowing,refinancing_issue_fee=refinancing_fee,refinancing_interest_spread=refinancing_interest_spread,opening_other_claims_payment=other_claims,debt_begin=debt,debt_end=total(debt,-principal_paid,new_borrowing),shares_begin=shares,shares_end=shares_end,desired_ordinary_distribution=desired_distribution,ordinary_distribution=ordinary_distribution,ordinary_hkd_per_share=ordinary_distribution/shares_end*b['hkd_per_cny'],cash_end=cash_end,operating_reserve=reserve,next_year_principal_reserve=next_principal,total_required_reserve=required_reserve,reserve_headroom=cash_end-required_reserve)
        rows.append(row)
        if before_dividend < required_reserve-1e-9:
            failure=dict(year=t,planning_year=2026+t,additional_cash_required=required_reserve-before_dividend,cash_before_distribution=before_dividend,operating_reserve=reserve,next_year_principal_reserve=next_principal,reason='Operating plus next-year maturity reserve policy breached before any ordinary distribution. This is not an assertion of legal default. No funding beyond the explicitly stated borrowing assumptions, and no asset sale or new equity.')
            break
        cash,debt,shares,prev_rev=cash_end,row['debt_end'],shares_end,revenue
        refinancing_outstanding+=new_borrowing
        if t==refinancing_maturity_year:
            refinancing_outstanding-=refinancing['principal']
    horizons={}
    for h in [5,10]:
        if failure and failure['year']<=h:
            horizons[str(h)]=dict(status='FUNDING_POLICY_FAILURE',irr=None,reason=failure)
            continue
        row=rows[h-1]
        variants={}
        for mode in ['funded_cash','scenario_cash_ebitda','current_analytical_cash_ebitda']:
            term=terminal(inp,b,p,row,h,mode)
            flows=[-inp['price_hkd']*(1+inp['conventions']['entry_cost'])]+[r['ordinary_hkd_per_share'] for r in rows[:h]]
            net_sale=term['terminal_hkd_per_share']*(1-inp['conventions']['exit_cost'])
            flows[-1]+=net_sale
            variants[mode]=dict(irr=irr(flows),terminal=term,cash_flows_hkd_per_share=flows,net_terminal_receipt_share_of_undiscounted_positive_receipts=net_sale/math.fsum(flows[1:]),conditional_max_entry_hkd={str(rate):math.fsum(v/(1+rate)**t for t,v in enumerate(flows[1:],1))/(1+inp['conventions']['entry_cost']) for rate in a['return_sensitivities']})
        horizons[str(h)]=dict(status='FUNDED_UNDER_ASSUMPTIONS',variants=variants)
    return dict(name=name,opening=b,modifications=modifications or {},funding_failure=failure,completed_annual_rows=len(rows) if not failure else len(rows)-1,partial_failure_row_included=bool(failure),rows=rows,horizons=horizons)


def calculate(inp: dict) -> dict:
    r=inp['reported']
    base=base_values(inp)
    paths={n:run_path(inp,n) for n in inp['assumptions']['scenarios']}
    sensitivities={
        'working_issued_only_denominator':run_path(inp,'working',{'share_convention':'issued_only'}),
        'working_q3_weighted_denominator':run_path(inp,'working',{'share_convention':'q3_weighted'}),
        'working_earliest_noncurrent_bank_maturity':run_path(inp,'working',{'accelerate_bank':True}),
        'working_larger_unobserved_cash_use':run_path(inp,'working',{'assumptions':{'post_september_net_cash_use_bridge':100.0}}),
        'working_no_portfolio_residual':run_path(inp,'working',{'assumptions':{'listed_portfolio_residual_fraction':0.0,'unlisted_portfolio_residual_fraction':0.0}}),
        'working_30bn_extra_annual_compute_cash':run_path(inp,'working',{'path':{'net_compute_prepayment_by_year':[70,50,50,50,50,50,50,50,50,50]}}),
        'working_flat_2027_cash_capex_floor':run_path(inp,'working',{'path':{'cash_capex_budget_by_year':[max(260,x) for x in inp['assumptions']['scenarios']['working']['cash_capex_budget_by_year']]}}),
        'working_capital_allocation_flexibility':run_path(inp,'working',{'assumptions':{'listed_portfolio_residual_fraction':0.80,'unlisted_portfolio_residual_fraction':0.60},'path':{'discretionary_investment_cash_by_year':[0]*10},'refinancing':{'year':1,'principal':88.722,'term_years':5,'coupon':0.045,'issue_fee':0.01}}),
        'working_sticky_capex_no_discretionary_distributions_or_investments':run_path(inp,'working',{'assumptions':{'desired_ordinary_dps_hkd_start':0,'desired_payout_fraction_of_positive_owner_cash':0},'path':{'cash_capex_budget_by_year':[max(260,x) for x in inp['assumptions']['scenarios']['working']['cash_capex_budget_by_year']],'discretionary_investment_cash_by_year':[0]*10}}),
        'working_25pct_lower_capex_budget_with_16pct_revenue_floor':run_path(inp,'working',{'path':{'cash_capex_budget_by_year':[x if i<2 else x*0.75 for i,x in enumerate(inp['assumptions']['scenarios']['working']['cash_capex_budget_by_year'])]}}),
        'working_25pct_lower_capex_from_year3':run_path(inp,'working',{'path':{'cash_capex_budget_by_year':[x if i<2 else x*0.75 for i,x in enumerate(inp['assumptions']['scenarios']['working']['cash_capex_budget_by_year'])],'cash_capex_floor_fraction':0.12}})
    }
    return dict(schema_version=1,assessment_date=inp['assessment_date'],units=inp['unit'],currency=inp['currency'],classification='DEPENDENT_UNWEIGHTED_FUNDING_AND_VALUATION_CONDITIONS_NOT_INDEPENDENT_ALPHA_TRIALS',reported_arithmetic=dict(ttm_revenue=base['ttm_revenue'],ttm_adjusted_ebitda=base['ttm_adjusted_ebitda'],q3_reported_fcf_bridge=total(r['q3_cfo'],-r['q3_cash_capex'],-r['q3_media_content_cash'],-r['q3_lease_principal_cash']),q3_compute_prepayment_difference=total(r['q3_fcf_ex_compute_prepayment'],-r['q3_reported_fcf']),q2_compute_prepayment_difference=total(r['q2_fcf_ex_compute_prepayment'],-r['q2_reported_fcf']),q2_plus_q3_compute_prepayment_outflows=total(r['q3_fcf_ex_compute_prepayment'],-r['q3_reported_fcf'],r['q2_fcf_ex_compute_prepayment'],-r['q2_reported_fcf']),q3_new_ai_operating_profit_difference=total(r['q3_non_ifrs_operating_profit_ex_new_ai'],-r['q3_non_ifrs_operating_profit'])),paths=paths,sensitivities=sensitivities)


def main() -> None:
    inp=json.loads((ROOT/'inputs.json').read_text())
    out=calculate(inp)
    (ROOT/'results.json').write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    rows=[r for p in out['paths'].values() for r in p['rows']]
    with (ROOT/'annual-ledger.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
    summary={n:{'failure':p['funding_failure'],'horizons':{h:({m:v['irr'] for m,v in x['variants'].items()} if x['status']=='FUNDED_UNDER_ASSUMPTIONS' else x['status']) for h,x in p['horizons'].items()}} for n,p in out['paths'].items()}
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
