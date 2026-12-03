#!/usr/bin/env python3
"""Reproduce seven declared numerical artifacts in temporary copies only.

Default execution checks saved calculation and review bytes. Source-original
rehashing is an explicit, separate mode requiring the retained source directory.
The Rational v1 calculator is reconstructed, not exact prior calculator custody.
"""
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
# Each pair is (generated relative path, archived reviewed relative path).
JOBS = [
    {"id": "rational-author", "script": "rational/calculate.py", "outputs": [
        ("rational/results.json", "rational/results.json"),
        ("rational/annual-cash-paths.csv", "rational/annual-cash-paths.csv")]},
    {"id": "veralto-author", "script": "veralto/calculate_veralto.py", "outputs": [
        ("veralto/results.json", "veralto/results.json"),
        ("veralto/annual-cash-ledger.csv", "veralto/annual-cash-ledger.csv")]},
    {"id": "rational-review", "script": "rational/review/independent_review.py", "outputs": [
        ("rational/review/review-results.json", "rational/review/review-results.json")]},
    {"id": "veralto-review", "script": "veralto/review/independent_veralto.py", "outputs": [
        ("veralto/review/review-results.json", "veralto/review/review-results.json")]},
    {"id": "rational-v1-reconstructed-calculator", "script": "rational/revisions/v1/calculate.py", "outputs": [
        ("rational/revisions/v1/model-output.json", "rational/revisions/v1/model-results.json")],
     "unarchived_generated_support": ["rational/revisions/v1/annual-cash-paths.csv"]},
    {"id": "veralto-initial-executed-draft", "script": "veralto/drafts/initial-executed/calculate_veralto.py", "outputs": [
        ("veralto/drafts/initial-executed/model-output.json", "veralto/drafts/initial-executed/model-results.json"),
        ("veralto/drafts/initial-executed/annual-cash-ledger.csv", "veralto/drafts/initial-executed/annual-cash-ledger.csv")]},
    {"id": "veralto-one-year-prefunding-draft", "script": "veralto/drafts/one-year-maturity-prefunding/calculate_veralto.py", "outputs": [
        ("veralto/drafts/one-year-maturity-prefunding/results.json", "veralto/drafts/one-year-maturity-prefunding/results.json"),
        ("veralto/drafts/one-year-maturity-prefunding/annual-cash-ledger.csv", "veralto/drafts/one-year-maturity-prefunding/annual-cash-ledger.csv")]},
]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot():
    return {str(path.relative_to(ROOT)): sha256(path) for path in ROOT.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts}


def load(path):
    return json.loads(path.read_text())


def source_records():
    rational = load(ROOT / "rational/sources.json")["sources"]
    for record in rational:
        yield {"lane": "rational", "source_id": record["source_id"],
               "path": record.get("local_file") if record.get("captured_original") else None,
               "sha256": record.get("sha256"), "bytes": record.get("bytes")}
    veralto = load(ROOT / "veralto/sources.json")["source_records"]
    for record in veralto:
        capture = record.get("capture") or {}
        yield {"lane": "veralto", "source_id": record["id"], "path": capture.get("path"),
               "sha256": capture.get("sha256"), "bytes": capture.get("bytes")}
    exploration = load(ROOT / "exploration/source-custody.json")["sources"]
    for record in exploration:
        yield {"lane": "exploration", "source_id": record["source_id"],
               "path": "originals/" + record["original_filename"] if record.get("custody") == "downloaded_original_bytes" else None,
               "sha256": record.get("sha256"), "bytes": record.get("size_bytes")}


def check_archive_receipts():
    checked = []
    rational = ROOT / "rational/revisions/v1"
    for name, expected in load(rational / "archive-receipt.json")["sha256"].items():
        assert sha256(rational / name) == expected, ("Rational v1 recorded hash", name)
        checked.append(str((rational / name).relative_to(ROOT)))
    for folder in ("initial-executed", "one-year-maturity-prefunding"):
        directory = ROOT / "veralto/drafts" / folder
        for record in load(directory / "draft-provenance.json")["files"]:
            name = record.get("archived_filename", record.get("path"))
            path = directory / name
            assert sha256(path) == record["sha256"] and path.stat().st_size == record["bytes"], (folder, name)
            checked.append(str(path.relative_to(ROOT)))
    return checked


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--originals-root", type=Path,
                        help="Separately rehash retained originals under rational/, veralto/, exploration/")
    args = parser.parse_args()
    assert sys.version_info[:3] == (3, 12, 14), "Published numerical artifacts require Python 3.12.14"
    before = snapshot()
    archives = check_archive_receipts()
    checked, generated_support = [], []
    with tempfile.TemporaryDirectory(prefix="funded-needs-reproduction-") as directory:
        temporary_packet = Path(directory) / ROOT.name
        shutil.copytree(ROOT, temporary_packet, ignore=shutil.ignore_patterns("__pycache__"))
        for job in JOBS:
            for generated, archived in job["outputs"]:
                assert archived in before, (job["id"], "Missing archived output", archived)
                generated_path = temporary_packet / generated
                if generated_path.exists():
                    generated_path.unlink()
            script = temporary_packet / job["script"]
            process = subprocess.run([sys.executable, str(script)], cwd=script.parent,
                                     capture_output=True, text=True)
            assert process.returncode == 0, f"{job['id']}: {process.stdout}\n{process.stderr}"
            for generated, archived in job["outputs"]:
                generated_path = temporary_packet / generated
                assert generated_path.is_file(), (job["id"], "Output not generated", generated)
                assert sha256(generated_path) == before[archived], (job["id"], "Output bytes differ", archived)
                checked.append({"job": job["id"], "generated": generated, "archived": archived, "sha256": before[archived]})
            for path in job.get("unarchived_generated_support", []):
                assert (temporary_packet / path).is_file(), path
                generated_support.append({"path": path, "status": "Generated in temporary execution. No archived byte comparison or exact prior CSV custody claimed."})
    custody_counts = {}
    verified_originals = []
    for record in source_records():
        counts = custody_counts.setdefault(record["lane"], {"source_records": 0, "declared_captured_originals": 0, "records_without_original_custody": 0})
        counts["source_records"] += 1
        if record["path"] and record["sha256"]:
            assert len(record["sha256"]) == 64 and int(record["bytes"]) > 0, record
            counts["declared_captured_originals"] += 1
            if args.originals_root is not None:
                path = args.originals_root / record["lane"] / record["path"]
                assert path.stat().st_size == record["bytes"] and sha256(path) == record["sha256"], record
                verified_originals.append({"lane": record["lane"], "source_id": record["source_id"], "sha256": record["sha256"]})
        else:
            counts["records_without_original_custody"] += 1
    annual_rows = {}
    for lane, filename in (("rational", "annual-cash-paths.csv"), ("veralto", "annual-cash-ledger.csv")):
        with (ROOT / lane / filename).open(newline="") as stream:
            annual_rows[lane] = sum(1 for _ in csv.DictReader(stream))
        assert annual_rows[lane] == 30, (lane, annual_rows[lane])
    assert snapshot() == before, "Original packet changed during verification"
    print(json.dumps({
        "status": "PASS_NUMERICAL_REPRODUCTION_ONLY", "runtime": sys.version.split()[0],
        "declared_entrypoint_executions": len(JOBS), "execution_count_note": "Rational's review additionally performs two isolated author-code checks internally.",
        "numerical_result_artifacts_reproduced": sum(item["archived"].endswith(".json") for item in checked),
        "annual_csv_artifacts_reproduced": sum(item["archived"].endswith(".csv") for item in checked),
        "outputs_reproduced": checked, "current_annual_rows": annual_rows,
        "archive_file_hashes_checked": archives,
        "rational_v1_custody_limit": "Input/result bytes are retained. The calculator was reconstructed by reversing recorded patches and is not exact independently captured prior calculator custody.",
        "unarchived_generated_supporting_outputs": generated_support,
        "source_custody_counts": custody_counts, "source_original_hashes_reverified_in_this_run": args.originals_root is not None,
        "original_source_hashes_verified": verified_originals,
        "default_source_limit": "Manifest and static receipt checks do not rehash original documents or validate their claims. Original rehashing requires --originals-root.",
        "original_packet_unchanged": True, "independent_market_trial_increment": 0,
        "independent_validation_evidence_increment": 0, "live_capital_allowed": False,
    }, indent=2))


if __name__ == "__main__":
    main()
