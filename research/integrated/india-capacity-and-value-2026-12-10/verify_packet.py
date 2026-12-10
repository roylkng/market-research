"""Replay six author executions and three independent arithmetic reviews.

Default mode is portable. It checks the pinned numerical files, the source
inventory declarations, the nine-result accounting coverage and the temporary
replays without requiring captured publisher payloads. --originals-root also
rehashes those payloads. Neither mode implies a fresh semantic source review.
--check-publication-baseline checks the dated append-only accounting state.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


PACKET = Path(__file__).resolve().parent
REPO = PACKET.parents[2]
PACKET_RELATIVE = PACKET.relative_to(REPO)
GROUP = 'INTEGRATED-INDIA-CAPACITY-VALUE-20261210'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return sha(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode())


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def near(actual, expected, message, tolerance=1e-8):
    require(math.isclose(actual, expected, rel_tol=1e-12, abs_tol=tolerance), message)


def safe_path(root, relative):
    require(not Path(relative).is_absolute(), 'Absolute path in portable declaration: ' + relative)
    path = root / relative
    require(path.resolve().is_relative_to(root.resolve()), 'Path escapes declared root: ' + relative)
    return path


def check_file(path, declaration):
    raw = path.read_bytes()
    require(sha(raw) == declaration['sha256'], 'SHA-256 mismatch: ' + str(path))
    require(len(raw) == declaration['bytes'], 'Byte length mismatch: ' + str(path))


def check_receipt(run):
    receipt = load(safe_path(PACKET, run['receipt']))
    require(receipt[run['receipt_exit_key']] == 0, 'Unsuccessful retained execution: ' + run['id'])
    require(receipt['runtime'].split()[0] == '3.12.14', 'Unpinned retained runtime: ' + run['id'])
    base = safe_path(PACKET, run['receipt']).parent
    for field in run.get('receipt_file_groups', []):
        for name, declaration in receipt[field].items():
            check_file(safe_path(base, name), declaration)
    if run['id'] == 'ccl-independent-review':
        require(sha(safe_path(REPO, receipt['calculator_path']).read_bytes()) == receipt['calculator_sha256'],
                'CCL reviewer calculator receipt differs')
        require(sha(safe_path(PACKET, run['outputs'][0]['preserved']).read_bytes()) == receipt['review_result_sha256'],
                'CCL reviewer result receipt differs')


def replay(run, prerequisites, originals_root):
    with tempfile.TemporaryDirectory(prefix='india-capacity-value-') as directory:
        temporary = Path(directory)
        staged_repo = temporary / 'repo'
        stage = staged_repo / PACKET_RELATIVE
        shutil.copytree(PACKET, stage, ignore=shutil.ignore_patterns('__pycache__'))
        for key in run.get('prerequisites', []):
            declaration = prerequisites[key]
            source = safe_path(REPO, declaration['path'])
            target = safe_path(staged_repo, declaration['path'])
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        for overlay in run.get('staging_overlays', []):
            shutil.copyfile(safe_path(stage, overlay['source']), safe_path(stage, overlay['target']))
        values = dict(python=sys.executable, stage=str(stage), temporary=str(temporary),
                      repo=str(staged_repo), originals_root=str(originals_root or ''))
        for output in run['outputs']:
            target = Path(output['generated'].format(**values))
            require(target.resolve().is_relative_to(temporary.resolve()), 'Replay output escapes temporary root')
            require(not target.exists(), 'Replay output already exists: ' + str(target))
        template = run.get('command_with_originals') if originals_root else None
        command = [part.format(**values) for part in (template or run['command'])]
        process = subprocess.run(command, cwd=stage, capture_output=True, timeout=55)
        require(process.returncode == 0,
                'Replay failed: ' + run['id'] + '\n' + process.stderr.decode(errors='replace')[-4000:])
        if run.get('stdout_generated'):
            target = Path(run['stdout_generated'].format(**values))
            require(target.resolve().is_relative_to(temporary.resolve()), 'Stdout output escapes temporary root')
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(process.stdout)
        comparisons = []
        for output in run['outputs']:
            expected = safe_path(PACKET, output['preserved']).read_bytes()
            actual = Path(output['generated'].format(**values)).read_bytes()
            difference = output.get('portable_metadata_difference')
            if difference and not originals_root:
                require(run['id'] == 'pricol-independent-review' and
                        difference == {'field': 'original_sources_hash_checked', 'preserved': 9, 'portable': 0},
                        'Unexpected replay normalization')
                left, right = json.loads(actual), json.loads(expected)
                field = difference['field']
                require(left.pop(field) == difference['portable'] and right.pop(field) == difference['preserved'],
                        'Pricol source-custody metadata delta differs')
                require(left == right, 'Pricol numerical review differs beyond declared source-custody count')
                status = 'IDENTICAL_EXCEPT_DECLARED_ORIGINAL_CUSTODY_COUNT'
            else:
                require(actual == expected, 'Replay bytes differ: ' + output['preserved'])
                status = 'BYTE_IDENTICAL'
            comparisons.append(dict(path=output['preserved'], status=status,
                                    preserved_sha256=sha(expected), replay_sha256=sha(actual)))
    return dict(id=run['id'], kind=run['kind'], comparisons=comparisons)


def check_semantics():
    """Bounded decision-critical assertions, separate from deterministic replay."""
    ccl = load(PACKET / 'ccl/execution/v1/results.json')
    cms = load(PACKET / 'cms/execution/v001/results.json')
    pricol = load(PACKET / 'pricol/execution/v4/results.json')
    market = {row['TckrSymb']: row for row in load(PACKET / 'market-reference.json')['equities']}
    for symbol, price in [('CCL', ccl['price']['close_inr']), ('CMSINFO', cms['price']['close']),
                          ('PRICOLLTD', pricol['price_inr'])]:
        row = market[symbol]
        require(row['SctySrs'] == 'EQ' and row['TradDt'] == '2026-12-10', 'Wrong market scope: ' + symbol)
        near(price, float(row['ClsPric']), 'Close-price input mismatch: ' + symbol)
        require(row['ClsPric'] != row['LastPric'], 'Close/last distinction disappeared: ' + symbol)

    strategies = {row['strategy']: row for row in ccl['strategies']}
    build, bridge = strategies['build_now'], strategies['bridge_three_years_then_own']
    require(len(ccl['strategies']) == 6 and len(ccl['conditional_financing']) == 4, 'CCL path inventory differs')
    near(build['delivered_tonnes'], bridge['delivered_tonnes'], 'CCL main choices have unmatched deliveries')
    near(build['delivered_tonnes'], build['customer_tonnes'], 'CCL build misses its customer target')
    near(bridge['unserved_tonnes'], 0, 'CCL matched bridge loses customer volume')
    near(strategies['bridge_one_year_then_own_gap']['unserved_tonnes'], 3300, 'CCL one-year bridge gap differs')
    near(strategies['bridge_one_year_fast_owned_ramp']['unserved_tonnes'], 0, 'CCL faster-ramp alternative loses deliveries')
    require(build['npv_cr']['0.1'] < 0 and bridge['npv_cr']['0.1'] < 0, 'CCL base project conclusion changed')
    for strategy in ('build_now', 'bridge_three_years_then_own'):
        favorable = [row for row in ccl['margin_grid'] if row['strategy'] == strategy and
                     row['owner_mature_ebitda_per_kg_inr'] == 300 and row['contract_spread_before_fixed_qa_inr'] == 60]
        require(len(favorable) == 1 and favorable[0]['npv_cr']['0.1'] > 0, 'CCL favorable countercase missing')
    with (PACKET / 'ccl/execution/v1/annual-paths.csv').open(newline='') as stream:
        ccl_rows = list(csv.DictReader(stream))
    require(len(ccl_rows) == 210, 'CCL annual path coverage differs')
    for row in ccl_rows:
        if int(row['time']) == 20:
            near(float(row['closing_term_debt_cr']), 0, 'CCL unrepaid terminal term debt')
            near(float(row['closing_wc_debt_cr']), 0, 'CCL unrepaid terminal WC debt')
    for row in ccl['conditional_financing']:
        near(row['total_principal_cr'], row['assumed_term_loan_total_cr'], 'CCL term-only principal schema differs')
    ccl_review = load(PACKET / 'reviews/ccl/execution/v1/review-results.json')
    require(ccl_review['status'] == 'PASS' and not ccl_review['mismatches'], 'CCL independent review failed')
    require(ccl_review['comparison_count'] == 3672 and ccl_review['maximum_absolute_difference'] < 1e-8,
            'CCL independent arithmetic coverage differs')

    counts = []
    for version in range(1, 5):
        counts.append(len(load(PACKET / f'pricol/execution/v{version}/results.json')['cases']))
    require(counts == [6, 6, 7, 8], 'Pricol historical policy counts differ')
    with (PACKET / 'pricol/execution/v4/annual-ledger.csv').open(newline='') as stream:
        pricol_rows = list(csv.DictReader(stream))
    require(len(pricol_rows) == 98, 'Pricol annual row count differs')
    cases = pricol['cases']
    slow = cases['paced_8_6_without_primary_equity']
    fast = cases['working_imported']
    require(sum(row['gross_primary_equity'] for row in slow['funding'].values()) == 0,
            'Pricol slower no-equity label no longer holds')
    require(sum(row['gross_debt_draws'] for row in slow['funding'].values()) > 0,
            'Pricol slower path incorrectly implies no new debt')
    require(sum(row['gross_primary_equity'] for row in fast['funding'].values()) > 0,
            'Pricol accelerated equity dependence disappeared')
    for entity in ('autotech', 'retained'):
        slow_year5 = next(row for row in pricol_rows if row['case'] == 'paced_8_6_without_primary_equity' and
                          row['entity'] == entity and row['year'] == '5')
        fast_year5 = next(row for row in pricol_rows if row['case'] == 'working_imported' and
                          row['entity'] == entity and row['year'] == '5')
        require(float(slow_year5['revenue']) < float(fast_year5['revenue']), 'Paced spending lacks lower operating progress')
    for row in pricol_rows:
        if row['case'] == 'paced_8_6_without_external_capital':
            near(float(row['debt_draw']), 0, 'Strict Pricol path contains new borrowing')
            require(float(row['closing_cash']) < 0, 'Strict Pricol initial cash deficit disappeared')
            near(float(row['funding_policy_shortfall']), float(row['cash_balance_below_zero']) + float(row['minimum_cash']),
                 'Pricol negative cash and reserve-floor gap are conflated')
    flat = cases['flat_revenue_retained_program_paid']['funding']['retained']
    reserve_bridge = cases['flat_revenue_with_primary_reserve_bridge']['funding']['retained']
    require(flat['final_cash'] > 0 and flat['cash_balance_below_zero'] == 0 and flat['policy_shortfall'] > 0,
            'Pricol flat reserve gap is no longer distinguished from negative cash')
    require(reserve_bridge['feasible_through_last_year'] and 0 < reserve_bridge['gross_primary_equity'] < 7.1,
            'Pricol narrow primary reserve bridge differs')
    for case in cases.values():
        for values in case['horizons'].values():
            for valuation in values.values():
                if valuation['status'] == 'FUNDING_POLICY_EXHAUSTED':
                    require(valuation['annual_irr'] is None, 'Unfunded Pricol policy retains a usable return')
    pricol_review = load(PACKET / 'reviews/pricol/review-results.json')
    require(pricol_review['status'] == 'PASS_WITH_EXPLICIT_ECONOMIC_LIMITS' and not pricol_review['material_issues'],
            'Pricol independent review failed')
    require(pricol_review['annual_rows_reconstructed'] == 98 and pricol_review['maximum_annual_numeric_difference'] < 1e-8,
            'Pricol independent annual coverage differs')

    all_cms = dict(cms['main_scenarios'], **cms['challenges'])
    require(len(all_cms) == 14 and sum(len(path['years']) for path in all_cms.values()) == 140,
            'CMS annual scenario inventory differs')
    working = cms['main_scenarios']['working']
    temporary = cms['challenges']['year1_capex125_then_normal_budget']
    recurring = cms['challenges']['low_capex125_recurring_unverified']
    near(temporary['years'][1]['cash_capex'], working['years'][1]['cash_capex'], 'CMS one-year saving became recurring')
    require(recurring['values']['5']['irr'] > temporary['values']['5']['irr'] > working['values']['5']['irr'],
            'CMS temporary versus recurring saving comparison differs')
    for path in all_cms.values():
        for valuation in path['values'].values():
            if valuation['funded_without_new_external_capital']:
                near(valuation['maximum_funding_shortfall'], 0, 'CMS funded case retains an unpaid cash deficit')
    cms_review = load(PACKET / 'reviews/cms/review-results.json')
    require(cms['verification']['status'] == 'PASS' and cms_review['status'] == 'PASS', 'CMS arithmetic review failed')
    require(cms_review['annual_paths_checked'] == 14 and cms_review['annual_rows_checked'] == 140 and
            cms_review['maximum_absolute_numeric_difference'] < 1e-8, 'CMS independent review coverage differs')
    near(cms['share_count_bridge'], cms_review['share_bridge'], 'CMS issued-share bridge differs')
    return dict(ccl_annual_rows=210, pricol_policy_counts=counts, pricol_final_annual_rows=98,
                cms_annual_paths=14, cms_annual_rows=140,
                scope='Decision-critical accounting and conditional-case distinctions. Does not establish commercial feasibility or predictive validation.')


def check_sources(originals_root):
    custody = load(PACKET / 'source-originals.json')
    require(custody['schema_version'] == 1, 'Unexpected source inventory schema')
    originals = custody['originals']
    require(len({row['path'] for row in originals}) == len(originals), 'Duplicate original path in source inventory')
    require(len(originals) == custody['totals']['original_file_count'], 'Source count differs')
    require(sum(row['bytes'] for row in originals) == custody['totals']['original_bytes'], 'Source byte total differs')
    require(sum(len(row['aliases']) for row in originals) == custody['totals']['source_alias_records'], 'Source alias total differs')
    for row in originals:
        require(row['archive_member'] == 'originals/' + row['path'], 'Source archive member differs')
        safe_path(Path('/declared-originals'), row['path'])
        require(len(row['sha256']) == 64 and row['bytes'] >= 0, 'Invalid source declaration')
        if originals_root:
            check_file(safe_path(originals_root, row['path']), row)
    for row in custody['manifest_receipts']:
        check_file(safe_path(PACKET, row['path']), row)
    return custody


def check_accounting(spec, check_baseline):
    manifest = load(REPO / 'research/rta001-trials-v1.json')
    summary = load(REPO / 'research/rta001-summary-v1.json')
    prefix = PACKET_RELATIVE.as_posix() + '/'
    expected = {prefix + row['path'] for row in spec['result_artifacts']}
    actual = {path.relative_to(REPO).as_posix() for path in PACKET.rglob('*result*.json')}
    require(expected == actual and len(expected) == 9, 'Packet result inventory is stale')
    records = [row for row in manifest['trials'] if row.get('parent_accounting_group') == GROUP]
    require({row['result_path'] for row in records} == expected and len(records) == 9, 'Packet RTA coverage differs')
    for record in records:
        raw = safe_path(REPO, record['result_path']).read_bytes()
        require(sha(raw) == record['result_sha256'], 'RTA result SHA differs')
        blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        require(blob == record['result_git_blob_sha'], 'RTA Git blob differs')
        require(record['independent_market_trial_increment'] == record['independent_validation_evidence_increment'] == 0,
                'Dependent result promoted to independent evidence')
        require(all(record[key] is None for key in ('fdr_family', 'fdr_accounting_p_value', 'nominal_primary_p_value')),
                'Outcome-free calculation assigned statistical significance')
    require(summary['explicit_trial_count'] == len(manifest['trials']), 'Stale accounting count')
    dated = load(PACKET / 'reviews/accounting-baseline.json')
    if check_baseline:
        n = dated['existing_trial_count']
        require(canonical(manifest['trials'][:n]) == dated['existing_trial_prefix_canonical_sha256'], 'Prior accounting rows changed')
        other = {key: value for key, value in manifest.items() if key not in ('trials', 'as_of_date')}
        require(canonical(other) == dated['existing_other_manifest_fields_canonical_sha256'], 'Prior manifest fields changed')
        require(canonical(summary['fdr_families']) == dated['existing_fdr_summary_canonical_sha256'], 'Prior FDR summary changed')
    return dict(dependent_accounting_records=len(records), explicit_trial_count=len(manifest['trials']),
                total_accounted_objects=summary['total_accounted_research_objects'],
                prior_rows_preserved=dated['existing_trial_count'] if check_baseline else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--originals-root', type=Path)
    parser.add_argument('--check-publication-baseline', action='store_true')
    parser.add_argument('--receipt', type=Path)
    args = parser.parse_args()
    require(sys.version_info[:3] == (3, 12, 14), 'Exact CPython 3.12.14 required')
    spec = load(PACKET / 'reviews/execution-map.json')
    require(spec['status'] == 'FINAL_FROZEN' and spec['accounting_group'] == GROUP, 'Execution map is not final')
    require(len(spec['runs']) == 9 and len({run['id'] for run in spec['runs']}) == 9, 'Numerical run inventory differs')
    require(sum(run['kind'] == 'author' for run in spec['runs']) == 6, 'Author execution inventory differs')
    require(sum(run['kind'] == 'independent_arithmetic_review' for run in spec['runs']) == 3, 'Review execution inventory differs')
    for row in spec['pinned_files']:
        check_file(safe_path(PACKET, row['path']), row)
    prerequisites = {row['id']: row for row in spec['prerequisites']}
    for row in prerequisites.values():
        check_file(safe_path(REPO, row['path']), row)
    for row in spec['exact_archival_copies']:
        require(safe_path(PACKET, row['path']).read_bytes() == safe_path(PACKET, row['source_path']).read_bytes(),
                'Archival copy differs: ' + row['path'])
    for run in spec['runs']:
        check_receipt(run)
    semantics = check_semantics()
    custody = check_sources(args.originals_root.resolve() if args.originals_root else None)
    accounting = check_accounting(spec, args.check_publication_baseline)
    runs = [replay(run, prerequisites, args.originals_root.resolve() if args.originals_root else None) for run in spec['runs']]
    report = dict(status='PASS_WITH_EXPLICIT_SCOPE', python=sys.version.split()[0],
                  verifier_sha256=sha(Path(__file__).read_bytes()),
                  execution_map_sha256=sha((PACKET / 'reviews/execution-map.json').read_bytes()),
                  source_inventory_sha256=sha((PACKET / 'source-originals.json').read_bytes()),
                  numerical_replay_count=len(runs), author_replay_count=6, independent_review_replay_count=3,
                  runs=runs, semantic_checks=semantics, pinned_files_checked=len(spec['pinned_files']),
                  pinned_repository_prerequisites_checked=len(prerequisites),
                  exact_archival_copies_checked=len(spec['exact_archival_copies']),
                  publication_baseline_checked=args.check_publication_baseline,
                  declared_original_payload_count=custody['totals']['original_file_count'],
                  declared_original_payload_bytes=custody['totals']['original_bytes'],
                  original_payloads_rehashed=args.originals_root is not None,
                  original_semantic_inspection_performed=False,
                  independent_market_trials_added=0, independent_validation_evidence_added=0,
                  scope='Temporary numerical replay, decision-critical arithmetic assertions and declared custody. No new economic, predictive or source-semantic validation.',
                  live_capital_allowed=False, **accounting)
    if args.receipt:
        require(args.receipt.resolve().parent == (PACKET / 'reviews').resolve() and
                args.receipt.name == 'verification-receipt.json', 'Receipt must be packet/reviews/verification-receipt.json')
        with args.receipt.open('x', encoding='utf-8') as stream:
            stream.write(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: value for key, value in report.items() if key != 'runs'}, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
