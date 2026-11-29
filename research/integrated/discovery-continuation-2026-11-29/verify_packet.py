#!/usr/bin/env python3
"""Reproduce the four published calculators and their compact decision register.

This checks numerical consistency, not the truth of forecasts or source claims.
Run from any working directory with Python 3. Standard library only.
"""
from pathlib import Path
import datetime
import hashlib
import json
import re
import runpy

PACKET = Path(__file__).resolve().parent


def normalized(value):
    # JSON object keys are strings. Convert integer horizon/grid keys before
    # sorting, so their Python sort order cannot create false output drift.
    value = json.loads(json.dumps(value, ensure_ascii=False, allow_nan=False))
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    results = []
    cases = {}
    for name, function, key in [('gandhi', 'output', None), ('mps', 'build_output', 'model'),
                                ('roto', 'all_results', 'model_results'), ('mayur', 'output', 'model')]:
        script = PACKET / (name + '_model.py')
        case_path = PACKET / (name + '.json')
        case = json.loads(case_path.read_text())
        expected = case if key is None else case[key]
        generated = runpy.run_path(str(script))[function]()
        assert normalized(generated) == normalized(expected), name + ' output drift'
        cases[name] = case
        results.append({'case': name, 'model_sha256': sha(script), 'case_json_sha256': sha(case_path),
                        'compared_object': key or 'entire JSON', 'exact_output_parity': True})

    register = json.loads((PACKET / 'decision_register.json').read_text())
    count_irr, count_entry = 0, 0
    for c in register['cases']:
        name = c['calculator'].replace('_model.py', '')
        source = cases[name]
        for target, default in [('adverse', 'adverse'), ('central', 'base'), ('favorable', 'favorable')]:
            for horizon in ['5', '10']:
                if name == 'gandhi':
                    src = source['results'][{'adverse': 'downside', 'central': 'central', 'favorable': 'upside'}[target]][horizon]
                    actual = src['gross_nominal_annual_irr']
                elif name == 'roto':
                    src = source['model_results']['scenarios'][default]['horizons'][horizon]
                    actual = src['irr']
                else:
                    src = source['model']['results'][default][horizon]
                    actual = src['modeled_irr']
                assert c['scenarios'][target][horizon]['irr'] == actual
                count_irr += 1
                if target == 'central':
                    for preference in [8, 10, 12]:
                        if name == 'gandhi':
                            value = src['maximum_entry_price_at_return_preference'][f'{preference}pct']
                        elif name == 'roto':
                            value = src['entry_prices_at_return_preferences'][f'{preference}%']
                        else:
                            value = src['values_per_share'][f'{preference}%']
                        assert c['central_entry_prices'][horizon][str(preference)] == value
                        count_entry += 1

    discovery = json.loads((PACKET / 'discovery.json').read_text())
    screen = {c['symbol']: c for c in discovery['cases']}
    for c in register['discovery_screen']:
        original = screen[c['symbol']]
        assert c['price'] == original['price']['inr']
        assert c['ttm_pe'] == original['diagnostics']['ttm_owner_pe']
        assert c['selected_cash_h1_cr'] == original['diagnostics']['h1_selected_cash_crore']
    assert len(set(screen) | {c['symbol'] for c in register['cases']}) == 10
    assert discovery['recommendation']['current_action'] == cases['mayur']['decision_code']

    parsed_json = []
    for path in sorted(PACKET.glob('*.json')):
        if path.name == 'verification.json':
            continue
        json.loads(path.read_text())
        parsed_json.append(path.name)

    local_links = []
    for path in sorted(PACKET.glob('*.md')):
        for target in re.findall(r'\]\(([^)]+)\)', path.read_text()):
            if '://' in target or target.startswith(('#', 'mailto:')):
                continue
            dest = (path.parent / target.split('#')[0]).resolve()
            # Parent packet links need the repository or source archive. Only
            # packet-local links are independently checked by this portable gate.
            if dest.parent == PACKET and dest.name != 'verification.json':
                assert dest.exists(), f'{path.name}: missing {target}'
                local_links.append({'from': path.name, 'to': target})

    manifest = json.loads((PACKET / 'evidence_manifest.json').read_text())
    files = [{'path': p.name, 'bytes': p.stat().st_size, 'sha256': sha(p)} for p in sorted(PACKET.iterdir())
             if p.is_file() and p.name != 'verification.json']
    receipt = {
        'verified_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'scope': 'Numerical and package consistency. Independent economic and source checks are separately scoped in audit.md. Reproduction does not validate assumptions or establish investment skill.',
        'calculators': results,
        'decision_register_exact_comparisons': {'scenario_irrs': count_irr, 'entry_values': count_entry, 'screen_prices_pe_cash': 24},
        'distinct_companies': 10, 'full_cases': 4, 'screen_companies': 8,
        'current_mayur_routing_matches_full_case': True,
        'json_files_parsed': parsed_json, 'packet_local_markdown_links_checked': len(local_links),
        'source_inventory': {'retained_unique_original_bytes': manifest['complete_original_unique_bytes_count'],
                             'source_records': manifest['complete_original_source_records_count'],
                             'failed_or_partial_records': len(manifest['failed_or_partial_capture_records']),
                             'source_rehash_timestamp_utc': manifest['hash_verification_utc']},
        'file_hashes': files,
    }
    (PACKET / 'verification.json').write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'status': 'PASS', 'calculator_output_matches': len(results),
                      'scenario_irrs': count_irr, 'entry_values': count_entry,
                      'screen_values': 24, 'source_originals': manifest['complete_original_unique_bytes_count'],
                      'local_links_checked': len(local_links)}, indent=2))


if __name__ == '__main__':
    verify()
