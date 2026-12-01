#!/usr/bin/env python3
"""Reproduce new numerical outputs without changing any published artifact."""
from pathlib import Path
import hashlib
import importlib.util
import json
import platform
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert platform.python_version() == '3.12.14', platform.python_version()
    verified = []
    specifications = [
        ('rategain', 'model.py', [], ['model-results.json', 'model-inputs.json']),
        ('fresh', 'calculate.py', [], ['ccl-results.json']),
        ('kfintech', 'calculate.py', ['assumptions.json'], ['results.json', 'annual.csv']),
    ]
    for relative, script, inputs, outputs in specifications:
        with tempfile.TemporaryDirectory(prefix='option-economics-') as directory:
            target = Path(directory)
            for name in [script, *inputs]:
                shutil.copy2(ROOT / relative / name, target / name)
            subprocess.run([sys.executable, str(target / script)], check=True, capture_output=True, text=True)
            for name in outputs:
                expected, actual = digest(ROOT / relative / name), digest(target / name)
                assert expected == actual, f'{relative}/{name} differs'
                verified.append({'path': f'{relative}/{name}', 'sha256': actual})

    # Garware reads hash-pinned prior files and prints JSON without mutating them.
    response = subprocess.run([sys.executable, str(ROOT / 'garware/calculate.py')],
                              check=True, capture_output=True)
    actual = hashlib.sha256(response.stdout).hexdigest()
    assert actual == digest(ROOT / 'garware/results.json'), 'Garware output differs'
    verified.append({'path': 'garware/results.json', 'sha256': actual})

    # Audit the current RateGain version in isolation, including review-result hashes.
    with tempfile.TemporaryDirectory(prefix='rategain-review-') as directory:
        target = Path(directory) / 'rategain'
        shutil.copytree(ROOT / 'rategain', target)
        subprocess.run([sys.executable, str(target / 'review/audit.py')], check=True, capture_output=True)
        assert digest(target / 'review/review-results.json') == digest(ROOT / 'rategain/review/review-results.json')
        verified.append({'path': 'rategain/review/review-results.json',
                         'sha256': digest(target / 'review/review-results.json')})

    # Independent funding/terminal identities on KFin. A buffer shortfall must
    # suppress a published funded return instead of silently inserting finance.
    spec = importlib.util.spec_from_file_location('kfin_checked', ROOT / 'kfintech/calculate.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assumptions = json.loads((ROOT / 'kfintech/assumptions.json').read_text())
    result = json.loads((ROOT / 'kfintech/results.json').read_text())
    assert abs(result['scenarios']['working']['existing_option_cash_reserve'] - 245.175616) < 1e-9
    checked_rows = 0
    cases = list(result['scenarios'].values()) + [result[name] for name in (
        'working_payment_stress_plus_500', 'working_double_operating_buffer',
        'working_zero_payment_diagnostic_not_contractual')]
    for case in cases:
        assert abs(sum(row['ascent_purchase_cash'] for row in case['annual']) - case['purchase_payment_total']) < 1e-8
        for row in case['annual']:
            assert abs(row['opening_cash'] + row['owner_cash_before_ascent_purchase']
                       - row['ascent_purchase_cash'] - row['distribution'] - row['closing_cash']) < 1e-8
            assert row['closing_cash'] >= row['operating_buffer'] - 1e-8
            assert row['new_equity'] == row['debt'] == 0
            if row['year'] >= 5:
                assert row['precompletion_minority_cash_allowance'] == 0
            checked_rows += 1
        for horizon, outcome in case['horizons'].items():
            row = case['annual'][int(horizon) - 1]
            assert abs(outcome['owner_cash'] - (row['owner_cash_before_ascent_purchase'] - row['operating_buffer_growth'])) < 1e-8
    unfunded = module.simulate(assumptions, 'working', payment_increment=10000)
    assert unfunded['first_buffer_funding_failure_year'] is not None
    assert unfunded['horizons']['10']['multiples']['30.0']['irr'] is None
    assert unfunded['external_finance'] == 0
    print(json.dumps({'status': 'PASS', 'python': platform.python_version(),
                      'exact_outputs': verified, 'kfin_annual_cash_rows': checked_rows,
                      'funding_failure_detection': 'PASS',
                      'independent_market_trial_increment': 0,
                      'independent_validation_evidence_increment': 0}, indent=2))


if __name__ == '__main__':
    main()
