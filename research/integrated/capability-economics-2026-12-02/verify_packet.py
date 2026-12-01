#!/usr/bin/env python3
"""Reproduce calculations and check cash conservation, ownership and exit bridges.

The checks establish numerical consistency. They do not validate assumptions,
commercial forecasts, customer claims or investment performance.
"""
from pathlib import Path
import csv
import datetime as dt
import hashlib
import importlib.util
import json
import platform
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close(a, b):
    assert abs(a-b) <= 1e-6 * max(1, abs(a), abs(b)), (a, b)


def return_check(result, flows_key, reverse_key, entry_cost=.005):
    if result.get('irr') is None:
        return
    flows = result[flows_key]
    close(sum(v/(1+result['irr'])**t for t, v in enumerate(flows)), 0)
    for target, price in result[reverse_key].items():
        rate = float(target)/100
        close(price*(1+entry_cost), sum(v/(1+rate)**t for t, v in enumerate(flows[1:], 1)))


def reproduce():
    names = []
    draft_names = []
    with tempfile.TemporaryDirectory(prefix='capability-economics-check-') as directory:
        parent = Path(directory)/'integrated'
        packet = parent/ROOT.name
        for lane, inputs, outputs in [
            ('shaily', ['inputs.json'], ['results.json', 'annual.csv']),
            ('cartrade', ['inputs.json'], ['results.json', 'annual.csv']),
            ('discovery', ['inputs.json', 'assumptions.json', 'price_reference.json'], ['results.json', 'project_annual.csv']),
            ('rategain', ['inputs.json'], ['results.json', 'annual.csv']),
        ]:
            target = packet/lane
            target.mkdir(parents=True)
            for name in ['calculate.py', *inputs]:
                shutil.copy2(ROOT/lane/name, target/name)
            if lane == 'rategain':
                for old_packet, files in [
                    ('option-economics-2026-12-01', ['model.py', 'model-inputs.json', 'model-results.json']),
                    ('customer-returns-and-discovery-2026-12-01', ['refresh-results.json']),
                ]:
                    old_target = parent/old_packet/'rategain'
                    old_target.mkdir(parents=True)
                    for name in files:
                        shutil.copy2(ROOT.parent/old_packet/'rategain'/name, old_target/name)
            subprocess.run([sys.executable, str(target/'calculate.py')], check=True, capture_output=True, text=True)
            for name in outputs:
                assert digest(target/name) == digest(ROOT/lane/name), f'{lane}/{name} differs'
                names.append(f'{lane}/{name}')
        draft_source = ROOT/'cartrade/superseded-draft'
        draft_target = packet/'cartrade/superseded-draft'
        draft_target.mkdir(parents=True)
        for name in ['calculate.py', 'inputs.json']:
            shutil.copy2(draft_source/name, draft_target/name)
        subprocess.run([sys.executable, str(draft_target/'calculate.py')], check=True, capture_output=True, text=True)
        for name in ['results.json', 'annual.csv']:
            assert digest(draft_target/name) == digest(draft_source/name), f'Superseded CarTrade {name} differs'
            draft_names.append(f'cartrade/superseded-draft/{name}')
    return names, draft_names


def main():
    assert platform.python_version() == '3.12.14', platform.python_version()
    outputs, draft_outputs = reproduce()
    market = read(ROOT/'market_reference.json')
    prices = {r['TckrSymb']: r for r in market['selected']}
    shaily = read(ROOT/'shaily/results.json')
    car = read(ROOT/'cartrade/results.json')
    rate = read(ROOT/'rategain/results.json')
    discovery = read(ROOT/'discovery/results.json')
    for symbol, isin, price in [
        ('SHAILY', 'INE151G01028', shaily['reference_price']),
        ('CARTRADE', 'INE290S01011', car['price']),
        ('RATEGAIN', 'INE0CLI01024', rate['price']),
        ('PRICOLLTD', 'INE726V01018', discovery['pricol']['price_rupees']),
        ('RISHABH', 'INE0N2P01017', discovery['rishabh']['price_rupees']),
        ('FOSECOIND', 'INE519A01011', discovery['foseco']['price_rupees']),
    ]:
        row = prices[symbol]
        assert row['TradDt'] == '2026-12-01' and row['SctySrs'] == 'EQ' and row['ISIN'] == isin
        close(float(row['ClsPric']), price)

    counts = {}
    shaily_rows = 0
    for case in shaily['scenarios'].values():
        for r in case['annual_rows']:
            principal = r['term_principal_paid'] + r['wc_principal_paid'] + r['project_principal_paid']
            borrowing = r['new_project_debt'] + r['new_wc_debt']
            close(r['opening_cash'] + r['cash_after_all_investment_before_principal'] - principal
                  + borrowing + r['equity_raised_net'] - r['distribution'], r['ending_cash'])
            close(r['opening_term_debt'] + r['opening_wc_debt'] + r['opening_project_debt']
                  + borrowing - principal, r['ending_debt'])
            close(r['equity_raised_gross'] - r['equity_issue_cost'], r['equity_raised_net'])
            close(r['starting_shares'] + r['new_rescue_shares'], r['ending_shares'])
            close(r['distribution']*1e7/r['ending_shares'], r['distribution_per_share'])
            close(sum(r[k] for k in ['maintenance_capex', 'capitalized_development', 'india_completion_capex',
                                    'abu_dhabi_build_capex', 'healthcare_further_capacity_capex', 'nonhealth_growth_capex']),
                  r['total_capex'])
            assert r['devices_million'] <= .8*r['available_nameplate_capacity_million'] + 1e-7
            shaily_rows += 1
        for horizons in case['returns'].values():
            for h in horizons.values():
                return_check(h, 'annual_cash_per_share_including_entry_and_exit', 'reverse_entries')
                if h.get('irr') is not None:
                    close(max(0, h['terminal_enterprise_value'] + h['terminal_excess_cash'] - h['terminal_debt']),
                          h['terminal_equity_value'])
                    end = case['annual_rows'][h['horizon']-1]
                    close(h['terminal_excess_cash'], max(0, end['ending_cash']-end['operating_reserve']))
    counts['shaily'] = shaily_rows

    car_inputs = read(ROOT/'cartrade/inputs.json')
    by_case = {}
    with (ROOT/'cartrade/annual.csv').open() as stream:
        for raw in csv.DictReader(stream):
            r = {k: float(v) for k, v in raw.items() if k not in ('scenario', 'period_end', 'funding_survives')}
            assert dt.date.fromisoformat(raw['period_end']) == dt.date(2026+int(r['year']), 12, 1)
            by_case.setdefault(raw['scenario'], []).append(r)
            close(r['cash_open_cr'] + r['owner_cash_before_finance_cr'] + r['treasury_income_aftertax_cr']
                  - r['debt_interest_cr'] + r['debt_draw_cr'] + r['equity_draw_cr']
                  - r['debt_repayment_cr'] - r['dividend_cr'], r['cash_close_cr'])
            close(r['debt_open_cr'] + r['debt_draw_cr'] - r['debt_repayment_cr'], r['debt_close_cr'])
            close(r['owner_core_cash_cr'] + r['owner_transaction_cash_cr'], r['owner_cash_before_finance_cr'])
            close(r['dividend_cr']*1e7/r['diluted_shares'], r['dividend_per_share'])
            assert r['debt_close_cr'] <= car_inputs['common']['max_debt_cr'] + 1e-7
    for name, case in car['scenarios'].items():
        rows = by_case[name]
        close(sum(r['equity_draw_cr'] for r in rows), case['rescue_equity_cr'])
        assert case['rescue_equity_cr'] <= car_inputs['common']['max_rescue_equity_cr'] + 1e-7
        close(rows[-1]['diluted_shares'], car_inputs['raw']['fully_diluted_shares']
              + case['rescue_equity_cr']*1e7/car_inputs['common']['rescue_issue_price'])
        for hs in [case['years'], case.get('constant_entry_multiple', {})]:
            for h in hs.values():
                return_check(h, 'cashflows_per_share', 'reverse_entry_rupees')
                if h.get('irr') is not None:
                    close(h['terminal_operating_value_cr'], max(0, h['terminal_owner_cash_cr'])*h['terminal_multiple'])
                    close(h['terminal_equity_value_cr'], max(0, h['terminal_operating_value_cr']
                          + h['terminal_surplus_cash_cr'] - h['ending_debt_cr']))
                    end = rows[h['horizon']-1]
                    close(h['terminal_surplus_cash_cr'], max(0, end['cash_close_cr']-end['operating_reserve_cr']))
    counts['cartrade'] = sum(map(len, by_case.values()))

    old_model = ROOT.parent/'option-economics-2026-12-01/rategain/model.py'
    spec = importlib.util.spec_from_file_location('pinned_rate_model', old_model)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for case in rate['cases'].values():
        cash, debt = module.COMMON['opening_cash'], module.COMMON['opening_debt']
        for r in case['annual']:
            close(cash+r['owner_cash_before_principal']+r['funding_equity_cash']-r['debt_principal'], r['ending_cash'])
            close(debt-r['debt_principal'], r['ending_debt'])
            assert r['ending_cash'] >= r['operating_cash_buffer']-1e-7
            cash, debt = r['ending_cash'], r['ending_debt']
        close(sum(r['finite_employee_claim_cash'] for r in case['annual']), case['claim_cash_total'])
        close(case['total_equity_funding'], 0)
        for h in case['horizons'].values():
            close(h['entry_cash_per_share']*(1+h['cagr'])**h['years'], h['net_exit_cash_per_share'])
            close(h['terminal_equity'], h['terminal_ev']+h['excess_cash']-case['annual'][h['years']-1]['ending_debt'])
    for solved in rate['required_growth']:
        close(solved['realized_model_return'], solved['target_return'])
        close(solved['equity_funding_cr'], 0)
    counts['rategain'] = sum(len(case['annual']) for case in rate['cases'].values())

    projects = {}
    with (ROOT/'discovery/project_annual.csv').open() as stream:
        for raw in csv.DictReader(stream):
            r = {k: float(v) for k, v in raw.items() if k != 'case'}
            projects.setdefault(raw['case'], []).append(r)
            close(r['ebitda_cr']-r['cash_tax_cr']-r['growth_capex_cr']-r['maintenance_cr']
                  -r['working_capital_investment_cr']+r['working_capital_recovery_cr'], r['unlevered_project_cash_cr'])
    for case in discovery['pricol']['project_cases']:
        rows = projects[case['name']]
        close(sum(r['growth_capex_cr'] for r in rows), 350)
        close(sum(r['unlevered_project_cash_cr']/(1+case['project_irr'])**r['year'] for r in rows), 0)
        close(sum(r['working_capital_recovery_cr'] for r in rows[:-1]), 0)
        close(rows[-1]['working_capital_recovery_cr'], .9*rows[-1]['working_capital_cr'])
    event = discovery['foseco']
    for row in event['event_sensitivities']:
        close((1+row['after_cost_annualized_return'])**row['holding_years']-1, row['after_cost_total_return'])
        assert 0 <= row['assumed_acceptance_fraction'] <= 1
    counts['discovery_project'] = sum(map(len, projects.values()))
    print(json.dumps({'status': 'PASS', 'exact_outputs': outputs, 'superseded_draft_exact_outputs': draft_outputs,
                      'annual_cash_rows_by_lane': counts,
                      'annual_cash_rows': sum(counts.values()), 'security_and_close_checks': 6,
                      'independent_market_trial_increment': 0, 'independent_validation_evidence_increment': 0}, indent=2))


if __name__ == '__main__':
    main()
