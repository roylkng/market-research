"""RateGain finite-funding scenario arithmetic, INR crore, model years not fiscal guidance.
Run: python model.py. Writes model-results.json beside script. No external dependencies.
"""
from pathlib import Path
import json, copy
ROOT = Path(__file__).resolve().parent
COMMON = dict(price=662.10, price_date='2026-11-30', balance_date='2026-09-30', shares_cr=118549587/1e7,
              opening_cash=232.169+7.037, opening_debt=448.353+284.897,
              annualized_h1_revenue=1530.414*2, minimum_cash=150.0, mandatory_repay_years=3,
              ordinary_sbc_addback_rate=.002, claim_usd_m=29.0,
              entry_cost_rate=.005, exit_cost_rate=.005)
CASES = {
 'stress': dict(revenue_y1=2900., growth_y2_y5=.05,growth_y6_y10=.04,margin_y1=.18,margin_y5=.18,
  capex_rate=.01,lease_cash_rate=.005,incremental_nwc_rate=.25,operating_cash_rate=.06,
  tax_rate=.28,interest_rate=.09,annual_dilution=.01,claim_usdinr=105.,exit_multiple_5=14.,exit_multiple_10=12.,
  equity_issue_price_fraction=.60,extra_working_capital_y1=0.),
 'working': dict(revenue_y1=3100., growth_y2_y5=.12,growth_y6_y10=.08,margin_y1=.23,margin_y5=.23,
  capex_rate=.0075,lease_cash_rate=.004,incremental_nwc_rate=.15,operating_cash_rate=.05,
  tax_rate=.26,interest_rate=.07,annual_dilution=.005,claim_usdinr=95.,exit_multiple_5=18.,exit_multiple_10=18.,
  equity_issue_price_fraction=.75,extra_working_capital_y1=0.),
 'success': dict(revenue_y1=3100., growth_y2_y5=.18,growth_y6_y10=.12,margin_y1=.23,margin_y5=.25,
  capex_rate=.01,lease_cash_rate=.004,incremental_nwc_rate=.12,operating_cash_rate=.05,
  tax_rate=.25,interest_rate=.065,annual_dilution=.005,claim_usdinr=95.,exit_multiple_5=22.,exit_multiple_10=22.,
  equity_issue_price_fraction=.75,extra_working_capital_y1=0.),
 'funding_failure_stress': dict(revenue_y1=2600., growth_y2_y5=.00,growth_y6_y10=.03,margin_y1=.14,margin_y5=.14,
  capex_rate=.0125,lease_cash_rate=.005,incremental_nwc_rate=.25,operating_cash_rate=.06,
  tax_rate=.28,interest_rate=.10,annual_dilution=.01,claim_usdinr=105.,exit_multiple_5=12.,exit_multiple_10=10.,
  equity_issue_price_fraction=.60,extra_working_capital_y1=75.)}

def run_case(name, overrides=None):
 p=copy.deepcopy(CASES[name]);p.update(overrides or {})
 p.setdefault('excess_cash_value_fraction',1.)
 p.setdefault('annual_unproductive_acquisition_spend',0.)
 c=COMMON;debt=c['opening_debt'];cash=c['opening_cash'];shares=c['shares_cr'];prevrev=c['annualized_h1_revenue']
 opening_buffer=max(c['minimum_cash'],prevrev*p['operating_cash_rate'])
 prior_buffer=opening_buffer
 rows=[];funding_total=0.;total_principal=0.
 claims_total=c['claim_usd_m']*p['claim_usdinr']/10
 for year in range(1,11):
  revenue=p['revenue_y1'] if year==1 else prevrev*(1+(p['growth_y2_y5'] if year<=5 else p['growth_y6_y10']))
  margin=p['margin_y1']+(p['margin_y5']-p['margin_y1'])*min(year-1,4)/4
  ebitda=revenue*margin # excludes finite Sojern awards, includes ordinary equity SBC
  sbc_addback=revenue*c['ordinary_sbc_addback_rate']
  capex=revenue*p['capex_rate'];leases=revenue*p['lease_cash_rate']
  interest=debt*p['interest_rate'] # opening debt rate, ignores within-year repayment savings
  # Cash tax proxy: no amortization tax shield, no finite award deductibility benefit.
  tax=max(0.,ebitda-leases-capex-interest)*p['tax_rate']
  nwc=max(revenue-prevrev,0.)*p['incremental_nwc_rate']+(p['extra_working_capital_y1'] if year==1 else 0.)
  claims=claims_total/3 if year<=3 else 0. # conservative cash schedule assumption, NOT disclosed vesting schedule
  acquisition_spend=p['annual_unproductive_acquisition_spend']
  owner_cash_before_principal=ebitda+sbc_addback-capex-leases-interest-tax-nwc-claims-acquisition_spend
  buffer=max(c['minimum_cash'],revenue*p['operating_cash_rate'])
  buffer_growth=max(buffer-prior_buffer,0.)
  mandatory=min(debt,c['opening_debt']/c['mandatory_repay_years']) if year<=c['mandatory_repay_years'] else debt
  cash_available=cash+owner_cash_before_principal
  funding=max(0.,buffer+mandatory-cash_available)
  # A shortfall is funded only by a disclosed hypothetical discounted equity issue.
  # If capital cannot be raised, mandatory debt service cannot be met in this branch.
  shares*=1+p['annual_dilution']
  issue_price=c['price']*p['equity_issue_price_fraction']
  new_shares=funding/issue_price
  shares+=new_shares
  cash_available+=funding
  principal=min(debt,max(mandatory,cash_available-buffer))
  cash=cash_available-principal;debt-=principal
  funding_total+=funding;total_principal+=principal
  # Terminal earnings reserve ordinary SBC as cash cost, avoiding free perpetual dilution.
  unlevered_tax=max(0.,ebitda-leases-capex)*p['tax_rate']
  # Annual funding already retains the buffer in cash. Terminal distributable cash
  # must also fund the increment before capitalizing its sustainable run rate.
  normalized_owner_cash=ebitda-capex-leases-unlevered_tax-max(revenue-prevrev,0.)*p['incremental_nwc_rate']-buffer_growth
  rows.append(dict(year=year,revenue=revenue,adjusted_ebitda_margin=margin,adjusted_ebitda=ebitda,
   ordinary_sbc_addback=sbc_addback,capex=capex,lease_cash=leases,interest=interest,cash_tax=tax,
   incremental_working_capital=nwc,finite_employee_claim_cash=claims,unproductive_acquisition_cash=acquisition_spend,
   owner_cash_before_principal=owner_cash_before_principal,
   debt_principal=principal,ending_debt=debt,ending_cash=cash,operating_cash_buffer=buffer,
   prior_operating_cash_buffer=prior_buffer,operating_cash_buffer_growth=buffer_growth,
   funding_equity_cash=funding,funding_issue_price=issue_price,funding_new_shares_cr=new_shares,
   ending_shares_cr=shares,normalized_unlevered_owner_cash=normalized_owner_cash))
  prevrev=revenue;prior_buffer=buffer
 horizons={}
 for n in (5,10):
  r=rows[n-1];multiple=p[f'exit_multiple_{n}']
  excess_cash=max(r['ending_cash']-r['operating_cash_buffer'],0.)*p['excess_cash_value_fraction']
  ev=r['normalized_unlevered_owner_cash']*multiple
  equity=ev+excess_cash-r['ending_debt'];terminal_price=max(0.,equity/r['ending_shares_cr'])
  entry_cash_per_share=c['price']*(1+c['entry_cost_rate'])
  net_exit_cash_per_share=terminal_price*(1-c['exit_cost_rate'])
  reverse_price_before_discount=net_exit_cash_per_share/(1+c['entry_cost_rate'])
  horizons[str(n)]=dict(years=n,exit_owner_cash_multiple=multiple,terminal_ev=ev,terminal_equity=equity,
   terminal_price=terminal_price,entry_cash_per_share=entry_cash_per_share,net_exit_cash_per_share=net_exit_cash_per_share,
   excess_cash=excess_cash,cagr=(net_exit_cash_per_share/entry_cash_per_share)**(1/n)-1,
   reverse_price_10pct=reverse_price_before_discount/1.10**n,
   reverse_price_12pct=reverse_price_before_discount/1.12**n,
   reverse_price_15pct=reverse_price_before_discount/1.15**n,
   reverse_price_18pct=reverse_price_before_discount/1.18**n,
   funding_equity_total=sum(x['funding_equity_cash'] for x in rows[:n]),
   cumulative_owner_cash_before_principal=sum(x['owner_cash_before_principal'] for x in rows[:n]),
   terminal_value_share=ev/equity if equity>0 else None)
 assert all(x['ending_cash']+1e-7>=x['operating_cash_buffer'] for x in rows)
 assert abs(total_principal-c['opening_debt'])<1e-6
 assert abs(sum(x['finite_employee_claim_cash'] for x in rows)-claims_total)<1e-6
 assert all(x['ending_debt']>=-1e-7 for x in rows)
 return dict(parameters=p,opening_operating_cash_buffer=opening_buffer,claim_cash_total=claims_total,
             annual=rows,horizons=horizons,total_equity_funding=funding_total)

def main():
 results={n:run_case(n) for n in CASES}
 # Isolate price dependence on valuation and ordinary owner dilution.
 sensitivities={}
 for mult in [12.,15.,18.,22.]:
  x=run_case('working',dict(exit_multiple_5=mult,exit_multiple_10=mult))
  sensitivities[f'working_exit_{mult:g}x']=x['horizons']
 for margin in [.20,.21,.23,.25]:
  x=run_case('working',dict(margin_y1=margin,margin_y5=margin))
  sensitivities[f'working_margin_{margin:.0%}']=x['horizons']
 for dilution in [0.,.005,.015]:
  x=run_case('working',dict(annual_dilution=dilution))
  sensitivities[f'working_dilution_{dilution:.1%}']=x['horizons']
 for haircut in [.25,.50]:
  x=run_case('working',dict(excess_cash_value_fraction=1-haircut))
  sensitivities[f'working_excess_cash_haircut_{haircut:.0%}']=x['horizons']
 for spend in [50.,100.]:
  x=run_case('working',dict(annual_unproductive_acquisition_spend=spend))
  sensitivities[f'working_annual_unproductive_acquisition_{spend:g}cr']=x['horizons']
 opening_buffer=results['working']['opening_operating_cash_buffer']
 opening_excess_cash=max(COMMON['opening_cash']-opening_buffer,0.)
 entry_ev=COMMON['price']*COMMON['shares_cr']+COMMON['opening_debt']-opening_excess_cash
 entry_normalized_cash_multiple=entry_ev/results['working']['annual'][0]['normalized_unlevered_owner_cash']
 for name in ['working','success']:
  x=run_case(name,dict(exit_multiple_5=entry_normalized_cash_multiple,exit_multiple_10=entry_normalized_cash_multiple))
  sensitivities[f'{name}_unchanged_entry_normalized_cash_multiple']=x['horizons']
 # Five-year target language translated to acquisition funding, without crediting revenue free of cost.
 organic_fy31=3100*1.15**4;target=1000*95/10;gap=target-organic_fy31
 option=dict(fy27_revenue=3100,organic_cagr=.15,years=4,assumed_usdinr=95,target_revenue=target,
  organic_revenue=organic_fy31,target_revenue_gap=gap,required_organic_cagr=(target/3100)**.25-1,
  acquired_revenue_at_start_fy28_if_grows_15pct=gap/1.15**3,
  illustrative_acquisition_price_revenue_multiples=[1.5,2.5],
  acquisition_cash_cost_if_bought_start_fy28=[gap/1.15**3*x for x in [1.5,2.5]],
  note='Hypothetical purchase-price bounds, not guidance, deal terms or target valuation. No acquisition included in return cases.')
 cashbridge=dict(units='INR crore',fy25_cfo=119.974,fy25_capex=6.486,fy25_lease_principal=2.333,
  fy25_lease_interest=1.223,fy25_finance_interest=.034,fy25_selected_residual=109.898,
  fy26_cfo=233.709,fy26_capex=4.147,fy26_lease_principal=5.869,fy26_lease_interest=1.515,
  fy26_finance_interest=35.970,fy26_selected_residual=186.208,
  h1fy26_cfo=50.195,h1fy26_capex=2.701,h1fy26_lease_principal=1.366,h1fy26_lease_interest=.574,
  h1fy26_finance_interest=.013,h1fy26_selected_residual=45.541,
  h1fy27_cfo=286.586,h1fy27_capex=4.321,h1fy27_issuer_fcf=282.265,
  h1fy27_lease_principal=4.450,h1fy27_lease_interest=.929,h1fy27_finance_interest=29.943,
  h1fy27_selected_residual=246.943,h1fy27_loan_principal=211.544,h1fy27_post_principal=35.399,
  ttm_selected_residual=387.610,ttm_reported_pat=266.074,
  note='Selected residual is not distributable cash. It precedes unpaid employment claims and ordinary equity dilution. Perimeters differ after Sojern, and issuer says H1 collections had one-time acceleration.')
 mcap=COMMON['price']*COMMON['shares_cr']
 out=dict(common=COMMON,market_cap=mcap,enterprise_value_before_finite_claims=entry_ev,
          entry_operating_cash_buffer=opening_buffer,entry_excess_cash=opening_excess_cash,
          enterprise_value_cash_convention='Deduct only cash above the working-case required operating buffer, consistent with exit excess cash.',
          entry_ev_to_working_year1_normalized_owner_cash=entry_normalized_cash_multiple,
          cash_bridge=cashbridge,cases=results,sensitivities=sensitivities,billion_dollar_option=option)
 (ROOT/'model-results.json').write_text(json.dumps(out,indent=2)+'\n')
 (ROOT/'model-inputs.json').write_text(json.dumps(dict(common=COMMON,cases=CASES),indent=2)+'\n')
 for n,r in results.items():
  print(n,[(y,round(z['terminal_price'],1),round(100*z['cagr'],2),round(z['reverse_price_15pct'],1),round(z['funding_equity_total'],1)) for y,z in r['horizons'].items()])
 print('market_cap',round(mcap,3),'option',option)
if __name__=='__main__':main()
