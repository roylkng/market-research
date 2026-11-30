#!/usr/bin/env python3
"""Reproduce published calculations in temporary directories, never the packet."""
from pathlib import Path
import copy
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
MODELS = [
    ('control_print', 'calculate.py', ['results.json', 'annual_paths.csv']),
    ('sjs', 'calculator.py', ['results.json', 'annual.csv', 'decision_tables.md']),
    ('discovery/vimta', 'calculate.py', ['results.json', 'annual_paths.csv']),
    ('fiem', 'calculate.py', ['results.json', 'annual.csv']),
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def import_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    assert platform.python_version() == '3.12.14', platform.python_version()
    checked = []
    for relative, executable, outputs in MODELS:
        source = ROOT / relative
        with tempfile.TemporaryDirectory(prefix='franchise-model-check-') as folder:
            target = Path(folder)
            for name in [executable, 'assumptions.json']:
                shutil.copy2(source / name, target / name)
            if relative == 'control_print':
                shutil.copytree(source / 'inherited_v1_2', target / 'inherited_v1_2')
            subprocess.run([sys.executable, str(target / executable)], check=True, capture_output=True, text=True)
            for name in outputs:
                expected, actual = digest(source / name), digest(target / name)
                assert expected == actual, f'{relative}/{name} differs: {expected} != {actual}'
                checked.append({'path': f'{relative}/{name}', 'sha256': expected})

    # Independent economic properties, including a funding branch not reached
    # in FIEM's four main illustrative cases. This synthetic input is not a forecast.
    fm = import_module('fiem_packet_check', ROOT / 'fiem/calculate.py')
    a = json.loads((ROOT / 'fiem/assumptions.json').read_text())
    reference = fm.simulate(a, 'working_adoption')
    assert all(row['sensor_revenue'] == 0 for row in reference['annual'][2:])
    b = copy.deepcopy(a)
    b['price'] *= 2
    dearer = fm.simulate(b, 'working_adoption')
    assert dearer['annual'] == reference['annual']
    assert dearer['horizons']['10']['irr'] < reference['horizons']['10']['irr']
    b = copy.deepcopy(a)
    b['scenarios']['working_adoption']['ebitda_margin'] = [0.01] * 10
    failure = fm.simulate(b, 'working_adoption')
    assert failure['failure_year'] is not None
    assert failure['horizons']['10']['irr'] == -1
    assert failure['horizons']['10']['exit_multiple_sensitivity']['22']['terminal']['equity_value'] == 0

    va = json.loads((ROOT / 'discovery/vimta/assumptions.json').read_text())
    vr = json.loads((ROOT / 'discovery/vimta/results.json').read_text())
    assert sum(va['common']['known_option_exercise_schedule_shares']) == va['starting']['known_options_remaining_shares']
    for scenario in vr['scenarios'].values():
        for h in scenario['horizons'].values():
            term = h['terminal']
            if term:
                raw = max(0, term['sustainable_owner_fcff']) * scenario['terminal_multiple'] + term['excess_cash'] - term['debt']
                expected = max(0, raw / (1 + scenario['terminal_multiple'] * va['common']['new_incentive_dilution_rate']))
                assert abs(expected - term['equity_value']) < 1e-8

    cp = json.loads((ROOT / 'control_print/results.json').read_text())
    assert cp['baseline_reproduction']['status'] == 'EXACT_FULL_JSON_AND_CSV_BYTE_EQUIVALENCE'
    assert cp['scenarios']['continued_support_no_external_finance']['failure_year'] == 2
    assert cp['scenarios']['working_no_external_finance']['failure_year'] is None
    assert cp['scenarios']['staged_working_core_restricted35']['horizons']['10']['cumulative_equity_gross'] == 0
    print(json.dumps({'status': 'PASS', 'python': platform.python_version(),
        'exact_output_files': checked, 'material_economic_properties': 'PASS',
        'independent_market_trial_increment': 0, 'independent_validation_evidence_increment': 0}, indent=2))


if __name__ == '__main__':
    main()
