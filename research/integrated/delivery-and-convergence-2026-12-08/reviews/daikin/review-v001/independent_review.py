"""Independent Daikin arithmetic and cash-policy check, no author import.

Uses declared inputs and observed acquisition choices. Rebuilds operating cash,
principal, reserves, distributions and terminal algebra. Checks acquisition
choices against budget and binding affordability, separately from replay.
"""
from pathlib import Path
import hashlib,json,math,platform,sys
assert platform.python_version()=='3.12.14'
P=Path(__file__).resolve().parent
D=json.loads((P/'inputs.json').read_text())
R=json.loads((P/'results.json').read_text())
C=D['common'];A=D['opening'];B=D['reported']['september_balance'];S=D['reported']['shares']
checks=[]
def ck(label,actual,expected,tol=1e-6):
    if isinstance(expected,bool) or expected is None:
        ok=actual==expected
        err=None
    else:
        err=abs(actual-expected)
        ok=err<=tol
    checks.append({'label':label,'actual':actual,'expected':expected,'absolute_error':err,'pass':ok})

def calc_irr(cf):
    def value(z):return sum(x/(1+z)**n for n,x in enumerate(cf))
    left,right=-0.95,5.0
    if value(left)*value(right)>=0:return None
    for _ in range(180):
        mid=(left+right)/2
        if value(mid)>0:left=mid
        else:right=mid
    return (left+right)/2

shares_basic=(S['issued_september']-S['treasury_september'])/1e6
initialcash=B['cash_equivalents']-shares_basic*A['interim_dividend_paid_after_september_per_share']/1000-A['post_september_bond_redemption_assumed']-A['deduct_pledged_cash']
deposits=B['cash_and_deposits']-B['cash_equivalents']
initialnwc=B['trade_receivables']+B['inventories']-B['trade_payables']
ck('opening.basic_shares',R['opening']['basic_shares_m'],shares_basic)
ck('opening.cash',R['opening']['cash'],initialcash)
ck('opening.term',R['opening']['term_deposits'],deposits)
ck('opening.nwc',R['opening']['nwc'],initialnwc)

def tail(scenario,core,option,g=None,margin_override=None):
    g=C['terminal_growth'] if g is None else g
    margin=scenario['core_ebita_margins'][-1] if margin_override is None else margin_override
    old=core+option
    sales=old*(1+g)
    ebita=core*(1+g)*margin+option*(1+g)*(scenario['option_ebita_margin']-.04)
    da=sales*C['ordinary_depreciation_rate']
    rentinterest=sales*C['lease_interest_rate_of_sales']
    fee=sales/A['starting_sales']*C['annual_commitment_fee']
    taxes=max(ebita-rentinterest-fee,0)*C['tax_rate']
    acquire=sales*C['terminal_acquisition_rate']
    acquired=acquire/C['acquisition_price_to_sales']
    organically_added=max(sales-old-acquired,0)
    capmaint=sales*C['maintenance_capex_rate']
    capgrowth=organically_added*C['growth_capex_per_added_sales']
    wcincrease=organically_added*C['nwc_rate']
    reserveincrease=max(g,0)*max(old-ebita/(1+g)-da/(1+g),0)/12*C['minimum_operating_cash_months']
    cash=ebita+da-rentinterest-fee-taxes-capmaint-capgrowth-wcincrease-sales*C['cash_lease_principal_rate']-acquire-reserveincrease
    return {'cash':cash,'sales':sales,'ebita':ebita,'da':da,'lease_interest':rentinterest,'fee':fee,'tax':taxes,'maint':capmaint,'growth_capex':capgrowth,'wc':wcincrease,'reserve_growth':reserveincrease,'acquisitions':acquire,'acquired_sales':acquired,'organic_added':organically_added}

normmargin=(D['reported']['fy2026_guidance']['operating_profit']+55)/A['starting_sales']
nt=tail(D['scenarios']['working'],A['starting_sales'],0,margin_override=normmargin)
initreserve=(A['starting_sales']-A['starting_sales']*normmargin-A['starting_sales']*C['ordinary_depreciation_rate'])/12
initdebt=B['short_bank']+B['current_long_bank']+B['commercial_paper']+B['noncurrent_long_bank']+sum(b['principal'] for b in A['bonds'])
ev=(D['price']['value']*A['model_diluted_shares_m']/1000+initdebt-initialcash-deposits+initreserve+B['retirement_liability'])/(1-C['minority_claim_rate'])
retained=ev/nt['cash']
ck('retained.enterprise_value',R['retained_current_calibration']['enterprise_value_proxy'],ev)
ck('retained.cash',R['retained_current_calibration']['normalized_terminal_cash']['funded_unlevered_group_cash'],nt['cash'])
ck('retained.multiple',R['retained_current_calibration']['multiple'],retained)

reviewed_paths=[]
def path_check(label,name,path,stress=None,shares=None):
    stress=stress or {};sc=D['scenarios'][name];shares=shares or A['model_diluted_shares_m']
    cash=initialcash-stress.get('unobserved_opening_cash_loss',0)
    term=deposits;short=B['short_bank']+B['current_long_bank'];cp=B['commercial_paper'];long=B['noncurrent_long_bank']
    remaining_bonds=[dict(x) for x in A['bonds']]
    principal_years=A['noncurrent_bank_proxy_due_years']
    bank_due={i:long/len(principal_years) for i in principal_years}
    if stress.get('accelerate_noncurrent_bank_to_year'):bank_due={stress['accelerate_noncurrent_bank_to_year']:long}
    nwc=initialnwc;core=A['starting_sales'];goodwill=A['starting_goodwill'];pension=B['retirement_liability'];cumma=0
    valid=[]
    for k,row in enumerate(path['annual']):
        i=k+1;year=C['first_calendar_year']+k;tag=f'{label}.{i}'
        org=core*(1+sc['core_growth'][k]);option=sc['option_sales'][k]
        previous_option=sc['option_sales'][k-1] if k else 0
        ma=row['acquisitions']
        budget=(max(5*C['acquisition_budget_first_five_years']-cumma,0)/(6-i)) if i<=5 else (org+option)*C['later_acquisitions_rate']
        ck(tag+'.desired_ma',row['acquisition_desired'],budget)
        ck(tag+'.ma_within_budget',ma>=-1e-7 and ma<=budget+1e-7,True)
        full_acquired=ma/C['acquisition_price_to_sales'];realized=full_acquired*C['acquisition_first_year_recognition_fraction']
        revenue=org+realized+option
        ebita=(org+realized)*sc['core_ebita_margins'][k]+option*sc['option_ebita_margin']-sc['option_rd'][k]
        da=revenue*C['ordinary_depreciation_rate'];leaseprincipal=revenue*C['cash_lease_principal_rate'];leaseinterest=revenue*C['lease_interest_rate_of_sales']
        extra=stress.get('bank_rate_increment',0)
        interest=short*(A['bank_short_rate']+extra)+cp*(A['commercial_paper_rate']+extra)+long*(A['bank_long_rate']+extra)+sum(x['principal']*x['coupon'] for x in remaining_bonds)
        fee=C['annual_commitment_fee']*revenue/A['starting_sales']
        tax=max(ebita-interest-leaseinterest-fee,0)*C['tax_rate']
        maintenance=max(revenue,A['starting_sales'])*C['maintenance_capex_rate']
        growthcapital=(max(org-core,0)+max(option-previous_option,0))*C['growth_capex_per_added_sales']
        topup=max(C['cash_capex_floor_first_five_years']-maintenance-growthcapital,0) if i<=5 else 0
        capital=maintenance+growthcapital+topup+sc['option_capex'][k]
        purchasedwc=full_acquired*C['nwc_rate']
        newwc=max(nwc+purchasedwc,(org+full_acquired+option)*C['nwc_rate'])
        cashwc=newwc-nwc-purchasedwc
        minority=max(C['minority_cash_floor_base']*revenue/A['starting_sales'],max(ebita-interest-leaseinterest-tax,0)*C['minority_claim_rate'])
        pensionpay=min(pension,B['retirement_liability']/C['years'])
        claim=stress.get('first_year_unanticipated_cash_call',0) if i==1 else 0
        cf=ebita+da-interest-leaseinterest-fee-tax-capital-leaseprincipal-ma-cashwc-pensionpay-minority-claim
        debtstart=short+cp+long+sum(x['principal'] for x in remaining_bonds)
        principal=bank_due.get(i,0)+sum(x['principal'] for x in remaining_bonds if x['due_year']==year)
        if i==A['current_bank_due_year']:principal+=short+cp
        nextprincipal=bank_due.get(i+1,0)+sum(x['principal'] for x in remaining_bonds if x['due_year']==year+1)
        release=term if i==A['term_deposits_release_year'] and not stress.get('term_deposits_unavailable') else 0
        operatingreserve=max(revenue-ebita-da,0)/12*C['minimum_operating_cash_months']
        required=operatingreserve+nextprincipal*C['prefund_next_year_principal_fraction']
        available=cash+release+cf-principal
        payout=max(available-required,0)
        floor=shares*370/1000
        if stress.get('force_dividend_370_jpy'):payout=max(payout,floor)
        ending=available-payout
        gap=max(required-ending,0)
        amort=goodwill*C['goodwill_amortization_rate']+ma*C['goodwill_fraction_of_acquisitions']*C['goodwill_amortization_rate']/2
        expected={'sales':revenue,'core_sales':org+realized,'acquired_sales_recognized':realized,'acquired_sales_runrate':full_acquired,'closing_core_sales_runrate':org+full_acquired,'acquired_nwc_non_cash':purchasedwc,'ebita':ebita,'goodwill_amortization':amort,'reported_style_ebit':ebita-amort,'depreciation_ex_goodwill':da,'financial_interest':interest,'lease_interest':leaseinterest,'commitment_fee':fee,'corporate_cash_tax':tax,'maintenance_capex':maintenance,'growth_capex':growthcapital,'strategic_capex_topup':topup,'total_cash_capex':capital,'lease_principal':leaseprincipal,'nwc_investment':cashwc,'closing_nwc':newwc,'minority_cash_claim':minority,'legacy_pension_payment':pensionpay,'remaining_pension_claim':pension-pensionpay,'funded_cash_before_principal':cf,'opening_cash':cash,'term_deposits_released':release,'unreleased_term_deposits':term-release,'principal_paid':principal,'opening_financial_debt':debtstart,'closing_financial_debt':debtstart-principal,'required_operating_cash':operatingreserve,'next_year_principal_reserve':nextprincipal,'required_closing_cash':required,'closing_cash':ending,'funding_gap':gap,'distribution':payout,'distribution_per_share':payout*1000/shares}
        for key,value in expected.items():ck(tag+'.'+key,row[key],value)
        # If capital was deferred even though no cash shortfall remains, the cash
        # constraint must bind. The forced dividend variant also reserves its floor.
        if ma<budget-1e-6 and ma>1e-6:
            residual=available-required-(floor if stress.get('force_dividend_370_jpy') else 0)
            ck(tag+'.acquisition_affordability_binds',residual,0.0)
        if ma<=1e-7:ck(tag+'.no_acquisition_revenue_without_payment',realized,0.0)
        valid.append(gap<1e-7)
        cash=ending;term-=release;nwc=newwc;core=org+full_acquired;pension-=pensionpay;cumma+=ma;goodwill+=ma*C['goodwill_fraction_of_acquisitions']-amort
        if i==A['current_bank_due_year']:short=0;cp=0
        long=max(long-bank_due.get(i,0),0);remaining_bonds=[x for x in remaining_bonds if x['due_year']!=year]
    ck(label+'.funded_all',path['funded_all_years'],all(valid))
    for h in [5,10]:
        rr=path['annual'][h-1];hdata=path['horizons'][str(h)]
        t=tail(sc,rr['closing_core_sales_runrate'],rr['option_sales'])
        ck(label+f'.{h}.terminal_cash',hdata['terminal_cash_bridge']['funded_unlevered_group_cash'],t['cash'])
        for conv in ['primary','retained_current']:
            vals=hdata['conventions'][conv];multiple=1/(C['terminal_discount_rate']-C['terminal_growth']) if conv=='primary' else retained
            enterprise=t['cash']*multiple
            equity=enterprise*(1-C['minority_claim_rate'])-rr['closing_financial_debt']+rr['closing_cash']-rr['required_operating_cash']-rr['remaining_pension_claim']
            exitprice=max(equity,0)*1000/shares*(1-C['exit_cost'])
            flows=[-D['price']['value']*(1+C['entry_cost'])]+[x['distribution']*1000/shares for x in path['annual'][:h]]
            flows[-1]+=exitprice
            funded=all(valid[:h])
            for key,val in [('multiple',multiple),('terminal_enterprise_value',enterprise),('terminal_equity_value',equity),('terminal_exit_per_share_after_cost',exitprice)]:ck(label+f'.{h}.{conv}.'+key,vals[key],val)
            ck(label+f'.{h}.{conv}.irr',vals['irr_jpy'],calc_irr(flows) if funded else None,1e-9)
            for rate in C['analytical_hurdles']:
                price=sum(v/(1+rate)**j for j,v in enumerate(flows) if j)/(1+C['entry_cost']) if funded else None
                ck(label+f'.{h}.{conv}.price{rate}',vals['price_for_hurdle'][str(round(rate*100))],price)
    reviewed_paths.append(label)

for name,path in R['scenarios'].items():path_check('scenario.'+name,name,path)
for name,path in R['stresses'].items():path_check('stress.'+name,D['stresses'][name]['scenario'],path,D['stresses'][name])
path_check('fcsr_upper','working',R['fcsr_upper_share_count_sensitivity'],shares=D['sensitivities']['fcsr_upper_share_count_m'])

h=D['reported']['h1_2026']
iv=-h['cash_ppe']+h['asset_sale']-h['security_purchase']+h['security_sale']-h['business_acquisitions']-h['subsidiary_acquisitions']-h['time_deposit_increase']-h['other_investing']
ff=h['net_short_borrowings']+h['long_borrowing_proceeds']-h['long_borrowing_repayments']+h['bond_proceeds']-h['bond_redemption']-h['lease_principal']-h['treasury_cash']-h['parent_dividends']-h['minority_dividends']+h['minority_issue_proceeds']-h['other_financing']
ck('historical.investing_components_vs_reported',iv,h['reported_investing_cashflow'],.005)
ck('historical.financing_components_vs_reported',ff,h['reported_financing_cashflow'],.005)
end=h['cash_beginning']+h['cfo']+h['reported_investing_cashflow']+h['reported_financing_cashflow']+h['fx_cash_change']+h['cash_reporting_period_change']
ck('historical.ending_cash_truncation',end,h['cash_ending'],.005)
ck('FCSR.maximum_remaining_tranche_addition',D['sensitivities']['fcsr_upper_share_count_m'],A['model_diluted_shares_m']+sum(x['starting_tranche_shares'] for x in S['unsettled_fcsr_tranches_asof_september'])/1e6)

failures=[x for x in checks if not x['pass']]
summary={'review':'Daikin v4 independent algebra, no author import','runtime':platform.python_version(),'author_results_sha256':hashlib.sha256((P/'results.json').read_bytes()).hexdigest(),'comparisons':len(checks),'failures':len(failures),'paths_checked':reviewed_paths,'annual_rows_checked':70,'retained_multiple_rebuilt':retained,'historical_component_rounding_bn':{'investing':iv-h['reported_investing_cashflow'],'financing':ff-h['reported_financing_cashflow'],'ending_cash':end-h['cash_ending']},'scope_limit':'Acquisition amounts checked against budgets, cash algebra and binding affordability. Root-search grid is not independently re-solved. Source and business assumptions reviewed separately. No new valuation scenario is manufactured.'}
(P/'independent-checks.json').write_text(json.dumps({'summary':summary,'checks':checks},indent=2,allow_nan=False)+'\n')
(P/'independent-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
if failures:print(json.dumps(failures[:10],indent=2))
raise SystemExit(1 if failures else 0)
