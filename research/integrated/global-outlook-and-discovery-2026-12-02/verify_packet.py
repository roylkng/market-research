#!/usr/bin/env python3
"""Reproduce the dated packet without mutating its reviewed output files."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
JOBS = [
    ("outlook/calculate.py", ["outlook/results.json"]),
    ("pricol/calculate.py", ["pricol/results.json", "pricol/annual_ledger.csv", "pricol/valuation_grid.csv"]),
    ("rishabh/calculate.py", ["rishabh/results.json", "rishabh/annual.csv"]),
    ("global-discovery/calculate.py", ["global-discovery/results.json", "global-discovery/annual.csv"]),
    ("rishabh/superseded-draft-v1/calculate.py", ["rishabh/superseded-draft-v1/results.json", "rishabh/superseded-draft-v1/annual.csv"]),
    ("rishabh/superseded-draft-v1.1/calculate.py", ["rishabh/superseded-draft-v1.1/results.json", "rishabh/superseded-draft-v1.1/annual.csv"]),
    ("rishabh/superseded-draft-v1.2/calculate.py", ["rishabh/superseded-draft-v1.2/results.json", "rishabh/superseded-draft-v1.2/annual.csv"]),
    ("reviews/pricol_review.py", ["reviews/review-results.json"]),
    ("reviews/rishabh_review.py", ["reviews/rishabh-review-results.json"]),
]


def source_records():
    for lane in ("outlook", "pricol", "rishabh", "global-discovery"):
        data = json.loads((ROOT / lane / "source-manifest.json").read_text())
        for record in data.get("sources", data.get("records", [])):
            yield lane, record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-local-originals", action="store_true")
    args = parser.parse_args()
    assert sys.version_info[:3] == (3, 12, 14), "Published calculations require Python 3.12.14"
    before = {str(p.relative_to(ROOT)): p.read_bytes() for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    checked = []
    with tempfile.TemporaryDirectory(prefix="global-outlook-check-") as directory:
        copy = Path(directory) / ROOT.name
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("__pycache__"))
        for script, outputs in JOBS:
            completed = subprocess.run([sys.executable, str(copy / script)], cwd=copy, capture_output=True, text=True)
            assert completed.returncode == 0, f"{script}: {completed.stdout}\n{completed.stderr}"
            for output in outputs:
                assert (copy / output).read_bytes() == before[output], f"Numerical output changed: {output}"
                checked.append(output)
    original_count = 0
    unavailable_count = 0
    for lane, record in source_records():
        path = record.get("local_path", record.get("path"))
        digest = record.get("sha256")
        if path and digest:
            assert len(digest) == 64 and int(record["bytes"]) > 0, (lane, record)
            if args.verify_local_originals:
                content = Path(path).read_bytes()
                assert len(content) == record["bytes"]
                assert hashlib.sha256(content).hexdigest() == digest, (lane, record.get("id", record.get("source_id")))
            original_count += 1
        else:
            unavailable_count += 1
    current_rows = {}
    for lane, filename in [("pricol", "annual_ledger.csv"), ("rishabh", "annual.csv"), ("global-discovery", "annual.csv")]:
        with (ROOT / lane / filename).open(newline="") as stream:
            current_rows[lane] = sum(1 for _ in csv.DictReader(stream))
    assert {str(p.relative_to(ROOT)): p.read_bytes() for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in p.parts} == before
    print(json.dumps({
        "status": "PASS_NUMERICAL_REPRODUCTION_ONLY",
        "runtime": sys.version.split()[0],
        "calculator_executions": len(JOBS),
        "outputs_reproduced": len(checked),
        "current_annual_rows": current_rows,
        "declared_original_source_records": original_count,
        "records_without_original_custody": unavailable_count,
        "local_original_hashes_reverified": args.verify_local_originals,
        "independent_market_trials_added": 0,
        "independent_validation_evidence_added": 0,
    }, indent=2))


if __name__ == "__main__":
    main()
