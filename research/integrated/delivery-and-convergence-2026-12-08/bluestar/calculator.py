"""Blue Star cash-funded scenario calculator. Standard library only, Python3.12.14.

All values INR crore unless labelled. Inputs are assumptions, not probabilities.
No script execution may replace an earlier draft without its exact-byte archive.
"""
from __future__ import annotations
import csv
import json
import math
import platform
import sys
from pathlib import Path


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def core(data):
    h, b, c = data['historical'], data['opening_balance_sheet'], data['conventions']
    revenue = h['fy26_revenue'] + h['h1fy27_revenue'] - h['h1fy26_revenue']
    ebitda = h['fy26_ebitda_before_exceptionals_ex_other_income'] + h['h1fy27_ebitda_before_exceptionals_ex_other_income'] - h['h1fy26_ebitda_before_exceptionals_ex_other_income']
    leases = h['fy26_cash_lease_payments'] + h['h1fy27_cash_lease_payments'] - h['h1fy26_cash_lease_payments']
    normal_ebitda = ebitda - leases - c['warranty_release_normalization_assumption']
    liquidity_gross = b['cash_and_equivalents'] + b['current_fvtpl_investments']
    liquidity = b['cash_and_equivalents'] + b['current_fvtpl_investments'] * (1-c['investment_haircut_fraction'])
    reserve = c['cash_reserve_fraction_of_revenue']*revenue
    wc = b['inventory'] + b['receivables'] + b['contract_assets_current'] + b['contract_assets_noncurrent'] - b['trade_payables'] - b['contract_liabilities_current'] - b['contract_liabilities_noncurrent']
    shares_cr = data['security']['issued_shares']/1e7
    market_cap = shares_cr*data['reference_price_inr']
    current_ev = market_cap + b['gross_financial_borrowings'] + b['noncontrolling_book_claim'] - max(liquidity-reserve,0)
    return dict(revenue=revenue,ebitda=ebitda,lease_cash=leases,normalized_postlease_ebitda=normal_ebitda,opening_core_working_capital=wc,opening_core_wc_fraction=wc/revenue,opening_gross_liquidity=liquidity_gross,opening_haircut_liquidity=liquidity,opening_operating_reserve=reserve,shares_cr=shares_cr,market_cap=market_cap,current_enterprise_value=current_ev,retained_current_terminal_multiple=current_ev/normal_ebitda)


def simulate(data, scenario, joint=False):
    b,c = data['opening_balance_sheet'],data['conventions']
    q=core(data)
    revenue,wc,cash,debt=q['revenue'],q['opening_core_working_capital'],q['opening_haircut_liquidity'],b['gross_financial_borrowings']
    if joint:
        cash=b['cash_and_equivalents']+b['current_fvtpl_investments']*(1-c['joint_stress']['investment_haircut_fraction'])
    rows=[]
    strategic_backlog=0.0
    for y in range(1,11):
        oldrev=revenue
        g=scenario['growth'][y-1]
        margin=scenario['ebitda_margin'][y-1]
        wc_fraction=scenario['working_capital_fraction'][y-1]
        lease_fraction=scenario['cash_lease_fraction']
        interest_rate=c['financial_interest_rate']
        claim=scenario['other_claim_cash'][y-1]
        floor=b['fy26_capital_contract_commitments'] if y==1 else 0.0
        if joint and y==1:
            stress=c['joint_stress']
            g,margin,wc_fraction=stress['first_year_growth'],stress['first_year_ebitda_margin'],stress['first_year_wc_fraction']
            lease_fraction,interest_rate=stress['first_year_lease_fraction'],stress['first_year_interest_rate']
            claim,floor=stress['first_year_claim_cash'],stress['first_year_committed_capital_floor']
        delayed_revenue_loss=strategic_backlog*c.get('next_year_revenue_loss_per_strategic_capital_deferred',0)
        revenue=oldrev*(1+g)-delayed_revenue_loss
        ebitda=revenue*margin
        lease=revenue*lease_fraction
        interest=debt*interest_rate
        da=revenue*c['nonlease_da_fraction_of_revenue']
        economic_pretax=ebitda-lease-da-interest
        tax=max(economic_pretax,0)*c['cash_tax_rate']
        economic_profit=economic_pretax-tax
        minority_cash=max(economic_profit,0)*c['minority_share_of_positive_cash_profit']
        wc_new=revenue*wc_fraction
        change_wc=wc_new-wc
        maintenance=revenue*scenario['maintenance_capex_fraction']
        growth_cap=max(revenue-oldrev,0)/scenario['incremental_sales_to_growth_capital'][y-1]
        strategic_planned=scenario['strategic_capital_cash'][y-1]
        strategic_catchup=strategic_backlog
        strategic=strategic_planned+strategic_catchup
        calculated_capital=maintenance+growth_cap+strategic
        capital=max(calculated_capital,floor)
        commitment_topup=capital-calculated_capital
        acquisition=b['qatar_acquisition_cash_cap'] if y==1 else 0.0
        operating_cash=ebitda-lease-interest-tax-change_wc-minority_cash
        owner_cash=operating_cash-capital-claim-acquisition
        debt_repayment=debt if y==1 else 0.0
        cash_before_distribution=cash+owner_cash-debt_repayment
        reserve=revenue*c['cash_reserve_fraction_of_revenue']
        gap=max(reserve-cash_before_distribution,0)
        deferred=0.0
        if gap>1e-8 and c.get('allow_optional_strategic_capital_deferral') and not joint:
            deferred=min(gap,strategic,max(capital-floor,0.0))
            strategic-=deferred
            capital-=deferred
            owner_cash+=deferred
            cash_before_distribution+=deferred
            gap=max(reserve-cash_before_distribution,0)
        strategic_backlog=deferred
        actual_cash_gap=max(-cash_before_distribution,0)
        cash_available=max(cash_before_distribution-reserve,0)
        desired_distribution=max(economic_profit-minority_cash,0)*c['cash_distribution_fraction_of_economic_profit']
        distribution=min(desired_distribution,cash_available) if gap<1e-8 else 0.0
        cash_end=cash_before_distribution-distribution
        debt_end=debt-debt_repayment
        r=dict(year=y,calendar_anniversary=2026+y,revenue=revenue,revenue_growth=g,ebitda_margin=margin,ebitda=ebitda,cash_lease_payments=lease,postlease_ebitda=ebitda-lease,nonlease_depreciation_amortization=da,financial_interest_cash=interest,cash_tax=tax,economic_profit_proxy=economic_profit,minority_cash=minority_cash,core_working_capital=wc_new,change_core_working_capital=change_wc,maintenance_capital=maintenance,growth_capital=growth_cap,strategic_capital=strategic,commitment_capital_topup=commitment_topup,total_capital_cash=capital,other_claim_cash=claim,acquisition_cash=acquisition,operating_cash_after_leases_interest_tax_wc=operating_cash,owner_cash_before_distribution_and_debt=owner_cash,opening_cash=cash,debt_repayment=debt_repayment,closing_financial_debt=debt_end,cash_before_distribution=cash_before_distribution,minimum_operating_cash_reserve=reserve,reserve_funding_gap=gap,actual_negative_cash_gap=actual_cash_gap,distribution=distribution,distribution_per_share=distribution/q['shares_cr'],closing_cash=cash_end,fully_funded=gap<1e-8,external_capital_assumed=0.0)
        r.update(strategic_capital_planned=strategic_planned,strategic_prior_deferral_catchup=strategic_catchup,strategic_capital_deferred=deferred,revenue_lost_to_prior_strategic_deferral=delayed_revenue_loss,realized_revenue_growth=revenue/oldrev-1)
        require(abs(cash_end-(cash+owner_cash-debt_repayment-distribution))<1e-7,'Cash bridge failed')
        require(distribution>=0 and capital>=maintenance,'Negative payout or unfunded maintenance')
        rows.append(r)
        cash,debt,wc=cash_end,debt_end,wc_new
        if gap>1e-8:
            break
    return rows


def npv_cash(flows, rate):
    return sum(v/(1+rate)**i for i,v in enumerate(flows))


def irr(flows):
    lo,hi=-0.9999,2.0
    if npv_cash(flows,lo)*npv_cash(flows,hi)>0:
        return None
    for _ in range(180):
        mid=(lo+hi)/2
        if npv_cash(flows,mid)>0:lo=mid
        else:hi=mid
    return (lo+hi)/2


def horizon_value(data, rows, multiple, horizon):
    q=core(data)
    if len(rows)<horizon or not all(r['fully_funded'] for r in rows[:horizon]):
        return dict(funded=False,reason='Operating reserve or cash breached without committed external finance',owner_irr=None,terminal_price=None,comparison_entry_prices=None)
    t=rows[horizon-1]
    excess_cash=max(t['closing_cash']-t['minimum_operating_cash_reserve'],0)
    minority_claim=data['opening_balance_sheet']['noncontrolling_book_claim']*t['revenue']/q['revenue']
    terminal_ev=t['postlease_ebitda']*multiple
    terminal_equity=terminal_ev+excess_cash-t['closing_financial_debt']-minority_claim
    terminal_price=terminal_equity/q['shares_cr']
    distributions=[r['distribution_per_share'] for r in rows[:horizon]]
    flows=[-data['reference_price_inr']]+distributions
    flows[-1]+=terminal_price
    entry={str(rate):sum(distributions[i-1]/(1+rate)**i for i in range(1,horizon+1))+terminal_price/(1+rate)**horizon for rate in data['conventions']['comparison_discount_rates']}
    required_mult={str(rate):(data['reference_price_inr']-sum(distributions[i-1]/(1+rate)**i for i in range(1,horizon+1)))*(1+rate)**horizon*q['shares_cr']/t['postlease_ebitda']-(excess_cash-t['closing_financial_debt']-minority_claim)/t['postlease_ebitda'] for rate in data['conventions']['comparison_discount_rates']}
    dilution=data['conventions']['hypothetical_annual_share_growth_stress']
    diluted_flows=[-data['reference_price_inr']]+[distributions[i-1]/(1+dilution)**i for i in range(1,horizon+1)]
    diluted_flows[-1]+=terminal_price/(1+dilution)**horizon
    return dict(funded=True,terminal_multiple=multiple,terminal_metric=t['postlease_ebitda'],terminal_enterprise_value=terminal_ev,terminal_equity_value=terminal_equity,terminal_excess_cash=excess_cash,terminal_minority_claim=minority_claim,terminal_price=terminal_price,total_distributions_per_share=sum(distributions),owner_irr=irr(flows),comparison_entry_prices=entry,required_terminal_multiple_for_comparison_rate=required_mult,hypothetical_annual_dilution_rate=dilution,diluted_owner_irr_stress=irr(diluted_flows),present_value_terminal_fraction_at_12pct=(terminal_price/(1.12**horizon))/entry['0.12'])


def reverse_growth(data, working, horizon, comparison_rate, multiple):
    """Constant revenue CAGR, interpolated working margins and WC, full funding retained.
    Scan all candidates and retain only funded candidates. No unfunded root is a valid answer.
    """
    grid=[]
    for k in range(0,601):
        g=k/1000
        candidate=dict(working,growth=[g]*10)
        rows=simulate(data,candidate)
        v=horizon_value(data,rows,multiple,horizon)
        if v['funded']:
            grid.append((g,v['comparison_entry_prices'][str(comparison_rate)]))
    crossing=next(((g,pv) for g,pv in grid if pv>=data['reference_price_inr']),None)
    return dict(horizon=horizon,comparison_rate=comparison_rate,terminal_multiple=multiple,constant_revenue_growth_grid_step=0.001,minimum_funded_growth_on_grid=crossing[0] if crossing else None,price_supported_at_crossing=crossing[1] if crossing else None,largest_funded_growth_on_grid=max((x[0] for x in grid),default=None),largest_funded_supported_price=max((x[1] for x in grid),default=None),interpretation='Working margins, WC and investment rules held, only growth replaced. No answer means the tested financed growth paths did not support price. Higher growth can worsen funding.')


def terminal_funding(data,scenario,rows,horizon):
    if len(rows)<horizon:
        return None
    c=data['conventions']
    t=rows[horizon-1]
    g=scenario['growth'][horizon] if horizon<10 else scenario['terminal_growth_funding_check']
    revenue=t['revenue']*(1+g)
    ebitda=revenue*t['ebitda_margin']
    lease=revenue*scenario['cash_lease_fraction']
    da=revenue*c['nonlease_da_fraction_of_revenue']
    profit=(ebitda-lease-da)*(1-c['cash_tax_rate'])
    tax=max(ebitda-lease-da,0)*c['cash_tax_rate']
    maintenance=revenue*scenario['maintenance_capex_fraction']
    growth_capital=(revenue-t['revenue'])/12.0
    strategic=(scenario['strategic_capital_cash'][horizon] if horizon<10 else scenario['strategic_capital_cash'][-1]*1.05)+t['strategic_capital_deferred']
    wc_growth=t['core_working_capital']*g
    reserve_growth=t['minimum_operating_cash_reserve']*g
    available=ebitda-lease-tax-maintenance-growth_capital-strategic-wc_growth-reserve_growth-max(profit,0)*c['minority_share_of_positive_cash_profit']
    implicit_pe=scenario['primary_terminal_multiple']*t['postlease_ebitda']/max((t['postlease_ebitda']-t['nonlease_depreciation_amortization'])*(1-c['cash_tax_rate']),1e-9)
    return dict(assumed_next_year_growth=g,next_year_revenue=revenue,maintenance_capital=maintenance,growth_capital=growth_capital,strategic_capital_including_backlog=strategic,additional_core_wc=wc_growth,additional_cash_reserve=reserve_growth,after_reinvestment_cash_before_distribution=available,positive_after_reinvestment_cash=available>=0,primary_implicit_operating_pe=implicit_pe,scope='One further operating year checks reinvestment capacity. It does not prove a perpetuity or validate the chosen terminal multiple.')


def bridges(data):
    h,b=data['historical'],data['opening_balance_sheet']
    other=h['h1fy27_mutual_fund_purchase_cash']-h['h1fy27_mutual_fund_sale_cash']+h['h1fy27_deposits_placed']-h['h1fy27_deposits_matured']-h['h1fy27_rent_received']
    netinvest=-h['h1fy27_capex_cash']+h['h1fy27_ppent_disposal_cash']-other+h['h1fy27_interest_received']
    cflow=h['h1fy27_open_cash_flow_cash']+h['h1fy27_cfo']+netinvest+h['h1fy27_financing_cash']+h['h1fy27_fx_cash']
    simple_net=b['cash_and_equivalents']+b['current_fvtpl_investments']-b['gross_financial_borrowings']
    require(abs(other-h['h1fy27_other_investing_outflow_ixbrl'])<1e-8,'Other investing bridge')
    require(abs(netinvest-h['h1fy27_investing_cash'])<1e-8,'Investing bridge')
    require(abs(cflow-h['h1fy27_close_cash_flow_cash'])<1e-8,'Closing cash bridge')
    require(abs(b['cash_and_equivalents']-b['overdraft_included_in_borrowings']-cflow)<1e-8,'Overdraft bridge')
    return dict(other_investing_outflow_reconciled=other,total_investing_cash_reconciled=netinvest,closing_cash_flow_cash_reconciled=cflow,balance_sheet_cash_minus_overdraft=b['cash_and_equivalents']-b['overdraft_included_in_borrowings'],cash_plus_current_investments_minus_borrowings=simple_net,unresolved_extension_to_issuer_net_cash=b['issuer_reported_net_cash']-simple_net,fy26_after_capital_leases_cash_interest=h['fy26_cfo']-h['fy26_capex_cash']-h['fy26_cash_lease_payments']-h['fy26_interest_cash'],h1fy27_after_capital_leases_cash_interest=h['h1fy27_cfo']-h['h1fy27_capex_cash']-h['h1fy27_cash_lease_payments']-h['h1fy27_interest_cash'])


def main():
    require(platform.python_version()=='3.12.14','Pinned Python3.12.14 is required')
    inp=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('input.json')
    out=Path(sys.argv[2]) if len(sys.argv)>2 else inp.parent
    out.mkdir(parents=True,exist_ok=True)
    d=json.loads(inp.read_text())
    q=core(d)
    result=dict(schema_version=d['schema_version'],research_date=d['research_date'],runtime=platform.python_version(),reference_price=d['reference_price_inr'],derived_base=q,cash_bridges=bridges(d),scenario_probabilities=None,user_hurdle_rate=None,scenarios={},reverse_growth=[],joint_adverse_funding={})
    allrows=[]
    for name,s in d['scenarios'].items():
        rows=simulate(d,s)
        result['scenarios'][name]={'mechanism':s['mechanism'],'fully_funded_ten_year_path':len(rows)==10 and all(r['fully_funded'] for r in rows),'minimum_cash_headroom':min(r['closing_cash']-r['minimum_operating_cash_reserve'] for r in rows),'cumulative_capital_cash':sum(r['total_capital_cash'] for r in rows),'cumulative_growth_and_strategic_capital':sum(r['growth_capital']+r['strategic_capital'] for r in rows),'cumulative_cash_tax':sum(r['cash_tax'] for r in rows),'cumulative_lease_cash':sum(r['cash_lease_payments'] for r in rows),'cumulative_distributions':sum(r['distribution'] for r in rows),'cumulative_strategic_capital_deferred':sum(r['strategic_capital_deferred'] for r in rows),'terminal_strategic_capital_backlog':rows[-1]['strategic_capital_deferred'],'horizons':{}}
        for horizon in d['conventions']['horizons_years']:
            result['scenarios'][name]['horizons'][str(horizon)]={
                'primary':horizon_value(d,rows,s['primary_terminal_multiple'],horizon),
                'retained_current':horizon_value(d,rows,q['retained_current_terminal_multiple'],horizon),
                'operating_snapshot':rows[horizon-1] if len(rows)>=horizon else None,
                'terminal_funding_check':terminal_funding(d,s,rows,horizon)}
        allrows.extend(dict(scenario=name,**r) for r in rows)
    for horizon in d['conventions']['horizons_years']:
        for rate in [0.08,0.12,0.16]:
            result['reverse_growth'].append(reverse_growth(d,d['scenarios']['working'],horizon,rate,d['scenarios']['working']['primary_terminal_multiple']))
    stress=simulate(d,d['scenarios']['working'],joint=True)
    result['joint_adverse_funding']={'fully_funded':len(stress)==10 and all(r['fully_funded'] for r in stress),'first_year':stress[0],'owner_irr':None,'terminal_price':None,'external_capital_assumed':0.0,'interpretation':'No funded shareholder return is presented. Revenue decline, delayed cash conversion, margin compression, capital commitments, claims, investment haircut and interest stress occur together. A cash gap requires an independently evidenced facility, asset sale, equity issue or a different operating path.'}
    allrows.extend(dict(scenario='joint_stress',**r) for r in stress)
    with (out/'annual-cash-paths.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(allrows[0]));w.writeheader();w.writerows(allrows)
    (out/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'runtime':platform.python_version(),'retained_current_multiple':q['retained_current_terminal_multiple'],'paths':{k:{'funded':v['fully_funded_ten_year_path'],'cash_headroom':v['minimum_cash_headroom'],'5y_irr':v['horizons']['5']['primary']['owner_irr'],'10y_irr':v['horizons']['10']['primary']['owner_irr']} for k,v in result['scenarios'].items()},'joint_gap':stress[0]['reserve_funding_gap']},indent=2))


if __name__=='__main__':
    main()
