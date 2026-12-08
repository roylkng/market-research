"""Independently rebuild saved RateGain paths. No author calculator import.
Python3.12.14. Run --case-dir PATH --output PATH. Review is not predictive validation.
"""
import argparse, hashlib, json, platform
from pathlib import Path

def check(case_dir):
    assert platform.python_version() == '3.12.14'
    raw=(case_dir/'results.json').read_bytes()
    result=json.loads(raw)
    common=result['common']
    errors=[]
    checks=0
    def compare(value, expected, name):
        nonlocal checks
        checks+=1
        if abs(value-expected)>max(1e-8,abs(expected)*1e-11):errors.append({'field':name,'rebuilt':value,'saved':expected})
    outputs={}
    for family in ['cases','sensitivities']:
        for name,data in result[family].items():
            p=data['parameters']
            balance=common['opening_cash']; debt=common['opening_debt']; shares=common['shares_cr']
            prior_sales=common['annualized_h1_revenue']
            reserve=max(common['minimum_cash'],prior_sales*p['operating_cash_rate'])
            total_raise=0.0; rebuilt=[]
            for t in range(1,11):
                sales=p['revenue_y1'] if t==1 else prior_sales*(1+(p['growth_y2_y5'] if t<6 else p['growth_y6_y10']))
                m=p['margin_y1']+(p['margin_y5']-p['margin_y1'])*min((t-1)/4,1)
                gross=sales*m
                investment=sales*p['capex_rate']; rent=sales*p['lease_cash_rate']
                finance=debt*p['interest_rate']; tax=max(0,gross-rent-investment-finance)*p['tax_rate']
                wc=max(0,sales-prior_sales)*p['incremental_nwc_rate']+(p['extra_working_capital_y1'] if t==1 else 0)
                award=common['claim_usd_m']*p['claim_usdinr']/30 if t<=3 else 0.0
                operating=gross+sales*common['ordinary_sbc_addback_rate']-investment-rent-finance-tax-wc-award-p['annual_unproductive_acquisition_spend']
                new_reserve=max(common['minimum_cash'],sales*p['operating_cash_rate'])
                contract=min(debt,common['opening_debt']/common['mandatory_repay_years']) if t<=common['mandatory_repay_years'] else debt
                raise_cash=max(0,new_reserve+contract-balance-operating)
                shares=shares*(1+p['annual_dilution'])+raise_cash/(common['price']*p['equity_issue_price_fraction'])
                resources=balance+operating+raise_cash
                repay=min(debt,max(contract,resources-new_reserve))
                balance=resources-repay;debt-=repay;total_raise+=raise_cash
                funded=gross-investment-rent-max(0,gross-rent-investment)*p['tax_rate']-max(0,sales-prior_sales)*p['incremental_nwc_rate']-max(0,new_reserve-reserve)
                row={'revenue':sales,'adjusted_ebitda':gross,'cash_tax':tax,'incremental_working_capital':wc,
                     'finite_employee_claim_cash':award,'owner_cash_before_principal':operating,'debt_principal':repay,
                     'ending_debt':debt,'ending_cash':balance,'operating_cash_buffer':new_reserve,
                     'funding_equity_cash':raise_cash,'ending_shares_cr':shares,'normalized_unlevered_owner_cash':funded}
                for field,value in row.items():compare(value,data['annual'][t-1][field],f'{family}.{name}.{t}.{field}')
                assert balance+1e-7>=new_reserve
                rebuilt.append(row); prior_sales=sales;reserve=new_reserve
            compare(total_raise,data['total_equity_funding'],name+'.total_funding')
            vals={}
            for n in [5,10]:
                row=rebuilt[n-1]
                multiple=p[f'exit_multiple_{n}']
                equity=row['normalized_unlevered_owner_cash']*multiple+max(0,row['ending_cash']-row['operating_cash_buffer'])*p['excess_cash_value_fraction']-row['ending_debt']
                proceeds=max(0,equity/row['ending_shares_cr'])*(1-common['exit_cost_rate'])
                ret=(proceeds/(common['price']*(1+common['entry_cost_rate'])))**(1/n)-1
                compare(ret,data['horizons'][str(n)]['cagr'],name+f'.return{n}')
                for hurdle in [10,12,15,18]:
                    price=proceeds/(1+common['entry_cost_rate'])/(1+hurdle/100)**n
                    compare(price,data['horizons'][str(n)][f'reverse_price_{hurdle}pct'],name+f'.reverse{n}.{hurdle}')
                vals[str(n)]={'cagr':ret,'terminal_equity':equity}
            outputs[f'{family}.{name}']={'annual_rows':10,'funding_cash_cr':total_raise,'horizons':vals}
    assert not errors,errors
    return {'status':'PASS_CONDITIONAL_ARITHMETIC','runtime':platform.python_version(),
            'reviewed_result_sha256':hashlib.sha256(raw).hexdigest(),'comparisons':checks,
            'paths':outputs,'independent_market_trial_increment':0,'independent_validation_increment':0,
            'scope':'Independent algebra using author inputs, no author model import. Tests cash, debt, reserve, claims, dilution, terminal capital and reverse prices.',
            'limits':['Input quality, future growth and margins are not validated by reproduction.',
                      'Stress returns require hypothetical rescue equity. They are not funded without that capital.',
                      'September synthetic balances are unchanged. December financing is not modeled as free cash or proven net debt reduction.',
                      'All residual cash accumulates for terminal value at par. Returns are CAGR, not a cash-distribution policy or executable trade.',
                      '7 December close precedes the after-close repayment disclosure. No tradability at that information set is claimed.']}

def main():
 p=argparse.ArgumentParser();p.add_argument('--case-dir',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 r=check(a.case_dir);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n')
 print(r['status'],r['comparisons'],'comparisons',len(r['paths']),'paths')
if __name__=='__main__':main()
