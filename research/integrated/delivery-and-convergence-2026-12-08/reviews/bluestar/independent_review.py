"""Independent Blue Star algebra and reverse-growth checks, no author import.
Requires CPython3.12.14. --case-dir PATH --output PATH.
"""
import argparse,csv,hashlib,json,platform
from pathlib import Path

def review(folder):
    assert platform.python_version()=='3.12.14'
    i=json.loads((folder/'input.json').read_text());r=json.loads((folder/'results.json').read_text())
    b=i['opening_balance_sheet']; c=i['conventions']; h=i['historical']
    rev0=h['fy26_revenue']+h['h1fy27_revenue']-h['h1fy26_revenue']
    wc0=sum(b[k] for k in ['inventory','receivables','contract_assets_current','contract_assets_noncurrent'])-sum(b[k] for k in ['trade_payables','contract_liabilities_current','contract_liabilities_noncurrent'])
    shares=i['security']['issued_shares']/1e7
    money=b['cash_and_equivalents']+b['current_fvtpl_investments']*(1-c['investment_haircut_fraction'])
    metric=h['fy26_ebitda_before_exceptionals_ex_other_income']+h['h1fy27_ebitda_before_exceptionals_ex_other_income']-h['h1fy26_ebitda_before_exceptionals_ex_other_income']-(h['fy26_cash_lease_payments']+h['h1fy27_cash_lease_payments']-h['h1fy26_cash_lease_payments'])-c['warranty_release_normalization_assumption']
    retained=(shares*i['reference_price_inr']+b['gross_financial_borrowings']+b['noncontrolling_book_claim']-max(0,money-rev0*c['cash_reserve_fraction_of_revenue']))/metric
    count=0;errors=[]
    def match(a,z,key):
        nonlocal count
        count+=1
        if a is None or z is None:
            ok=a is z
        else:ok=abs(a-z)<max(1e-7,abs(z)*1e-10)
        if not ok:errors.append({'field':key,'rebuilt':a,'saved':z})
    match(retained,r['derived_base']['retained_current_terminal_multiple'],'retained_multiple')
    def path(p,stress=False,growth=None):
        sales=rev0;capital=wc0;cash=money;debt=b['gross_financial_borrowings'];backlog=0.0;rows=[]
        if stress:cash=b['cash_and_equivalents']+b['current_fvtpl_investments']*(1-c['joint_stress']['investment_haircut_fraction'])
        for t in range(10):
            g=p['growth'][t] if growth is None else growth
            margin=p['ebitda_margin'][t];nwcf=p['working_capital_fraction'][t];leasef=p['cash_lease_fraction'];rate=c['financial_interest_rate'];claim=p['other_claim_cash'][t]
            floor=b['fy26_capital_contract_commitments'] if t==0 else 0
            if stress and t==0:
                j=c['joint_stress'];g=j['first_year_growth'];margin=j['first_year_ebitda_margin'];nwcf=j['first_year_wc_fraction'];leasef=j['first_year_lease_fraction'];rate=j['first_year_interest_rate'];claim=j['first_year_claim_cash'];floor=j['first_year_committed_capital_floor']
            prior=sales;sales=prior*(1+g)-backlog*c.get('next_year_revenue_loss_per_strategic_capital_deferred',0)
            e=sales*margin;rent=sales*leasef;interest=debt*rate;da=sales*c['nonlease_da_fraction_of_revenue']
            tax=max(0,e-rent-interest-da)*c['cash_tax_rate'];profit=e-rent-interest-da-tax
            mi=max(0,profit)*c['minority_share_of_positive_cash_profit']
            nwc=sales*nwcf;dwc=nwc-capital
            maintenance=sales*p['maintenance_capex_fraction'];gc=max(0,sales-prior)/p['incremental_sales_to_growth_capital'][t]
            planned=p['strategic_capital_cash'][t];catchup=backlog;strategic=planned+catchup
            capex=max(floor,maintenance+gc+strategic)
            acq=b['qatar_acquisition_cash_cap'] if t==0 else 0.0
            operating=e-rent-interest-tax-dwc-mi;free=operating-capex-claim-acq
            repay=debt if t==0 else 0.0;reserve=sales*c['cash_reserve_fraction_of_revenue']
            available=cash+free-repay;gap=max(0,reserve-available);delay=0.0
            if gap>1e-8 and c.get('allow_optional_strategic_capital_deferral') and not stress:
                delay=min(gap,strategic,max(0,capex-floor));strategic-=delay;capex-=delay;free+=delay;available+=delay;gap=max(0,reserve-available)
            payout=min(max(0,profit-mi)*c['cash_distribution_fraction_of_economic_profit'],max(0,available-reserve)) if gap<1e-8 else 0
            close=available-payout
            row={'revenue':sales,'ebitda':e,'cash_lease_payments':rent,'financial_interest_cash':interest,'cash_tax':tax,'minority_cash':mi,'change_core_working_capital':dwc,'maintenance_capital':maintenance,'growth_capital':gc,'strategic_capital':strategic,'total_capital_cash':capex,'owner_cash_before_distribution_and_debt':free,'debt_repayment':repay,'closing_financial_debt':debt-repay,'minimum_operating_cash_reserve':reserve,'reserve_funding_gap':gap,'actual_negative_cash_gap':max(0,-available),'distribution':payout,'closing_cash':close,'strategic_capital_deferred':delay,'strategic_prior_deferral_catchup':catchup,'revenue_lost_to_prior_strategic_deferral':catchup*c.get('next_year_revenue_loss_per_strategic_capital_deferred',0),'postlease_ebitda':e-rent}
            rows.append(row);cash=close;debt-=repay;capital=nwc;backlog=delay
            if gap>1e-8:break
        return rows
    def valuation(rows,multiple,n,discount):
        if len(rows)<n or any(x['reserve_funding_gap']>1e-8 for x in rows[:n]):return None
        x=rows[n-1];equity=x['postlease_ebitda']*multiple+max(0,x['closing_cash']-x['minimum_operating_cash_reserve'])-x['closing_financial_debt']-b['noncontrolling_book_claim']*x['revenue']/rev0
        return sum(x['distribution']/shares/(1+discount)**(t+1) for t,x in enumerate(rows[:n]))+equity/shares/(1+discount)**n
    csvrows=list(csv.DictReader((folder/'annual-cash-paths.csv').open()))
    summaries={}
    for name,p in list(i['scenarios'].items())+[('joint_stress',i['scenarios']['working'])]:
        rows=path(p,name=='joint_stress'); saved=[x for x in csvrows if x['scenario']==name]
        assert len(rows)==len(saved),(name,len(rows),len(saved))
        for t,(row,exp) in enumerate(zip(rows,saved)):
            for key,val in row.items():match(val,float(exp[key]),f'{name}.{t+1}.{key}')
        summaries[name]={'rows':len(rows),'first_reserve_gap':rows[0]['reserve_funding_gap'],'last_deferred':rows[-1]['strategic_capital_deferred']}
        if name=='joint_stress':
            assert r['joint_adverse_funding']['owner_irr'] is None
            continue
        for n in [5,10]:
            for label,multiple in [('primary',p['primary_terminal_multiple']),('retained_current',retained)]:
                exp=r['scenarios'][name]['horizons'][str(n)][label]
                if not exp['funded']:
                    assert valuation(rows,multiple,n,.12) is None
                    continue
                lo=-.99;hi=3
                for _ in range(200):
                    middle=(lo+hi)/2
                    if valuation(rows,multiple,n,middle)>i['reference_price_inr']:lo=middle
                    else:hi=middle
                rate=(lo+hi)/2
                match(rate,exp['owner_irr'],f'{name}.{n}.{label}.irr')
                for discount in c['comparison_discount_rates']:
                    match(valuation(rows,multiple,n,discount),exp['comparison_entry_prices'][str(discount)],f'{name}.{n}.{label}.reverse_price{discount}')
    crossings=[]
    for exp in r['reverse_growth']:
        n=exp['horizon'];rate=exp['comparison_rate'];multiple=exp['terminal_multiple'];valid=[]
        for step in range(601):
            g=step/1000;pv=valuation(path(i['scenarios']['working'],growth=g),multiple,n,rate)
            if pv is not None:valid.append((g,pv))
        first=next(((g,pv) for g,pv in valid if pv>=i['reference_price_inr']),None)
        match(first[0] if first else None,exp['minimum_funded_growth_on_grid'],f'growth{n}.{rate}')
        match(max((v for _,v in valid),default=None),exp['largest_funded_supported_price'],f'growthmax{n}.{rate}')
        crossings.append({'horizon':n,'comparison_rate':rate,'minimum_funded_growth':first[0] if first else None})
    status='PASS_CONDITIONAL_ARITHMETIC' if not errors else 'FAIL'
    return {'status':status,'runtime':platform.python_version(),'reviewed_result_sha256':hashlib.sha256((folder/'results.json').read_bytes()).hexdigest(),'comparisons':count,'annual_rows':len(csvrows),'paths':summaries,'reverse_growth_checks':crossings,'errors':errors,'independent_market_trial_increment':0,'independent_validation_increment':0,'limits':['Shared inputs and analytical operating responses are not validated by arithmetic.','Working funding depends on optional strategic deferral with full catch-up and a separately assumed revenue penalty.','The 13crore warranty normalization is an assumption, not a confirmed audited quantum.','Terminal EBITDA-after-leases multiples differ from funded-cash multiples used elsewhere.','The joint-stress liquidity gap is a conditional scenario, not a prediction of default.']}

def main():
 p=argparse.ArgumentParser();p.add_argument('--case-dir',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();o=review(a.case_dir);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(o,indent=2)+'\n');print(o['status'],o['comparisons'],o['annual_rows']);assert not o['errors'],o['errors'][:3]
if __name__=='__main__':main()
