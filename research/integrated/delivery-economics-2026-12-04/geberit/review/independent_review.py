#!/usr/bin/env python3
"""Independent input-to-cash reconstruction, without importing author code."""
import copy
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def close(actual, expected, label):
    if actual is None or expected is None:
        assert actual is expected, (label, actual, expected)
    else:
        assert math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-7), (label, actual, expected)

def rate(flows):
    lower, upper = -0.999, 4.0
    def value(r):
        return math.fsum(c / (1+r)**t for t,c in enumerate(flows))
    while value(upper)>0:
        upper=upper*2+1
    for _ in range(180):
        midpoint=(lower+upper)/2
        if value(midpoint)>0:
            lower=midpoint
        else:
            upper=midpoint
    return (lower+upper)/2

def state(d):
    a=d['opening_assumptions']
    net=d['reported']['nine_months2026']['net_debt_including_leases']-a['lease_liability_estimate_chf_m']+d['reported']['post_september_programme_to_december1']['transaction_consideration_chf_m']+a['unobserved_q4_net_debt_change_chf_m']
    gross=net+a['synthetic_cash_chf_m']
    loans=[(b['due_year'],b['principal'],b['coupon']) for b in a['bond_schedule']]
    residual=gross-math.fsum(x[1] for x in loans)
    assert residual>=0
    loans.append((a['other_debt_due_year'],residual,a['other_debt_rate']))
    return net,gross,loans

def terminal(d,name,sales):
    s,c,a=d['scenarios'][name],d['common_assumptions'],d['opening_assumptions']
    growth=s['terminal_growth']
    next_sales=sales*(1+growth)
    new_sales=next_sales-sales
    operating=next_sales*s['ebitda_margins'][-1]
    leases=next_sales*c['cash_lease_rate']
    da=next_sales*c['nonlease_da_rate']
    fees=a['other_financing_cost_annual_chf_m']
    taxable=operating-leases-da-fees
    maintenance=max(next_sales*s['maintenance_rate'],a['base_sales_chf_m']*s['maintenance_rate'] if s['maintenance_floor_base_sales'] else 0)
    cash=math.fsum([operating,-leases,-max(0,taxable)*c['tax_rate'],-maintenance,-new_sales*s['growth_capex_per_added_sales'],-new_sales*c['nwc_rate'],-new_sales*c['operating_cash_reserve_rate'],-fees])
    return cash

def rebuild(d,name):
    s,c,a=d['scenarios'][name],d['common_assumptions'],d['opening_assumptions']
    _,_,loans=state(d)
    cash=a['synthetic_cash_chf_m']
    sales=a['base_sales_chf_m']
    nwc=a['initial_nwc_chf_m']
    pension=a['legacy_pension_claim_chf_m']
    rows=[]
    for index in range(c['years']):
        year=c['first_year']+index
        previous_sales=sales
        previous_cash=cash
        debt_open=math.fsum(v for _,v,_ in loans)
        sales=previous_sales*(1+s['growth'][index])
        ebitda=sales*s['ebitda_margins'][index]
        lease=sales*c['cash_lease_rate']
        da=sales*c['nonlease_da_rate']
        interest=math.fsum(principal*coupon for _,principal,coupon in loans)
        fees=a['other_financing_cost_annual_chf_m']
        tax=max(0,ebitda-lease-da-interest-fees)*c['tax_rate']
        maintenance=max(sales*s['maintenance_rate'],a['base_sales_chf_m']*s['maintenance_rate'] if s['maintenance_floor_base_sales'] else 0)
        growth_capex=max(0,sales-previous_sales)*s['growth_capex_per_added_sales']
        strategic=max(0,c['strategic_gross_capex_floor_chf_m']-maintenance-growth_capex) if year<=c['strategic_floor_through_year'] else 0
        wc=max(nwc,sales*c['nwc_rate'])-nwc
        nwc+=wc
        pension_cash=min(pension,a['legacy_pension_claim_chf_m']/c['years'])
        pension=max(0,pension-pension_cash)
        closure=a['legacy_closure_cash_chf_m'] if index==0 else 0
        owner_cash=math.fsum([ebitda,-lease,-tax,-interest,-fees,-maintenance,-growth_capex,-strategic,-wc,-pension_cash,-closure])
        principal=math.fsum(v for due,v,_ in loans if due==year)
        loans=[item for item in loans if item[0]!=year]
        debt_close=math.fsum(v for _,v,_ in loans)
        floor=sales*c['operating_cash_reserve_rate']
        prefund=math.fsum(v for due,v,_ in loans if due==year+1)*c['prefund_next_year_principal_fraction']
        available=math.fsum([cash,owner_cash,-principal])
        distribution=max(0,available-floor-prefund)
        cash=available-distribution
        row=dict(opening_sales=previous_sales,sales=sales,growth=s['growth'][index],ebitda_margin=s['ebitda_margins'][index],ebitda=ebitda,cash_leases=lease,nonlease_da_for_tax=da,ebit=ebitda-lease-da,interest=interest,other_financing_admin=fees,corporate_cash_tax=tax,maintenance_capex=maintenance,growth_capex=growth_capex,strategic_capex_topup=strategic,nwc_investment=wc,closing_nwc=nwc,legacy_pension_payment=pension_cash,legacy_pension_remaining=pension,closure_payment=closure,illustrative_unanticipated_cash_call=0.0,funded_operating_cash_before_principal=owner_cash,opening_cash=previous_cash,opening_financial_debt=debt_open,principal_paid=principal,closing_financial_debt=debt_close,operating_cash_required=floor,next_year_principal_reserved=prefund,required_closing_cash=floor+prefund,closing_cash=cash,funding_gap=max(0,floor+prefund-cash),distribution=distribution,distribution_per_share=distribution/a['model_diluted_shares_m'])
        close(previous_cash+owner_cash-principal-distribution,cash,'cash conservation')
        close(debt_open-principal,debt_close,'debt conservation')
        rows.append(row)
    return rows

def outcomes(d,name,rows,multiple):
    a,c=d['opening_assumptions'],d['common_assumptions']
    out={}
    for n in (5,10):
        row=rows[n-1]
        operating_value=terminal(d,name,row['sales'])*multiple
        equity=operating_value-row['closing_financial_debt']+row['closing_cash']-row['operating_cash_required']-row['legacy_pension_remaining']
        exit_cash=max(0,equity)/a['model_diluted_shares_m']*(1-c['exit_cost'])
        flows=[-d['price']['value']*(1+c['entry_cost'])]+[r['distribution_per_share'] for r in rows[:n]]
        flows[-1]+=exit_cash
        valid=max(r['funding_gap'] for r in rows[:n])<1e-7
        out[str(n)]={'irr':rate(flows) if valid else None,'terminal_enterprise_value':operating_value,'terminal_equity_value':equity,'flows':flows,'price_for_hurdle':{str(int(h*100)):math.fsum(v/(1+h)**i for i,v in enumerate(flows) if i)/(1+c['entry_cost']) for h in c['analytical_hurdles']}}
    return out

def main():
    assert sys.version_info[:3]==(3,12,14)
    d=json.loads((ROOT/'inputs.json').read_text())
    author=json.loads((ROOT/'results.json').read_text())
    a,c=d['opening_assumptions'],d['common_assumptions']
    net,gross,_=state(d)
    close(net,author['opening']['net_financial_debt'],'opening net debt')
    close(gross,author['opening']['gross_financial_debt'],'opening gross debt')
    normal=terminal(d,'working',a['base_sales_chf_m'])
    current=(d['price']['value']*a['model_diluted_shares_m']+net+a['base_sales_chf_m']*c['operating_cash_reserve_rate']+a['legacy_pension_claim_chf_m']+a['legacy_closure_cash_chf_m'])/normal
    close(current,author['retained_current_calibration']['multiple'],'current multiple')
    checks=0
    summary={}
    for name,sc in d['scenarios'].items():
        rows=rebuild(d,name)
        for i,row in enumerate(rows):
            for key,value in row.items():
                close(value,author['scenarios'][name]['annual'][i][key],f'{name}/{i+1}/{key}')
                checks+=1
        summary[name]={'maximum_annual_funding_gap':max(x['funding_gap'] for x in rows),'conventions':{}}
        for convention,multiple in [('primary',1/(sc['terminal_discount_rate']-sc['terminal_growth'])),('retained_current',current)]:
            result=outcomes(d,name,rows,multiple)
            for horizon,v in result.items():
                expected=author['scenarios'][name]['horizons'][horizon]['conventions'][convention]
                close(v['irr'],expected['irr_chf'],f'{name}/{horizon}/{convention}/IRR')
                for key in ('terminal_enterprise_value','terminal_equity_value'):
                    close(v[key],expected[key],key)
                for h,price in v['price_for_hurdle'].items():
                    close(price,expected['price_for_hurdle'][h],'reverse price')
            summary[name]['conventions'][convention]=result
    reverse_checks=[]
    for horizon,targets in author['reverse_constant_chf_sales_growth_for_hurdle'].items():
        for hurdle,growth in targets.items():
            if growth is not None:
                v=copy.deepcopy(d)
                v['scenarios']['working']['growth']=[growth]*10
                sc=v['scenarios']['working']
                observed=outcomes(v,'working',rebuild(v,'working'),1/(sc['terminal_discount_rate']-sc['terminal_growth']))[horizon]['irr']
                close(observed,int(hurdle)/100,'reverse growth target')
                reverse_checks.append({'horizon':int(horizon),'hurdle':int(hurdle)/100,'required_constant_growth':growth,'verified_irr':observed})
    challenges={}
    for label,section,key,value in [('residual_maturity_2027','opening_assumptions','other_debt_due_year',2027),('strategic_capex_floor_through_2031','common_assumptions','strategic_floor_through_year',2031),('q4_net_debt_plus_150m','opening_assumptions','unobserved_q4_net_debt_change_chf_m',150.0)]:
        v=copy.deepcopy(d)
        v[section][key]=value
        challenges[label]={}
        for name,sc in v['scenarios'].items():
            rows=rebuild(v,name)
            returns=outcomes(v,name,rows,1/(sc['terminal_discount_rate']-sc['terminal_growth']))
            challenges[label][name]={'maximum_reserve_gap':max(r['funding_gap'] for r in rows),'first_gap_year':next((c['first_year']+i for i,r in enumerate(rows) if r['funding_gap']>1e-7),None),'primary_5y_irr':returns['5']['irr'],'primary_10y_irr':returns['10']['irr']}
    r=d['reported']
    bridges={}
    for period in ('fy2025','h12025','h12026'):
        x=r[period]
        cash=x['cfo']-x['gross_cash_capex']-x['lease_principal']-x['interest_paid']-x['other_financing_paid']
        close(cash,author['cash_bridges'][period]['cash_after_gross_spend'],period)
        bridges[period]=cash
    output={'status':'PASS_INDEPENDENT_NUMERICAL_RECONSTRUCTION','runtime':sys.version.split()[0],'input_sha256':digest(ROOT/'inputs.json'),'author_calculator_sha256':digest(ROOT/'calculate.py'),'author_result_sha256':digest(ROOT/'results.json'),'review_calculator_sha256':digest(Path(__file__)),'annual_rows_rebuilt':30,'annual_numeric_cells_checked':checks,'retained_current_multiple':current,'cash_bridges_after_gross_spend':bridges,'scenarios':summary,'reverse_growth_checks':reverse_checks,'independent_challenges':challenges,'limitations':['No author helpers imported. Inputs are shared, so this is dependent model review, not independent market evidence.','Cash, residual-debt composition, maturity proxy and actual facility access are unresolved assumptions. Annual arithmetic does not verify intra-year financing.','Pending investigation outcome and materiality are not modeled. No misconduct finding is inferred.','Alternative terminal conventions and all scenarios remain conditional, not probabilities or promised returns.'],'independent_market_trial_increment':0,'independent_validation_evidence_increment':0,'live_capital_allowed':False}
    (Path(__file__).parent/'review-results.json').write_text(json.dumps(output,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print(json.dumps({'status':output['status'],'annual_rows':30,'numeric_cells':checks,'retained_multiple':current,'challenges':challenges},indent=2))

if __name__=='__main__':
    main()
