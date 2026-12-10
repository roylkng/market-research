"""Preserve one numerical invocation, including unsuccessful attempts."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

if __name__ == '__main__':
    lane = Path(__file__).resolve().parent
    runs = lane / 'execution'
    runs.mkdir(exist_ok=True)
    number = 1
    while (runs / f'v{number:03d}').exists():
        number += 1
    target = runs / f'v{number:03d}'
    target.mkdir()
    for name in ('calculate.py', 'inputs.json'):
        shutil.copyfile(lane / name, target / name)
    command = [sys.executable, str(target / 'calculate.py'), '--inputs', str(target / 'inputs.json')]
    began = datetime.now(timezone.utc).isoformat()
    result = subprocess.run(command, capture_output=True)
    (target / 'results.json').write_bytes(result.stdout)
    (target / 'stderr.txt').write_bytes(result.stderr)
    receipt = {
        'execution_start_utc': began,
        'execution_end_utc': datetime.now(timezone.utc).isoformat(),
        'runtime': sys.version,
        'interpreter': sys.executable,
        'command': command,
        'returncode': result.returncode,
        'scope': 'One dependent CMS scenario and sensitivity execution, no independent market evidence or FDR contribution.',
        'files': {p.name: {'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'bytes': p.stat().st_size} for p in sorted(target.iterdir()) if p.is_file()},
    }
    (target / 'run-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({'execution': target.name, 'returncode': result.returncode, 'receipt': str(target / 'run-receipt.json')}, indent=2))
    if result.returncode:
        print(result.stderr.decode(), file=sys.stderr)
        raise SystemExit(result.returncode)
    data = json.loads(result.stdout)
    print(json.dumps({
        'main': {name: {h: v['irr'] for h, v in case['values'].items()} for name, case in data['main_scenarios'].items()},
        'retained_operating_valuation': {name: {h: v['irr'] for h, v in case['retained_operating_valuation'].items()} for name, case in data['main_scenarios'].items()},
        'challenges': {name: {h: v['irr'] for h, v in case['values'].items()} for name, case in data['challenges'].items()},
        'reverse_cash_budget': data['reverse_cash_budget'],
        'current_operating_multiple': data['current_selected_ev_to_after_lease_cash_earnings'],
        'rbi': data['rbi'],
    }, indent=2))
