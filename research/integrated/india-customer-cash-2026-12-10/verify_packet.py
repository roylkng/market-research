"""Replay the declared numerical executions in isolated temporary copies.

Default mode checks portable numerical custody and current accounting coverage.
--originals-root rehashes actual captured publisher payloads outside Git.
--check-publication-baseline also checks the dated append-only accounting state.
Numerical agreement does not establish independent economic validation.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


PACKET = Path(__file__).resolve().parent
REPO = PACKET.parents[2]
GROUP = 'INTEGRATED-INDIA-CUSTOMER-CASH-20261210'


def load(path):
    return json.loads(path.read_text())


def sha(value):
    return hashlib.sha256(value).hexdigest()


def canonical(value):
    return sha(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode())


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def safe_path(root, relative):
    path = root / relative
    require(path.resolve().is_relative_to(root.resolve()), 'Path escapes declared root: '+relative)
    return path


def check_file(path, declaration):
    raw = path.read_bytes()
    require(sha(raw) == declaration['sha256'], 'SHA-256 mismatch: '+str(path))
    require(len(raw) == declaration['bytes'], 'Length mismatch: '+str(path))


def replay(run):
    with tempfile.TemporaryDirectory(prefix='dec10-india-') as directory:
        temporary = Path(directory)
        stage = temporary/'packet'
        shutil.copytree(PACKET, stage)
        values = dict(python=sys.executable, stage=str(stage), temporary=str(temporary), repo=str(REPO))
        for output in run['outputs']:
            target = Path(output['generated'].format(**values))
            require(target.resolve().is_relative_to(temporary.resolve()), 'Output escapes temporary copy')
            if target.exists():
                target.unlink()
        command = [part.format(**values) for part in run['command']]
        process = subprocess.run(command, cwd=stage, capture_output=True, text=True, timeout=55)
        require(process.returncode == 0, 'Replay failed: '+run['id']+'\n'+process.stderr[-3000:])
        for output in run['outputs']:
            expected = safe_path(PACKET, output['preserved']).read_bytes()
            actual = Path(output['generated'].format(**values)).read_bytes()
            if output.get('volatile_json_fields'):
                left, right = json.loads(actual), json.loads(expected)
                for field in output['volatile_json_fields']:
                    require(field == 'executed_at_utc', 'Unexpected volatile field')
                    require(isinstance(left[field], str) and isinstance(right[field], str), 'Execution timestamp missing')
                    left.pop(field)
                    right.pop(field)
                require(left == right, 'JSON differs beyond declared execution timestamp: '+output['preserved'])
            else:
                require(actual == expected, 'Output differs from preserved bytes: '+output['preserved'])
    volatile = any(r.get('volatile_json_fields') for r in run['outputs'])
    return dict(id=run['id'], status='IDENTICAL_EXCEPT_DECLARED_EXECUTION_TIMESTAMP' if volatile else 'BYTE_IDENTICAL', outputs=[r['preserved'] for r in run['outputs']])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--originals-root', type=Path)
    parser.add_argument('--check-publication-baseline', action='store_true')
    parser.add_argument('--receipt', type=Path)
    args = parser.parse_args()
    require(sys.version_info[:3] == (3, 12, 14), 'Exact CPython3.12.14 required')
    spec = load(PACKET/'reviews/execution-map.json')
    require(spec['status'] == 'FINAL_FROZEN', 'Execution map is not final')
    for record in spec['pinned_files']:
        check_file(safe_path(PACKET, record['path']), record)
    for record in spec['exact_archival_copies']:
        require(safe_path(PACKET, record['path']).read_bytes() == safe_path(PACKET, record['source_path']).read_bytes(),
                'Archival copy differs: '+record['path'])
    runs = [replay(run) for run in spec['runs']]
    failure_checks = []
    for attempt in spec.get('preserved_failed_attempts', []):
        with tempfile.TemporaryDirectory(prefix='dec10-failed-review-') as directory:
            temporary = Path(directory)
            output = temporary/'review-output.json'
            command = [sys.executable, str(safe_path(PACKET, attempt['script'])),
                       '--case-dir', str(PACKET/'kirloskar'), '--output', str(output)]
            process = subprocess.run(command, capture_output=True, text=True, timeout=55)
            require(process.returncode == attempt['expected_exit_code'] and attempt['expected_stderr_fragment'] in process.stderr,
                    'Preserved failure signature changed')
            require(not output.exists(), 'Failed attempt unexpectedly published output')
            failure_checks.append(dict(id=attempt['id'], status='EXPECTED_FAILURE_PRESERVED'))
    custody = load(PACKET/'source-custody.json')
    if args.originals_root:
        for record in custody['original_payloads']:
            check_file(safe_path(args.originals_root, record['path']), record)
    manifest = load(REPO/'research/rta001-trials-v1.json')
    summary = load(REPO/'research/rta001-summary-v1.json')
    prefix = PACKET.relative_to(REPO).as_posix()+'/'
    expected = {prefix+r['path'] for r in spec['result_artifacts']}
    actual = {p.relative_to(REPO).as_posix() for p in PACKET.rglob('*result*.json')}
    require(expected == actual, 'Packet result inventory is stale')
    records = [r for r in manifest['trials'] if r.get('parent_accounting_group') == GROUP]
    require({r['result_path'] for r in records} == expected and len(records) == len(expected), 'Packet RTA records differ')
    for record in records:
        raw = (REPO/record['result_path']).read_bytes()
        require(sha(raw) == record['result_sha256'], 'RTA result SHA differs')
        blob = hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        require(blob == record['result_git_blob_sha'], 'RTA Git blob differs')
        require(record['independent_market_trial_increment'] == record['independent_validation_evidence_increment'] == 0,
                'Dependent result promoted to independent evidence')
        require(all(record[k] is None for k in ('fdr_family','fdr_accounting_p_value','nominal_primary_p_value')),
                'Outcome-free calculation assigned statistical significance')
    require(summary['explicit_trial_count'] == len(manifest['trials']), 'Stale accounting count')
    dated = load(PACKET/'reviews/accounting-baseline.json')
    if args.check_publication_baseline:
        n = dated['existing_trial_count']
        require(canonical(manifest['trials'][:n]) == dated['existing_trial_prefix_canonical_sha256'], 'Existing accounting records changed')
        other = {k:v for k,v in manifest.items() if k not in ('trials','as_of_date')}
        require(canonical(other) == dated['existing_other_manifest_fields_canonical_sha256'], 'Prior manifest fields changed')
        require(canonical(summary['fdr_families']) == dated['existing_fdr_summary_canonical_sha256'], 'Prior FDR summary changed')
    report = dict(status='PASS_WITH_EXPLICIT_SCOPE', python=sys.version.split()[0],
        verifier_sha256=sha(Path(__file__).read_bytes()), execution_map_sha256=sha((PACKET/'reviews/execution-map.json').read_bytes()),
        runs=runs, numerical_replay_count=len(runs), exact_archival_copies_checked=len(spec['exact_archival_copies']),
        preserved_failed_attempts=failure_checks,
        pinned_files_checked=len(spec['pinned_files']), dependent_accounting_records=len(records),
        independent_market_trials_added=0, independent_validation_evidence_added=0,
        publication_baseline_checked=args.check_publication_baseline,
        prior_rows_preserved=dated['existing_trial_count'] if args.check_publication_baseline else None,
        declared_payload_count=custody['payload_count'], declared_payload_bytes=custody['bytes'],
        original_payloads_rehashed=args.originals_root is not None,
        explicit_trial_count=len(manifest['trials']), total_accounted_objects=summary['total_accounted_research_objects'],
        scope='Temporary numerical replay and custody only. Default mode does not inspect original publisher bytes. No economic or predictive validation.',
        live_capital_allowed=False)
    if args.receipt:
        require(args.receipt.resolve().parent == (PACKET/'reviews').resolve() and args.receipt.name == 'verification-receipt.json',
                'Receipt must be packet/reviews/verification-receipt.json')
        args.receipt.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k != 'runs'}, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
