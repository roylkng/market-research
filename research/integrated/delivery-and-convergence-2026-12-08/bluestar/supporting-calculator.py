from pathlib import Path
import hashlib,json,platform,sys
assert platform.python_version()=='3.12.14'
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
d=json.loads((root/'supporting-input.json').read_text());c=d['customer_payback']
r=json.loads((root/'results.json').read_text())
rows=[]
for load in c['annual_delivered_cooling_kwh']:
    electricity_low=load/c['less_efficient_iseer'];electricity_high=load/c['more_efficient_iseer']
    savings=(electricity_low-electricity_high)*c['electricity_tariff_inr_per_kwh']
    rows.append({'annual_delivered_cooling_kwh':load,'electricity_use_less_efficient_kwh':electricity_low,'electricity_use_more_efficient_kwh':electricity_high,'annual_savings_inr':savings,'simple_payback_years':c['upfront_price_premium_inr']/savings})
capital={}
base=r['derived_base']['revenue']
for name,s in r['scenarios'].items():
    capital[name]={}
    for h,v in s['horizons'].items():
        snap=v['operating_snapshot']
        capital[name][h]={'realized_revenue_cagr':(snap['revenue']/base)**(1/int(h))-1,'terminal_revenue':snap['revenue'],'terminal_ebitda_margin':snap['ebitda_margin'],'terminal_core_working_capital':snap['core_working_capital']}
res={'schema':d['schema'],'runtime':platform.python_version(),'core_result_sha256':hashlib.sha256((root/'results.json').read_bytes()).hexdigest(),'customer_illustrations':rows,'commercial_simple_payback_years':c['commercial_retrofit_investment_cr']/(c['commercial_current_energy_bill_cr']*c['commercial_energy_saving_fraction']),'unresolved_6664_cash_per_share_inr':d['owner_sensitivity']['cash_normalization_change_cr']/r['derived_base']['shares_cr'],'scenario_growth':capital}
(out/'supporting-results.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res,indent=2))
