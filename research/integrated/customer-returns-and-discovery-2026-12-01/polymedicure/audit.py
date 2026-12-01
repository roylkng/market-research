"""Independent output-level conservation/custody checks, no calculator import.
These checks verify financial bookkeeping and reproducibility, not forecast validity.
"""
import csv, hashlib, io, json, math, subprocess, sys, zipfile
from pathlib import Path
R=Path(__file__).resolve().parent
A=json.loads((R/'assumptions.json').read_text())
B=json.loads((R/'results.json').read_text())
rows=[]
with (R/'annual.csv').open() as f:
    for raw in csv.DictReader(f):
        rows.append({k:(v if k=='scenario' else float(v)) for k,v in raw.items()})
errors=[]

def eq(a,b,where,tol=1e-7):
    if abs(a-b)>tol:
        errors.append({'where':where,'actual':a,'expected':b,'error':a-b})

by={}
for row in rows:
    k,y=row['scenario'],int(row['year'])
    by.setdefault(k,{})[y]=row
    operation=(row['ebitda']-row['lease_cash']-row['cash_interest']-row['cash_tax']-
        row['nwc_investment']-row['maintenance_capex']-row['expansion_capex']-
        row['relocation_capex']-row['quality_registration_cash']-row['nci_economic_cash_allowance'])
    eq(operation,row['cash_before_operating_buffer_growth'],f'{k}/{y}/operating cash')
    eq(operation-row['operating_buffer_growth'],row['owner_cash_after_buffer_growth'],f'{k}/{y}/funded owner cash')
    cash=(row['opening_cash']+operation-row['debt_principal_repaid']-
          row['acquisition_and_deferred_payments']-row['legacy_dividend_settlement_cash']-row['dividend'])
    eq(cash,row['closing_cash'],f'{k}/{y}/cash conservation')
    eq(row['opening_debt']-row['debt_principal_repaid'],row['closing_debt'],f'{k}/{y}/debt conservation')
    eq(row['closing_cash']-row['required_operating_buffer']-row['future_obligation_reserve'],row['excess_cash_after_all_reserves'],f'{k}/{y}/reserve conservation')
    if y>1:
        eq(row['opening_cash'],by[k][y-1]['closing_cash'],f'{k}/{y}/cash continuity')
        eq(row['opening_debt'],by[k][y-1]['closing_debt'],f'{k}/{y}/debt continuity')
    if y>=5:
        eq(row['acquisition_and_deferred_payments'],0,f'{k}/{y}/no past earnouts in terminal cash')
        eq(row['legacy_dividend_settlement_cash'],0,f'{k}/{y}/no legacy dividend in terminal cash')
        eq(row['nci_economic_cash_allowance'],0,f'{k}/{y}/NCI purchased')
    if y>=6:
        for field in ['debt_principal_repaid','relocation_capex','quality_registration_cash']:
            eq(row[field],0,f'{k}/{y}/recurring excludes {field}')
    if row['closing_cash'] < row['required_operating_buffer']-1e-7:
        errors.append({'where':f'{k}/{y}/cash below buffer'})
terminal_checks=0
reverse_checks=0
for name,sc in B['scenarios'].items():
    collections=[sc['horizons'],sc['unchanged_ev_ebitda']]
    collections+=list(sc['terminal_multiple_sensitivity'].values())
    collections+=list(sc['normalized_growth_cash_sensitivity'].values())
    collections+=list(sc['ebitda_multiple_sensitivity'].values())
    for coll in collections:
        for hs,out in coll.items():
            h=int(hs);row,nxt=by[name][h],by[name][h+1]
            if out['metric']=='funded_cash' and out['normalized_terminal_growth'] is None:
                eq(out['capitalized_annual_cash_or_ebitda'],nxt['owner_cash_after_buffer_growth'],f'{name}/{h}/nextyear cash')
            expected_eq=(max(0,out['capitalized_annual_cash_or_ebitda'])*out['terminal_multiple']+
                         row['closing_cash']-row['required_operating_buffer']-
                         row['future_obligation_reserve']-row['closing_debt'])
            eq(out['terminal_gross_equity_value'],max(0,expected_eq),f'{name}/{h}/terminal conservation')
            flows=out['per_share_cashflows_with_terminal_proceeds']
            eq(sum(v/(1+out['after_cost_irr'])**i for i,v in enumerate(flows)),0,f'{name}/{h}/IRR NPV',1e-5)
            for target,price in out['reverse_entry_prices'].items():
                r=float(target)/100
                npv=-price*(1+A['reference']['entry_cost'])+sum(flows[i]/(1+r)**i for i in range(1,len(flows)))
                eq(npv,0,f'{name}/{h}/{target}/reverse PV',1e-5)
                reverse_checks+=1
            terminal_checks+=1
custody=[]
for s in json.loads((R/'source_manifest.json').read_text())['sources']:
    data=Path(s['original_path']).read_bytes()
    sh=hashlib.sha256(data).hexdigest()
    eq(len(data),s['bytes'],s['source_id']+'/source length',0)
    if sh!=s['sha256']:
        errors.append({'where':s['source_id']+'/source SHA256'})
    custody.append(s['source_id'])
price_source=next(s for s in json.loads((R/'source_manifest.json').read_text())['sources'] if s['source_id']=='S14')
with zipfile.ZipFile(price_source['original_path']) as z:
    market=list(csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode('utf-8-sig'))))
    matched=[x for x in market if x['TckrSymb']=='POLYMED' and x['SctySrs']=='EQ']
    assert len(matched)==1
    eq(float(matched[0]['ClsPric']),A['reference']['price'],'official close',0)
    assert matched[0]['ISIN']==A['reference']['isin']
outputs=['results.json','annual.csv']
before={f:hashlib.sha256((R/f).read_bytes()).hexdigest() for f in outputs}
subprocess.run([sys.executable,str(R/'calculate.py')],check=True,capture_output=True)
after={f:hashlib.sha256((R/f).read_bytes()).hexdigest() for f in outputs}
assert before==after,'Nondeterministic model output'
tracked=['assumptions.json','calculate.py','results.json','annual.csv','audit.py','README.md','source_manifest.json','sources.md','claims.json']
validation={'status':'PASS' if not errors else 'FAIL','scope':'Output-level conservation, return identities, repeat execution and source-byte custody. Not independent source interpretation or commercial validation.',
    'cash_ledger_rows_checked':len(rows),'investment_year_rows':30,'terminal_only_year11_rows':3,
    'terminal_valuation_rows_checked':terminal_checks,'reverse_PV_identities_checked':reverse_checks,
    'selected_original_files_rehashed':len(custody),'official_close_zip_rows':len(market),
    'deterministic_output_files':outputs,'errors':errors,
    'hashes':{f:hashlib.sha256((R/f).read_bytes()).hexdigest() for f in tracked}}
(R/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')
print(json.dumps(validation,indent=2))
if errors:raise SystemExit(1)
