"""Execute one published calculator revision and retain its actual receipt."""
from __future__ import annotations
import datetime as dt
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


if __name__ == '__main__':
    assert sys.version_info[:3] == (3, 12, 14), sys.version
    label = sys.argv[1]
    destination = ROOT / 'execution' / label
    destination.mkdir(parents=True, exist_ok=False)
    watched = ['inputs.json', 'calculate.py']
    inputs = {}
    for name in watched:
        raw = (ROOT / name).read_bytes()
        (destination / name).write_bytes(raw)
        inputs[name] = {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}
    command = [sys.executable, str(ROOT / 'calculate.py'), '--output-dir', str(destination)]
    started = dt.datetime.now(dt.UTC).isoformat()
    process = subprocess.run(command, capture_output=True, text=True)
    (destination / 'stdout.txt').write_text(process.stdout)
    (destination / 'stderr.txt').write_text(process.stderr)
    outputs = {}
    for name in ('results.json', 'annual-ledger.csv', 'stdout.txt', 'stderr.txt'):
        path = destination / name
        if path.exists():
            raw = path.read_bytes()
            outputs[name] = {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}
    receipt = {'started_at_utc': started, 'finished_at_utc': dt.datetime.now(dt.UTC).isoformat(),
               'runtime': sys.version, 'platform': platform.platform(), 'command': command,
               'return_code': process.returncode, 'inputs': inputs, 'outputs': outputs,
               'scenario_count': len(json.loads((destination / 'inputs.json').read_text())['scenarios']),
               'kind': 'One dependent scenario-calculator invocation with explicit valuation sensitivities. No independent validation observations.'}
    (destination / 'run-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(process.stdout)
    print(process.stderr, file=sys.stderr)
    raise SystemExit(process.returncode)
