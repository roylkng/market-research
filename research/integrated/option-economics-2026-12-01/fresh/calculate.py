"""Bounded CCL cash reconciliation, project economics and reverse valuation.
This is a dependent scenario calculation, not a full funded company forecast.
All rupee amounts are crore unless explicitly marked INR/kg.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

def cash_bridge():
    reported={
      'FY26':{'cfo':858.2854,'wc_release':245.2764,'ppe_cash':69.7965,'cash_finance':128.7499,'lease_principal':2.8236,'cash_tax':47.8117,'da':151.9265,'sbc':.5427,'pbt':460.6910,'fx_gain_adjustment':78.1748},
      'H1FY27':{'cfo':438.7697,'wc_release':54.1329,'ppe_cash':25.3013,'cash_finance':56.6929,'lease_principal':.0467,'cash_tax':22.,'da':79.4814,'sbc':3.4033,'pbt':279.9094,'fx_gain_adjustment':11.3918}}
    for row in reported.values():
        row['selected_residual']=row['cfo']-row['ppe_cash']-row['cash_finance']-row['lease_principal']
        row['zero_wc_diagnostic']=row['selected_residual']-row['wc_release']
    h=reported['H1FY27']
    # Explicit diagnostic, not a normalized earnings claim. A 25% cash tax and
    # INR150cr annual replacement allowance substitute for recorded tax/capex.
    # FX-gain adjustment removed from PBT once only for tax-base proxy.
    normal_tax=.25*max(0,h['pbt']-h['fx_gain_adjustment'])
    h['tax_normalization_assumption_halfyear']=normal_tax
    h['maintenance_and_tax_normalized_annual_diagnostic']=2*(h['zero_wc_diagnostic']-(75-h['ppe_cash'])-(normal_tax-h['cash_tax'])-h['sbc'])
    h['normalization_sensitivity']=[dict(annual_maintenance=maint,tax_proxy=rate,annual_pre_growth_pre_principal_cash=2*(h['zero_wc_diagnostic']-(maint/2-h['ppe_cash'])-(rate*max(0,h['pbt']-h['fx_gain_adjustment'])-h['cash_tax'])-h['sbc'])) for maint in [100,150,200] for rate in [.15,.20,.25]]
    # No share dilution also charged to the same award expense. Use all issued
    # shares including trust stock for current ownership.
    return reported

def reverse_cash(price, shares_cr, n, r, g, multiple):
    # F0 must already be AFTER all necessary replacement, growth, leases, tax,
    # debt servicing, employee claims and working capital. Full FCF distributions.
    # No credit for current gross cash because debt and future deployment matter.
    factor=sum(((1+g)/(1+r))**t for t in range(1,n+1))+multiple*((1+g)/(1+r))**n
    return price*shares_cr/factor

def project(ebitda_per_kg, capex=550, full_wc=100, full_volume=5100, years=20, r=.12):
    # A hypothetical 6,000t FDC plant, 85% mature utilization. Separate project
    # only, no claim it is approved or this is FDC's actual contribution margin.
    # Year1 builds, year2 30%, year3 60%, year4+ 85% of nameplate. All capex y1.
    # Full-year D&A=capex/25, maintenance=3% capex. Tax25%, no tax loss credit.
    rows=[]; prev_wc=0
    for t in range(1,years+1):
        volume=0 if t==1 else 1800 if t==2 else 3600 if t==3 else full_volume
        wc=full_wc*volume/full_volume
        ebitda=volume*1000*ebitda_per_kg/1e7
        depreciation=0 if t==1 else capex/25
        tax=max(ebitda-depreciation,0)*.25
        maintenance=0 if t==1 else capex*.03
        invest=capex if t==1 else 0
        cash=ebitda-tax-maintenance-invest-(wc-prev_wc)
        if t==years:cash+=wc  # Recover working capital, no plant salvage value.
        rows.append(dict(year=t,volume_tonnes=volume,ebitda=ebitda,tax=tax,maintenance=maintenance,growth_capex=invest,working_capital=wc,delta_wc=wc-prev_wc,cash=cash))
        prev_wc=wc
    steady=rows[-1]['ebitda']-rows[-1]['tax']-rows[-1]['maintenance']
    npv=sum(x['cash']/(1+r)**x['year'] for x in rows)
    return dict(ebitda_inr_per_kg=ebitda_per_kg,capex=capex,mature_working_capital=full_wc,mature_volume=full_volume,steady_aftertax_cash=steady,cash_on_capital=steady/(capex+full_wc),discount_rate=r,npv=npv,rows=rows)

def solve(fn,target,lo,hi):
    for _ in range(100):
        mid=(lo+hi)/2
        if fn(mid)<target:lo=mid
        else:hi=mid
    return (lo+hi)/2

def main():
    price=918.9;shares_cr=13.352792
    reverse=[dict(horizon=n,preference=r,growth=g,terminal_cash_multiple=m,required_starting_funded_owner_cash=reverse_cash(price,shares_cr,n,r,g,m)) for n in [5,10] for r in [.08,.10,.12] for g in [.05,.10,.15] for m in [15,20,25]]
    projects=[project(x) for x in [137.5,180,220,260,300]]
    be=solve(lambda x:project(x)['npv'],0,0,1000)
    threshold_sensitivity=[dict(discount_rate=r,zero_npv_ebitda_inr_per_kg=solve(lambda x:project(x,r=r)['npv'],0,0,1000)) for r in [.08,.10,.12]]
    # Comparison to a contract manufacturing arrangement. Spread and working
    # capital are transparent hypothetical inputs, not negotiated quotes.
    outsource=dict(annual_tonnes=5100,retained_ebitda_inr_per_kg=60,working_capital=50,plant_capex=0,tax_rate=.25)
    outsource['annual_aftertax_cash']=5100*1000*60/1e7*.75
    for p in projects:
        p['incremental_steady_cash_vs_contract']=p['steady_aftertax_cash']-outsource['annual_aftertax_cash']
        p['incremental_cash_return_vs_contract']=p['incremental_steady_cash_vs_contract']/(p['capex']+p['mature_working_capital']-outsource['working_capital'])
    cash=cash_bridge()
    # One-year peak-funding sensitivity, not the assumed staged project calendar.
    # Dividend and long-term principal are H1 annualizations, not covenanted sums.
    funding=dict(start_cash=449.6267,analyst_reserve=200,pre_growth_pre_principal_cash=cash['H1FY27']['maintenance_and_tax_normalized_annual_diagnostic'],plant_capex=550,mature_project_wc=100,dividend_if_h1_repeated=2*40.0584,long_term_principal_if_h1_repeated=2*92.7657,incremental_core_wc=0,new_borrowing=0)
    funding['headroom_before_dividend_principal_core_wc']=funding['start_cash']-funding['analyst_reserve']+funding['pre_growth_pre_principal_cash']-funding['plant_capex']-funding['mature_project_wc']
    funding['headroom_if_h1_dividend_and_long_principal_repeated']=funding['headroom_before_dividend_principal_core_wc']-funding['dividend_if_h1_repeated']-funding['long_term_principal_if_h1_repeated']
    funding['contract_headroom_with_same_dividend_principal']=funding['start_cash']-funding['analyst_reserve']+funding['pre_growth_pre_principal_cash']-outsource['working_capital']-funding['dividend_if_h1_repeated']-funding['long_term_principal_if_h1_repeated']
    o=dict(scope='BOUNDED_COMPANY_REVERSE_AND_UNLEVERED_PROJECT_ILLUSTRATION_NOT_FUNDED_GROUP_FORECAST',reference_price=price,price_date='2026-11-30',issued_shares=133527920,market_cap=price*shares_cr,cash_reconciliation=cash,reverse_valuation=reverse,project_scenarios=projects,project_zero_npv_ebitda_inr_per_kg_at_12pct=be,project_threshold_sensitivity=threshold_sensitivity,contract_comparison=outsource,peak_funding_sensitivity=funding)
    (HERE/'ccl-results.json').write_text(json.dumps(o,indent=2)+'\n')
    print(json.dumps({k:v for k,v in o.items() if k not in ['reverse_valuation','project_scenarios']},indent=2))
    print('Selected reverse valuation rows')
    for row in reverse:
        if row['preference']==.10 and row['terminal_cash_multiple']==20:print(row)
    print('Project summaries')
    for p in projects:print({k:v for k,v in p.items() if k!='rows'})

if __name__=='__main__':main()
