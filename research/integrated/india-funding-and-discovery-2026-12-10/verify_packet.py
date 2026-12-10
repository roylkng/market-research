"""Verify the frozen packet without requiring scratch originals or its source ZIP.

Exact CPython 3.12.14 is required. Successful numerical outputs are replayed in
temporary repository copies. The failed discovery review is reproduced as a
failure, not counted as a successful review. Two source-coupled review programs
use the explicitly bounded AST adapter below. It omits source I/O only, retains
the numerical statements and labels cached prices as retained evidence.

--originals additionally hashes actual repository-relative source payloads.
--archive PATH additionally checks the actual source ZIP and every member.
--receipt PATH preserves this verification attempt without overwriting a file.
No mode edits a preserved execution or establishes new investment evidence.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile
import traceback
import zipfile

PACKET = Path(__file__).resolve().parent
REPO = PACKET.parents[2]
RELATIVE_PACKET = PACKET.relative_to(REPO)

# This adapter never changes the frozen program file. Hash-pinned source is
# compiled in memory after omitting the declared, contiguous source-I/O block.
# Its numerical statements, assertions, comparisons and Decimal precision remain.
PORTABLE_RUNNER = r'''
import ast, hashlib, json, sys, traceback
from pathlib import Path
kind, program_text, cache_text, event_text = sys.argv[1:]
program, cache, event = Path(program_text), Path(cache_text), Path(event_text)
raw = program.read_bytes()
tree = ast.parse(raw, filename=str(program))
def assignment(name):
    matches = [i for i,n in enumerate(tree.body) if isinstance(n, ast.Assign) and
               any(isinstance(t, ast.Name) and t.id == name for t in n.targets)]
    if len(matches) != 1:
        raise RuntimeError('Portable adapter anchor mismatch: ' + name)
    return matches[0]
namespace = {'__name__': '__main__', '__file__': str(program)}
if kind == 'discovery':
    start, stop = assignment('source_hashes') + 1, assignment('market_matches')
    if not isinstance(tree.body[start], ast.For) or not isinstance(tree.body[start].target, ast.Name) or tree.body[start].target.id != 'log_name':
        raise RuntimeError('Discovery source-I/O start changed')
    retained = json.loads(cache.read_text())
    namespace.update(market_rows=list(retained['rows'].values()), member=retained['archive_member'])
elif kind == 'pricol':
    start, stop = assignment('sources') + 1, assignment('pins')
    if not isinstance(tree.body[start], ast.For) or not isinstance(tree.body[start].target, ast.Name) or tree.body[start].target.id != 'lane':
        raise RuntimeError('Pricol source-I/O start changed')
    namespace.update(prices=[])
else:
    raise RuntimeError('Unknown bounded replay adapter')
if not start < stop:
    raise RuntimeError('Empty or reversed source-I/O block')
removed = tree.body[start:stop]
event_record = {
    'mode': 'NUMERICAL_BODY_REPLAY_WITH_SOURCE_IO_OMITTED',
    'original_program_sha256': hashlib.sha256(raw).hexdigest(),
    'omitted_statement_count': len(removed),
    'omitted_start_line': removed[0].lineno,
    'omitted_end_line': removed[-1].end_lineno,
    'omitted_ast_sha256': hashlib.sha256(ast.dump(ast.Module(body=removed, type_ignores=[]), include_attributes=False).encode()).hexdigest(),
    'fresh_original_source_reads': 0,
    'cached_market_rows_used': len(namespace.get('market_rows', [])),
}
tree.body = tree.body[:start] + tree.body[stop:]
try:
    exec(compile(tree, str(program), 'exec'), namespace)
except BaseException as exc:
    frames = traceback.extract_tb(exc.__traceback__)
    last = frames[-1]
    event_record['exception'] = {'type': type(exc).__name__, 'message': str(exc),
                                'filename': last.filename, 'line': last.lineno, 'source_line': last.line}
    raise
finally:
    event.write_text(json.dumps(event_record, indent=2) + '\n')
'''


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def safe_path(root, relative):
    relative = str(relative)
    parts = PurePosixPath(relative)
    require(not parts.is_absolute() and ".." not in parts.parts and "\\" not in relative,
            "Unsafe relative path: " + relative)
    path = root / parts
    require(not path.is_symlink() and path.resolve().is_relative_to(root.resolve()), "Escaping path: " + relative)
    return path


def check_file(path, expected):
    raw = path.read_bytes()
    if isinstance(expected, str):
        require(sha(raw) == expected, "SHA256 mismatch: " + str(path))
    else:
        require(len(raw) == expected["bytes"], "Byte-count mismatch: " + str(path))
        require(sha(raw) == expected["sha256"], "SHA256 mismatch: " + str(path))
    return raw


def check_receipts(spec):
    checked = 0
    for run in spec["runs"]:
        base = safe_path(PACKET, run["directory"])
        receipt = load(base / "run-receipt.json")
        require(receipt[run["runtime_key"]] == run["runtime_value"], "Retained runtime differs: " + run["id"])
        for key, value in run.get("receipt_assertions", {}).items():
            require(receipt[key] == value, "Receipt state differs: " + run["id"] + "/" + key)
        for field in ("files", "review_artifact_hashes"):
            for name, declaration in receipt.get(field, {}).items():
                check_file(safe_path(base, name), declaration)
                checked += 1
        for row in receipt.get("paths", []):
            raw = check_file(safe_path(REPO, row["path"]), row)
            if "git_blob_sha1" in row:
                blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
                require(blob == row["git_blob_sha1"], "Recorded Git blob differs: " + row["path"])
            checked += 1
        for relative, declaration in receipt.get("author_artifact_pins", {}).items():
            check_file(safe_path(REPO, relative), declaration)
            checked += 1
        if run["id"] == "pricol-author-v001":
            for name, key in (("inputs.json", "inputs_sha256"), ("calculate.py", "code_sha256"), ("results.json", "results_sha256")):
                check_file(base / name, receipt[key])
                checked += 1
    for relative, record in load(PACKET / "reviews/vintage-arithmetic/v001/author-pins.json")["files"].items():
        check_file(safe_path(REPO, relative), record)
        checked += 1
    for record in load(PACKET / "reviews/discovery-arithmetic/v002/author-pins.json"):
        check_file(safe_path(REPO, record["path"]), record["sha256"])
        require(record["matches_author_receipt"] is True, "Discovery author-pin failure was hidden")
        checked += 1
    return checked


def check_failed_attempt():
    base = PACKET / "reviews/discovery-arithmetic/v001"
    result = load(base / "results.json")
    require(result["status"] == "FAILED_STRICT_SOURCE_CASHFLOW_IDENTITY" and result["exit_code"] == 1,
            "The preserved failed review was relabeled")
    require(result["complete_numeric_results"] is None and result["annual_rows_emitted"] == 0,
            "The failed review was promoted to complete numerical output")
    with (base / "annual-ledger.csv").open(newline="") as stream:
        require(len(list(csv.DictReader(stream))) == 0, "Failed review contains unreported annual rows")
    log = (base / "execution-log.txt").read_text()
    require("assert selected - release == ex_wc" in log and log.rstrip().endswith("AssertionError"),
            "Preserved failure log differs from its declared cause")


def check_source_declarations(with_originals, archive_path, spec):
    inventory = load(PACKET / "source-originals.json")
    originals = inventory["originals"]
    totals = inventory["totals"]
    require(len(originals) == totals["unique_original_payload_count"], "Original inventory count mismatch")
    require(len({x["sha256"] for x in originals}) == len(originals), "Duplicate source payload hash")
    require(sum(x["bytes"] for x in originals) == totals["original_bytes"], "Original byte-total mismatch")
    require(sum(len(x["aliases"]) for x in originals) == totals["source_alias_count"], "Source alias-count mismatch")
    for row in inventory["source_manifest_inputs"]:
        check_file(safe_path(REPO, row["path"]), row)
    previous = inventory["upstream_provenance_inventory"]
    check_file(safe_path(REPO, previous["path"]), previous)
    checked_paths = 0
    for item in originals:
        safe_path(Path("/declared-archive"), item["archive_member"])
        require(len(item["sha256"]) == 64 and item["bytes"] >= 0, "Invalid source byte/hash declaration")
        require(item["canonical_repository_path"] in item["repository_paths"], "Canonical original path missing")
        for relative in item["repository_paths"]:
            path = safe_path(REPO, relative)
            if with_originals:
                check_file(path, item)
                checked_paths += 1
    archive_report = None
    if archive_path:
        check_file(archive_path, spec["source_archive"])
        expected = {item["archive_member"]: item for item in originals}
        for member, local in (("README.md", "SOURCE_ARCHIVE_README.md"), ("source-originals.json", "source-originals.json")):
            raw = (PACKET / local).read_bytes()
            expected[member] = {"bytes": len(raw), "sha256": sha(raw)}
        with zipfile.ZipFile(archive_path) as archive:
            require(len(archive.namelist()) == len(set(archive.namelist())) and set(archive.namelist()) == set(expected),
                    "Source ZIP member set mismatch")
            require(archive.testzip() is None, "Source ZIP CRC failure")
            for name, declaration in expected.items():
                raw = archive.read(name)
                require(len(raw) == declaration["bytes"] and sha(raw) == declaration["sha256"], "Source ZIP member mismatch: " + name)
        archive_report = {"bytes": archive_path.stat().st_size, "sha256": spec["source_archive"]["sha256"], "members_checked": len(expected), "crc": "PASS"}
    return {"declared_payloads": len(originals), "declared_aliases": totals["source_alias_count"],
            "actual_original_paths_hashed": checked_paths, "actual_archive": archive_report,
            "source_semantic_review_performed": False}


def check_cached_prices():
    common = {x["TckrSymb"]: x for x in load(PACKET / "market-reference.json")["selected_rows"]}
    cached = load(PACKET / "reviews/discovery-arithmetic/v002/market-rows.json")
    inputs = load(PACKET / "reviews/discovery-arithmetic/v002/inputs.json")
    for symbol, row in cached["rows"].items():
        for field in ("TradDt", "TckrSymb", "SctySrs", "ISIN", "ClsPric", "LastPric", "TtlTradgVol", "TtlTrfVal"):
            require(row[field] == common[symbol][field], "Retained discovery market-row mismatch: " + symbol + "/" + field)
        require(row["ISIN"] == inputs["companies"][symbol]["isin"], "Retained discovery ISIN mismatch")
    from decimal import Decimal
    for symbol, item in load(PACKET / "reviews/pricol-arithmetic/v001/inputs.json")["reference_price_checks"].items():
        row = common[symbol]
        require(row["ISIN"] == item["isin"] and row["TradDt"] == item["date"] and row["SctySrs"] == "EQ" and
                Decimal(row["ClsPric"]) == Decimal(item["close"]), "Retained Pricol/CMS price mismatch")
    return {"discovery_cached_rows": len(cached["rows"]), "pricol_cms_cached_prices": 2, "fresh_original_market_reads": 0}


def compare_output(preserved, generated, normalization=None):
    expected = preserved.read_bytes()
    actual = generated.read_bytes()
    if normalization == "pricol_portable_source_fields":
        left, right = json.loads(actual), json.loads(expected)
        require(left.pop("source_originals_rehashed") == [], "Portable replay claimed source reads")
        require(left.pop("reference_prices") == [], "Portable replay claimed original price reads")
        require(len(right.pop("source_originals_rehashed")) == 20 and len(right.pop("reference_prices")) == 2,
                "Preserved Pricol source-review coverage changed")
        require(left == right, "Pricol numerical output differs beyond declared source-only omissions")
        status = "IDENTICAL_JSON_EXCEPT_TWO_EXPLICIT_SOURCE_CUSTODY_FIELDS"
    else:
        require(actual == expected, "Numerical replay bytes differ: " + str(preserved.relative_to(PACKET)))
        status = "BYTE_IDENTICAL"
    return {"preserved_path": str(preserved.relative_to(PACKET)), "preserved_sha256": sha(expected),
            "replay_sha256": sha(actual), "status": status}


def replay(run, report):
    event = {"id": run["id"], "kind": run["kind"], "expected_exit": run["expected_exit"], "started_at_utc": now()}
    report["replays"].append(event)
    with tempfile.TemporaryDirectory(prefix="india-funding-verification-") as directory:
        temporary = Path(directory)
        staged_repo = temporary / "repo"
        staged = staged_repo / RELATIVE_PACKET
        shutil.copytree(PACKET, staged, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copyfile(REPO / "AGENTS.md", staged_repo / "AGENTS.md")
        base = safe_path(staged, run["directory"])
        program = base / run["program"]
        fresh = temporary / "fresh-output"
        adapter_event = temporary / "portable-adapter-event.json"
        cached_path = temporary / "retained-market-rows.json"
        cached_path.write_bytes((PACKET / "reviews/discovery-arithmetic/v002/market-rows.json").read_bytes())
        for name in run.get("remove_in_staged_copy", []):
            target = safe_path(base, name)
            if target.exists():
                target.unlink()
        command = [sys.executable, str(program)]
        if run["replay_mode"] == "output_directory":
            command += ["--output-dir", str(fresh)]
            output_base = fresh
        else:
            output_base = base
        if run.get("portable_adapter"):
            command = [sys.executable, "-c", PORTABLE_RUNNER, run["portable_adapter"], str(program), str(cached_path), str(adapter_event)]
        event["replay_mode"] = run["replay_mode"]
        event["preserved_program_changed"] = False
        event["source_io_adapter"] = run.get("portable_adapter")
        process = subprocess.run(command, cwd=staged_repo, capture_output=True, timeout=45)
        event.update(exit_code=process.returncode, stdout=process.stdout.decode(errors="replace"), stderr=process.stderr.decode(errors="replace"))
        if adapter_event.exists():
            adapted = load(adapter_event)
            event["adapter_event"] = adapted
            require(adapted["omitted_ast_sha256"] == run["omitted_ast_sha256"], "Portable source-I/O omission changed")
            require(adapted["omitted_start_line"] == run["omitted_start_line"] and adapted["omitted_end_line"] == run["omitted_end_line"],
                    "Portable source-I/O bounds changed")
            require(adapted["fresh_original_source_reads"] == 0, "Portable source-read claim is inconsistent")
        require(process.returncode == run["expected_exit"], "Unexpected replay exit: " + run["id"])
        if run["expected_exit"] != 0:
            exc = event["adapter_event"].get("exception", {})
            require(exc.get("type") == "AssertionError" and exc.get("line") == 99 and
                    exc.get("source_line") == "assert selected - release == ex_wc", "Failed review did not reproduce its exact original assertion")
            require(not (base / "results.json").exists() and not (base / "annual-ledger.csv").exists(),
                    "Failed replay unexpectedly emitted complete numerical outputs")
            event["status"] = "EXPECTED_HISTORICAL_FAILURE_REPRODUCED"
        else:
            event["outputs"] = [compare_output(safe_path(PACKET, run["directory"] + "/" + row["name"]),
                                               output_base / row["name"], row.get("normalization")) for row in run["outputs"]]
            if run.get("portable_adapter") == "discovery":
                require(load(base / "source-hash-verification.json") == [], "Portable discovery replay claimed original custody")
                receipt = load(base / "run-receipt.json")
                require(receipt["source_originals_rehashed"] == 0 and receipt["comparison_failures"] == 0,
                        "Portable discovery receipt scope or comparisons differ")
            if run["id"] == "vintage-independent-v001":
                require(process.stdout == (PACKET / run["directory"] / "stdout.txt").read_bytes() and process.stderr == b"",
                        "Vintage independent stdout/stderr differs")
            event["status"] = "PASS_NUMERICAL_REPLAY_ONLY"
        event["finished_at_utc"] = now()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--originals", action="store_true", help="Additionally hash actual source paths under the repository")
    parser.add_argument("--archive", type=Path, help="Additionally verify the exact preserved source ZIP")
    parser.add_argument("--receipt", type=Path, help="Fresh path for this attempt's complete verification receipt")
    args = parser.parse_args()
    if args.receipt:
        require(not args.receipt.exists(), "Verification receipt exists. Choose a new attempt path.")
        require(not any(parent.name in {"execution", "v001", "v002"} for parent in args.receipt.resolve().parents),
                "Verification receipt must not be written inside a frozen execution")
    report = {"schema": "india-funding-packet-verification-v1", "started_at_utc": now(), "status": "STARTED",
              "python": sys.version, "python_implementation": sys.implementation.name,
              "verifier_sha256": sha(Path(__file__).read_bytes()),
              "portable_adapter_sha256": sha(PORTABLE_RUNNER.encode()), "replays": [],
              "independent_market_trials_added": 0, "independent_validation_units_added": 0,
              "scope": "Frozen-file custody and isolated numerical reproduction. Source-semantic and investment validation are excluded."}
    code = 0
    try:
        require(sys.implementation.name == "cpython" and sys.version_info[:3] == (3, 12, 14),
                "Exact CPython 3.12.14 is required")
        spec_raw = (PACKET / "verification-pins.json").read_bytes()
        spec = json.loads(spec_raw)
        report["verification_pins_sha256"] = sha(spec_raw)
        require(spec["schema"] == "india-funding-frozen-execution-pins-v1" and spec["status"] == "FROZEN", "Unrecognized or unfrozen verifier specification")
        require(spec["python"] == "3.12.14", "Frozen specification runtime differs")
        require(len(spec["runs"]) == 8 and len({x["id"] for x in spec["runs"]}) == 8, "Execution inventory differs")
        expected_results = {str(PurePosixPath(x["directory"]) / "results.json") for x in spec["runs"]}
        actual_results = {str(x.relative_to(PACKET)) for x in PACKET.rglob("results.json")}
        require(actual_results == expected_results, "Result-path inventory is stale or incomplete")
        for relative, declaration in spec["pinned_files"].items():
            check_file(safe_path(PACKET, relative), declaration)
        report["pinned_files_checked"] = len(spec["pinned_files"])
        for left, right in spec["exact_archival_copies"]:
            require(safe_path(PACKET, left).read_bytes() == safe_path(PACKET, right).read_bytes(), "Exact archival copy differs: " + left)
        report["receipt_file_declarations_checked"] = check_receipts(spec)
        check_failed_attempt()
        report["retained_price_consistency"] = check_cached_prices()
        report["source_custody"] = check_source_declarations(args.originals, args.archive.resolve() if args.archive else None, spec)
        for run in spec["runs"]:
            replay(run, report)
        # Repeat frozen pins after replay to prove that all persistent directories stayed unchanged.
        for relative, declaration in spec["pinned_files"].items():
            check_file(safe_path(PACKET, relative), declaration)
        report.update(status="PASS_WITH_EXPLICIT_SCOPE", successful_author_replays=4, successful_independent_numerical_replays=3,
                      expected_failed_review_replays=1, persistent_pinned_files_unchanged=True)
    except Exception as exc:
        code = 1
        report.update(status="FAIL_CLOSED_ATTEMPT_PRESERVED", error_type=type(exc).__name__, error=str(exc), traceback=traceback.format_exc())
    finally:
        report["finished_at_utc"] = now()
        if args.receipt:
            args.receipt.parent.mkdir(parents=True, exist_ok=True)
            with args.receipt.open("x", encoding="utf-8") as stream:
                json.dump(report, stream, indent=2, ensure_ascii=False)
                stream.write("\n")
        print(json.dumps(report, indent=2, ensure_ascii=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
