#!/usr/bin/env python3
"""Dependent, unweighted Ajanta cash scenarios. Stdlib, CPython3.12.14 reference."""
from __future__ import annotations
import argparse
import copy
import csv
import hashlib
import io
import json
from pathlib import Path

BASE=Path(__file__).resolve().parent

def irr(cash):
    if not cash or cash[0]>=0 or not any(v>0 for v in cash[1:]):
        return None
    def npv(rate):
        return sum(v/(1+rate)**i for i,v in enumerate(cash))
    lo,hi=-.9999,1.0
    while npv(hi)>0 and hi<1e6:
        hi=hi*2+1
    if npv(lo)<0 or npv(hi)>0:
        return None
    for _ in range(160):
        mid=(lo+hi)/2
        if npv(mid)>0:
            lo=mid
        else:
            hi=mid
    return (lo+hi)/2

def source_bridge(d):
    f=d['facts']
    fields=['revenue','owner_pat','cfo_after_tax','cash_capex','nonlease_interest_paid','lease_cash_paid','equity_sbc_addback']
    t={k:f['fy26'][k]+f['h1_fy27'][k]-f['h1_fy26'][k] for k in fields}
    normalized={}
    for name in ['fy26','h1_fy27','h1_fy26']:
        x=f[name]
        normalized[name]=x['pbt']-x['other_income']+x['finance_cost']+x['depreciation']+x['fx_loss_in_operating_expenses']
    t['adjusted_operating_ebitda']=normalized['fy26']+normalized['h1_fy27']-normalized['h1_fy26']
    for name,x in [('ttm',t)]+[(k,f[k]) for k in ['fy26','h1_fy27','h1_fy26']]:
        val=x['cfo_after_tax']-x['cash_capex']-x['nonlease_interest_paid']-x['lease_cash_paid']
        normalized[name+'_selected_cash_before_equity_sbc']=val
        normalized[name+'_selected_cash_after_equity_sbc']=val-x['equity_sbc_addback']
    py=f['fy26_product_revenue']
    prior={'india':py['india'],'asia':f['fy26_asia_rounded_presentation'],'africa':py['emerging_markets']-f['fy26_asia_rounded_presentation'],'us':py['us'],'institution':py['institution']}
    region={k:v+f['h1_fy27_region_rounded'][k]-f['h1_fy26_region_rounded'][k] for k,v in prior.items()}
    region['other']=t['revenue']-sum(region.values())
    b=f['sep26_balance']
    nwc=b['trade_receivables']+b['inventories']-b['trade_payables']+b['other_current_assets']-b['other_current_liabilities']
    opening_claims=b['current_tax_liability']+b['noncurrent_other_financial_liability']+f['mar26_capital_creditors_proxy']+f['mar26_book_overdraft_proxy']
    return {'ttm':t,'historical_cash_and_ebitda':normalized,'regions':region,'opening_nwc':nwc,'opening_claims':opening_claims,'gross_liquid_assets':b['cash_equivalents']+b['current_investments'],'region_precision':'TTM allocation uses rounded disclosed H1 region data. FY26 Asia uses rounded presentation and Africa is the remainder of statutory emerging-markets revenue. Not reported TTM segments.'}

def continuation(row,sc,a):
    growth=a['terminal_growth']
    revenue=row['revenue']*(1+growth)
    cash_rent=row['cash_rent']*(1+a['rent_growth'])
    operating_ebitda=revenue*row['ebitda_margin']-cash_rent
    nonlease_da=revenue*a['nonlease_depreciation_fraction_revenue']
    tax=max(0,operating_ebitda-nonlease_da)*a['tax_rate']
    capex=revenue*sc['maintenance_capex_fraction']+(revenue-row['revenue'])/sc['growth_capital_turnover']
    nwc=revenue*row['nwc_ratio']-row['nwc']
    reserve=max(a['minimum_operating_cash'],a['operating_cash_revenue_fraction']*revenue)
    reserve_growth=max(0,reserve-row['reserve'])
    cash=operating_ebitda-tax-capex-nwc-reserve_growth
    return {'revenue':revenue,'after_lease_ebitda':operating_ebitda,'nonlease_da':nonlease_da,'tax':tax,'capex':capex,'incremental_nwc':nwc,'incremental_operating_reserve':reserve_growth,'cash_after_continuing_growth':cash,'growth':growth}

def path(d,sc,name,overrides=None):
    a=copy.deepcopy(d['assumptions'])
    if overrides:a.update(overrides)
    f=d['facts'];bridge=source_bridge(d);b=f['sep26_balance']
    shares=(f['issued_shares_sep26']+a['shares_current_option_allowance'])/1e7
    regions=dict(bridge['regions']);nwc=bridge['opening_nwc'];cash=bridge['gross_liquid_assets']-a['opening_ringfenced_cash'];debt=b['bank_debt']
    current_reserve=max(a['minimum_operating_cash'],a['operating_cash_revenue_fraction']*sum(regions.values()))
    opening_usable_surplus=max(0,cash-current_reserve-bridge['opening_claims'])
    current_ev=a['starting_price_inr']*shares+debt-opening_usable_surplus
    current_multiple=current_ev/(bridge['ttm']['adjusted_operating_ebitda']-a['forecast_cash_rent_year1'])
    rows=[];failure=None
    for index in range(10):
        year=index+1
        old_regions=regions.copy()
        regions={k:v*(1+sc['growth'][k][index]) for k,v in regions.items()}
        revenue=sum(regions.values())
        gross_growing_revenue=sum(max(0,regions[k]-old_regions[k]) for k in regions)
        margin=sc['ebitda_margin'][index]
        cash_rent=a['forecast_cash_rent_year1']*(1+a['rent_growth'])**index
        after_lease_ebitda=revenue*margin-cash_rent
        nonlease_da=revenue*a['nonlease_depreciation_fraction_revenue']
        interest=debt*a['bank_debt_rate']
        tax=max(0,after_lease_ebitda-nonlease_da-interest)*a['tax_rate']
        capex_growth=gross_growing_revenue/sc['growth_capital_turnover']
        maintenance=revenue*sc['maintenance_capex_fraction']
        floor=sc['strategic_capex_floors'][index]
        capex=max(maintenance+capex_growth,floor)
        new_nwc=revenue*sc['nwc_ratio'][index]
        incremental_nwc=new_nwc-nwc
        prior_claims=bridge['opening_claims'] if year==1 else 0.0
        extra_claims=float(sc.get('additional_claims',{}).get(str(year),0))
        principal=debt if year==1 and a['bank_debt_repaid_year1'] else 0.0
        operating_cash=after_lease_ebitda-tax-interest-incremental_nwc
        available=cash+operating_cash-capex-principal-prior_claims-extra_claims
        reserve=max(a['minimum_operating_cash'],a['operating_cash_revenue_fraction']*revenue)
        gap=max(0,reserve-available)
        distribution=max(0,available-reserve)
        end_cash=available-distribution
        row={'case':name,'year':year,'revenue':revenue,**{k+'_revenue':v for k,v in regions.items()},'gross_growing_revenue':gross_growing_revenue,'ebitda_margin':margin,'ebitda':revenue*margin,'cash_rent':cash_rent,'after_lease_ebitda':after_lease_ebitda,'nonlease_depreciation':nonlease_da,'interest':interest,'tax':tax,'maintenance_capex':maintenance,'growth_capex_need':capex_growth,'strategic_capex_floor':floor,'total_capex':capex,'nwc_ratio':sc['nwc_ratio'][index],'nwc':new_nwc,'incremental_nwc':incremental_nwc,'opening_claims_paid':prior_claims,'additional_claims_paid':extra_claims,'principal_paid':principal,'opening_cash':cash,'cash_before_distribution':available,'reserve':reserve,'distribution':distribution,'distribution_per_share':distribution/shares,'closing_cash':end_cash,'closing_debt':debt-principal,'shares_crore':shares,'funding_gap':gap,'funded':gap<1e-8}
        rows.append(row)
        if gap>=1e-8:
            failure={'year':year,'additional_liquidity_for_reserve':gap,'cash_before_distribution':available,'required_reserve':reserve,'interpretation':'Failure of no-new-debt operating-reserve policy. Not a default or insolvency prediction. Dividends already suspended.'}
            break
        cash=end_cash;nwc=new_nwc;debt-=principal
    horizon={}
    for n in [5,10]:
        if len(rows)<n or any(not r['funded'] for r in rows[:n]):
            horizon[str(n)]={'funded':False,'irr_primary':None,'irr_retained_current_operating_multiple':None,'failure':failure}
            continue
        row=rows[n-1];terminal=continuation(row,sc,a)
        distributions=[r['distribution_per_share'] for r in rows[:n]]
        prices={};grid={};series={}
        for mult in a['terminal_cash_multiple_grid']:
            terminal_equity=max(0,terminal['cash_after_continuing_growth']*mult-row['closing_debt']+a['terminal_noncurrent_investment_value'])
            receipts=[-a['starting_price_inr']*(1+a['entry_cost_fraction'])]+distributions[:]
            receipts[-1]+=terminal_equity/shares*(1-a['exit_cost_fraction'])
            key=str(int(mult));grid[key]=irr(receipts);series[key]=receipts
            if mult==a['primary_terminal_cash_multiple']:
                for rate in [.08,.10,.12,.15]:
                    prices[str(rate)]=sum(v/(1+rate)**i for i,v in enumerate(receipts[1:],1))/(1+a['entry_cost_fraction'])
                primary=irr(receipts)
                share_terminal=(terminal_equity/shares*(1-a['exit_cost_fraction']))/sum(receipts[1:])
        operating_equity=max(0,terminal['after_lease_ebitda']*current_multiple-row['closing_debt']+a['terminal_noncurrent_investment_value'])
        alternate=[-a['starting_price_inr']*(1+a['entry_cost_fraction'])]+distributions[:]
        alternate[-1]+=operating_equity/shares*(1-a['exit_cost_fraction'])
        horizon[str(n)]={'funded':True,'irr_primary':primary,'irr_retained_current_operating_multiple':irr(alternate),'terminal_cash_multiple_grid':grid,'illustrative_entry_prices':prices,'terminal':terminal,'primary_terminal_receipt_fraction_undiscounted':share_terminal,'primary_cashflows_per_share':series[str(int(a['primary_terminal_cash_multiple']))],'alternative_cashflows_per_share':alternate,'cashflow_grid':series,'cumulative_distributions':sum(r['distribution'] for r in rows[:n]),'cumulative_capex':sum(r['total_capex'] for r in rows[:n]),'cumulative_growth_nwc':sum(r['incremental_nwc'] for r in rows[:n])}
    return {'name':name,'description':sc['description'],'shares_crore':shares,'current_analytical_enterprise_value':current_ev,'current_analytical_after_lease_ebitda_multiple':current_multiple,'failure':failure,'funded_annual_rows':sum(r['funded'] for r in rows),'horizons':horizon,'annual':rows}

def compute(d):
    bridge=source_bridge(d)
    core={k:path(d,v,k) for k,v in d['scenarios'].items()}
    sensitivities={}
    w=d['scenarios']['working']
    specs=[]
    sc=copy.deepcopy(w);sc['additional_claims']={'1':250};sc['description']='Hypothetical total300cr tax/search payment:50 already ringfenced plus250 incremental, no prediction of liability.';specs.append(('tax_payment_300',sc,None))
    sc=copy.deepcopy(w);sc['strategic_capex_floors']=[250,250,250]+[0]*7;sc['growth_capital_turnover']=4.0;sc['description']='Same revenue and margins using lower capital needs, requiring spare capacity or stronger asset productivity. Not a proven saving.';specs.append(('lower_investment_condition',sc,None))
    sc=copy.deepcopy(w);sc['strategic_capex_floors']=[600,550,500]+[0]*7;sc['maintenance_capex_fraction']=.03;sc['growth_capital_turnover']=2.0;sc['description']='Higher capital intensity and construction cash, same operating delivery.';specs.append(('higher_investment_condition',sc,None))
    sc=copy.deepcopy(w)
    for region in ['india','asia','africa']:
        sc['growth'][region]=[v+.03 if i<5 else v for i,v in enumerate(sc['growth'][region])]
    sc['description']='First-five-year branded growth3percentage-points higher, with matching reinvestment and working capital.';specs.append(('stronger_branded_growth',sc,None))
    sc=copy.deepcopy(w);sc['growth']['us'][0]=0;sc['description']='No initial US decline despite new competition, followed by the original working growth path.';specs.append(('no_us_reset',sc,None))
    sc=copy.deepcopy(w);sc['description']='Use only850 residual options from annual24250 lessH1exercises23400. Subsequent grants not established.';specs.append(('lower_current_share_claim',sc,{'shares_current_option_allowance':850}))
    sc=copy.deepcopy(w);sc['additional_claims']={'1':d['facts']['mar26_forward_hedge_liability_dated_stress_proxy']};sc['description']='Pay the full March hedge liability of 90.92 crore additionally in year 1, without offsets or tax shield. This is a conservative dated-proxy stress, not an estimate of the September obligation. H1 derivative gains indicate some reversal but do not supply a full roll-forward.';specs.append(('inherited_hedge_claim_stress',sc,None))
    sc=copy.deepcopy(w);sc['nwc_ratio']=[.35]*10;sc['description']='Lower funded operatingworkingcapital including one initial release, requiring actual cash collection, not refactoring without a cost.';specs.append(('lower_working_capital_condition',sc,None))
    sc=copy.deepcopy(d['scenarios']['adverse']);sc['growth']['us'][0]=-.50;sc['strategic_capex_floors']=[900,600,500]+[0]*7;sc['nwc_ratio']=[.46]*10;sc['additional_claims']={'1':450};sc['description']='Joint UScompetition, capital-cost, working-capital and assumed500crpaidtax shock.50cralready ringfenced. Tests liquiditypolicy, not probability.';specs.append(('joint_operating_and_claims_shock',sc,None))
    for name,sc,overrides in specs:sensitivities[name]=path(d,sc,name,overrides)
    return {'schema_version':1,'version':d['version'],'research_date':d['research_date'],'currency':'INR','amount_unit':d['amount_unit'],'probabilities':None,'independent_market_trials':0,'bridge':bridge,'core':core,'sensitivities':sensitivities,'scope':'Conditional valuation calculations after modeled0.5%entry/exitcosts and beforepersonalcapitalgain/dividendtaxes. Primary24x cash after4%continuinggrowth, capex, cashrent, tax, workingcapital and operatingreserve. No acquisition, futurebuyback or unspentcreditfacility value. Annualperiods are synthetic purchase-relative indices, not earnings forecasts.'}

def outputs(result):
    data=(json.dumps(result,indent=2,allow_nan=False)+'\n').encode()
    rows=[]
    for family in ['core','sensitivities']:
        for case in result[family].values():rows.extend(case['annual'])
    out=io.StringIO(newline='')
    writer=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader();writer.writerows(rows)
    return {'results.json':data,'annual_ledger.csv':out.getvalue().encode()}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--verify',action='store_true');args=parser.parse_args()
    d=json.loads((BASE/'inputs.json').read_text())
    result=compute(d);files=outputs(result)
    for name,payload in files.items():
        if args.verify:
            assert (BASE/name).read_bytes()==payload, f'Output mismatch: {name}'
        else:(BASE/name).write_bytes(payload)
    print(json.dumps({'mode':'verify' if args.verify else 'write','version':d['version'],'sha256':{k:hashlib.sha256(v).hexdigest() for k,v in files.items()},'core':{k:{h:v['horizons'][h]['irr_primary'] for h in ['5','10']} for k,v in result['core'].items()},'core_rows':sum(len(v['annual']) for v in result['core'].values()),'sensitivity_rows':sum(len(v['annual']) for v in result['sensitivities'].values())},indent=2))

if __name__=='__main__':main()
