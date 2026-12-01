#!/usr/bin/env python3
"""Reproduce published calculations and check cash/ownership identities.

No source download and no modification of original artifacts. This verifies
arithmetic and scope assertions, not the commercial assumptions or future alpha.
"""
from pathlib import Path
import csv
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close(a,b):
    assert abs(a-b)<1e-6*max(1,abs(a),abs(b)), (a,b)


def horizon_check(h, flow_key, irr_key, entry_cost):
    flows=h[flow_key]
    npv=sum(v/(1+h[irr_key])**i for i,v in enumerate(flows))
    close(npv,0)
    for target,price in h['reverse_entry_prices'].items():
        r=float(target)/100
        close(price*(1+entry_cost),sum(v/(1+r)**i for i,v in enumerate(flows[1:],1)))


def main():
    assert platform.python_version()=='3.12.14',platform.python_version()
    specs=[('tipsmusic','calculate.py',['inputs.json'],['results.json']),
           ('indiamart','calculate.py',['inputs.json'],['results.json']),
           ('polymedicure','calculate.py',['assumptions.json'],['results.json','annual.csv']),
           ('rategain','analysis.py',['refresh-inputs.json'],['refresh-results.json'])]
    verified=[]
    with tempfile.TemporaryDirectory(prefix='customer-returns-verification-') as directory:
        parent=Path(directory)/'integrated'
        packet=parent/ROOT.name
        for lane,script,inputs,outputs in specs:
            target=packet/lane
            target.mkdir(parents=True)
            for name in [script,*inputs]:
                shutil.copy2(ROOT/lane/name,target/name)
            if lane=='rategain':
                prior=parent/'option-economics-2026-12-01'/'rategain'
                prior.mkdir(parents=True)
                shutil.copy2(ROOT.parent/'option-economics-2026-12-01'/'rategain'/'model-results.json',prior/'model-results.json')
            subprocess.run([sys.executable,str(target/script)],check=True,capture_output=True,text=True)
            for name in outputs:
                assert digest(target/name)==digest(ROOT/lane/name),f'{lane}/{name} changed'
                verified.append(f'{lane}/{name}')

    prices={r['TckrSymb']:r for r in read(ROOT/'market_reference.json')['selected']}
    tips,india,poly,rate=[read(ROOT/path) for path in ('tipsmusic/results.json','indiamart/results.json','polymedicure/results.json','rategain/refresh-results.json')]
    refs=[('TIPSMUSIC',tips['security']['price'],tips['security']['isin']),
          ('INDIAMART',india['security']['price'],india['security']['isin']),
          ('POLYMED',read(ROOT/'polymedicure/assumptions.json')['reference']['price'],'INE205C01021'),
          ('RATEGAIN',rate['price'],'INE0CLI01024')]
    for symbol,price,isin in refs:
        row=prices[symbol]
        assert row['TradDt']=='2026-12-01' and row['SctySrs']=='EQ' and row['ISIN']==isin
        close(float(row['ClsPric']),price)
    rows_checked=0
    for case in tips['cases'].values():
        for row in case['annual']:
            close(row['opening_cash']+row['cash_before_nwc']-row['incremental_nwc']-row['distribution'],row['closing_cash'])
            close(row['fully_funded_owner_cash'],row['cash_before_nwc']-row['incremental_nwc']-row['operating_cash_growth'])
            assert row['funding_headroom']>=-1e-7
            rows_checked+=1
        for n,h in case['horizons'].items():
            horizon_check(h,'cash_flows_per_share','irr',.005)
            close(h['forward_terminal_owner_cash'],case['annual'][int(n)]['fully_funded_owner_cash'])
    a=read(ROOT/'indiamart/inputs.json')['common_assumptions']
    for case in india['cases'].values():
        for row in case['annual']:
            close(row['opening_cash']+row['cash_flow_after_funding']-row['distribution'],row['closing_cash'])
            close(row['funded_owner_cash'],row['cash_before_working_capital']+row['change_contract_liabilities']-row['change_other_nwc']-row['change_reserve'])
            assert row['liquidity_headroom']>=-1e-7
            rows_checked+=1
        for n,h in case['horizons'].items():
            horizon_check(h,'cash_flows_per_share','irr',.005)
            end=case['annual'][int(n)-1]
            close(h['required_reserve_income_in_terminal_value'],(end['required_liquidity_reserve']-a['base_operating_reserve'])*a['after_tax_treasury_cash_yield'])
            close(h['terminal_excess_cash_added_once'],end['closing_cash']-end['required_liquidity_reserve'])
            close(h['terminal_enterprise_value'],max(0,h['forward_owner_cash_including_required_reserve_income']*h['terminal_multiple']))
    with (ROOT/'polymedicure/annual.csv').open() as f:
        for raw in csv.DictReader(f):
            row={k:float(v) for k,v in raw.items() if k!='scenario'}
            close(row['opening_cash']+row['cash_before_operating_buffer_growth']-row['debt_principal_repaid']-row['acquisition_and_deferred_payments']-row['legacy_dividend_settlement_cash']-row['dividend'],row['closing_cash'])
            close(row['opening_debt']-row['debt_principal_repaid'],row['closing_debt'])
            assert row['excess_cash_after_all_reserves']>=-1e-7
            if row['year'] in (6,11):
                close(row['debt_principal_repaid'],0)
                close(row['acquisition_and_deferred_payments'],0)
            rows_checked+=1
    for case in poly['scenarios'].values():
        for h in case['horizons'].values():
            horizon_check(h,'per_share_cashflows_with_terminal_proceeds','after_cost_irr',.005)
            close(h['capitalized_annual_cash_or_ebitda'],h['next_year_cash_after_all_growth'])
    for case in rate['cases'].values():
        for n,h in case.items():
            close(h['entry_cash_per_share']*(1+h['cagr'])**int(n),h['net_exit_cash_per_share'])
            close(h['reverse_price_12pct']*1.005*1.12**int(n),h['net_exit_cash_per_share'])
    print(json.dumps({'status':'PASS','exact_outputs':verified,'annual_cash_rows':rows_checked,
                      'source_security_and_close_checks':4,'new_independent_market_trials':0,
                      'new_independent_validation_evidence':0},indent=2))


if __name__=='__main__':
    main()
