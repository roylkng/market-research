#!/usr/bin/env python3
"""Reproduce this packet without changing its author or reviewer artifacts.

Python 3.12.14, standard library only. Default mode checks arithmetic, preserved
failure behavior, byte declarations and accounting. It does not read original
publisher payloads. --originals-root additionally rehashes actual source files
and replays the archived review that requires four real PDFs.
--check-publication-baseline checks the dated global preservation snapshot.
Omit that switch in future CI, which may contain legitimate later RTA changes.
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


PACKET = Path(__file__).resolve().parent
REPO = PACKET.parents[2]
PREFIX = PACKET.relative_to(REPO).as_posix() + "/"
GROUP = "INTEGRATED-DELIVERY-ECONOMICS-20261204"

AUTHOR_RUNS = [
    ("geberit", "calculate.py", "results.json", False),
    ("geberit/drafts/v1-before-reverse-bracket-fix", "calculate.py", "results.json", False),
    ("geberit/drafts/v2-before-strategic-capex-floor", "calculate.py", "results.json", False),
    ("geberit/drafts/v3-before-maturity-risk-disclosure", "calculate.py", "results.json", False),
    ("novonesis", "calculator.py", "results.json", False),
    ("novonesis/drafts/01-initial-funding-failure", "calculator.py", "failure-results.json", True),
    ("novonesis/drafts/02-first-complete-results", "calculator.py", "results.json", False),
    ("novonesis/drafts/03-before-feed-deferred-reserve", "calculator.py", "results.json", False),
]

REVIEW_RUNS = [
    ("geberit/review", "geberit", False, False),
    ("geberit/review/drafts/v1-capex-horizon-diagnostic", "geberit", False, False),
    ("novonesis/review", "novonesis", False, False),
    ("novonesis/review/drafts/01-before-feed-deferred-reserve",
     "novonesis/drafts/03-before-feed-deferred-reserve", True, True),
    ("novonesis/review/drafts/02-optional-source-hash-guard", "novonesis", False, True),
]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    return sha(path.read_bytes())


def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def canonical(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False).encode())


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def safe_child(root, relative):
    path = root / relative
    require(path.resolve().is_relative_to(root.resolve()), "Path escapes root: " + relative)
    return path


def check_record(path, record):
    raw = path.read_bytes()
    expected_size = record.get("size_bytes", record.get("bytes"))
    require(sha(raw) == record["sha256"], "Hash mismatch: " + str(path))
    if expected_size is not None:
        require(len(raw) == expected_size, "Length mismatch: " + str(path))


def check_archival_receipts():
    receipts = sorted(PACKET.glob("geberit/drafts/*/archive-receipt.json"))
    receipts += sorted(PACKET.glob("geberit/review/drafts/*/archive-receipt.json"))
    receipts += sorted(PACKET.glob("novonesis/drafts/*/provenance.json"))
    receipts += sorted(PACKET.glob("novonesis/review/drafts/*/archive-receipt.json"))
    receipts += [PACKET / "novonesis/drafts/01-initial-funding-failure/failure-results.json"]
    count = 0
    for receipt in receipts:
        payload = load(receipt)
        records = payload.get("files", payload.get("records"))
        require(records is not None, "No archived file declarations: " + str(receipt))
        if isinstance(records, dict):
            records = [dict(record, path=name) for name, record in records.items()]
        for record in records:
            name = record.get("path", record.get("original_path"))
            require(name is not None, "Missing archived filename")
            check_record(safe_child(receipt.parent, name), record)
            count += 1
    freeze = load(PACKET / "novonesis/model-freeze.json")
    for name, record in freeze["core_files"].items():
        check_record(PACKET / "novonesis" / name, record)
    g_freeze = load(PACKET / "geberit/handoff-manifest.json")
    g_core = {"inputs.json", "calculate.py", "results.json", "annual-cash-paths.csv"}
    g_records = [r for r in g_freeze["files"] if r["path"] in g_core]
    require({r["path"] for r in g_records} == g_core, "Geberit core freeze is incomplete")
    for record in g_records:
        check_record(PACKET / "geberit" / record["path"], record)
    return {"receipts_checked": len(receipts), "archived_file_declarations_checked": count,
            "current_novonesis_freeze_checked": True, "current_geberit_core_freeze_checked": True}


def run_command(command, cwd):
    return subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=180)


def compare_output(expected, actual):
    require(actual.exists(), "Expected generated output missing: " + str(actual))
    expected_raw, actual_raw = expected.read_bytes(), actual.read_bytes()
    require(actual_raw == expected_raw, "Replay differs from preserved bytes: " + str(expected))
    return {"sha256": sha(actual_raw), "bytes": len(actual_raw), "byte_identical": True}


def replay_author(directory, script_name, result_name, expected_failure):
    source = PACKET / directory
    expected = source / result_name
    with tempfile.TemporaryDirectory(prefix="delivery-author-") as temporary:
        stage = Path(temporary)
        for name in (script_name, "inputs.json"):
            shutil.copyfile(source / name, stage / name)
        output = stage / "generated"
        if script_name == "calculate.py":
            command = [sys.executable, str(stage / script_name), "--inputs",
                       str(stage / "inputs.json"), "--output-dir", str(output)]
        else:
            command = [sys.executable, str(stage / script_name),
                       str(stage / "inputs.json"), str(output)]
        process = run_command(command, stage)
        record = {"artifact": str(expected.relative_to(PACKET)),
                  "preserved_result_sha256": file_sha(expected)}
        if expected_failure:
            receipt = load(expected)
            require(process.returncode == receipt["observed_exit_code"], "Failure exit code changed")
            require(receipt["failure"] in process.stderr, "Expected FundingError signature absent")
            require(not (output / "results.json").exists(), "Failed draft unexpectedly produced results")
            record.update(status="EXPECTED_FAILURE_REPRODUCED", exit_code=process.returncode,
                          failure_signature=receipt["failure"], no_numeric_output=True,
                          scope="Reproduced failure behavior. The historical receipt is preserved, not regenerated.")
        else:
            require(process.returncode == 0, "Author replay failed: " + directory + "\n" + process.stderr[-3000:])
            record.update(status="BYTE_IDENTICAL_NUMERICAL_REPLAY", outputs={
                "results.json": compare_output(expected, output / "results.json"),
                "annual-cash-paths.csv": compare_output(source / "annual-cash-paths.csv",
                                                       output / "annual-cash-paths.csv")})
        return record


def replay_review(directory, author_directory, requires_originals, accepts_originals, originals_root):
    source = PACKET / directory
    author = PACKET / author_directory
    expected = source / "review-results.json"
    record = {"artifact": str(expected.relative_to(PACKET)),
              "preserved_result_sha256": file_sha(expected),
              "author_stage": author_directory,
              "reviewer_script_restored_at": "model/review/independent_review.py"}
    if requires_originals and originals_root is None:
        record.update(status="ARCHIVE_HASHES_CHECKED_NOT_NUMERICALLY_REPLAYED",
                      reason="Exact archived review requires four actual Novonesis PDFs. Run with --originals-root.",
                      source_originals_rehashed=False)
        return record
    with tempfile.TemporaryDirectory(prefix="delivery-review-") as temporary:
        stage = Path(temporary) / "model"
        stage.mkdir()
        names = ["inputs.json", "results.json", "annual-cash-paths.csv"]
        names.append("calculate.py" if directory.startswith("geberit/") else "calculator.py")
        if (author / "model-freeze.json").exists():
            names.append("model-freeze.json")
        for name in names:
            shutil.copyfile(author / name, stage / name)
        review_stage = stage / "review"
        review_stage.mkdir()
        shutil.copyfile(source / "independent_review.py", review_stage / "independent_review.py")
        provided = []
        if accepts_originals and originals_root is not None:
            originals = load(expected)["source_original_hashes"]
            (stage / "originals").mkdir()
            for name, expected_hash in originals.items():
                path = safe_child(originals_root / "novonesis/originals", name)
                require(file_sha(path) == expected_hash, "Archived reviewer original mismatch: " + name)
                shutil.copyfile(path, stage / "originals" / name)
                provided.append(name)
        process = run_command([sys.executable, str(review_stage / "independent_review.py")], stage)
        require(process.returncode == 0, "Review replay failed: " + directory + "\n" + process.stderr[-3000:])
        record.update(status="BYTE_IDENTICAL_NUMERICAL_REPLAY",
                      outputs={"review-results.json": compare_output(expected, review_stage / "review-results.json")},
                      source_originals_provided=provided,
                      source_originals_rehashed_for_this_replay=bool(provided),
                      source_scope="Stored source-hash declarations do not imply a new HTTP acquisition.")
        return record


def source_inventory(originals_root):
    declared = []
    g = load(PACKET / "geberit/original-source-manifest.json")
    g_sources = load(PACKET / "geberit/sources.json")["sources"]
    g_public = [x for x in g_sources if x.get("status") != "IMPORTED_PRIOR_RESEARCH"]
    require(len(g_public) == g["public_source_records"], "Geberit public-source count differs")
    require(len(g_sources) - len(g_public) == g["prior_research_records"], "Geberit prior count differs")
    for row in g["files"]:
        declared.append(dict(row, lane="geberit"))
    require(len(g["files"]) == g["captured_originals"], "Geberit original count differs")
    require(sum(r["size_bytes"] for r in g["files"]) == g["total_original_bytes"], "Geberit original bytes differ")
    n = load(PACKET / "novonesis/source-custody.json")
    n_sources = load(PACKET / "novonesis/sources.json")["sources"]
    require(len(n_sources) == n["source_records"], "Novonesis source count differs")
    check_record(PACKET / "novonesis" / n["source_manifest"]["path"], n["source_manifest"])
    for row in n["original_files"]:
        declared.append(dict(row, lane="novonesis"))
    require(len(n["original_files"]) == n["captured_original_files"], "Novonesis original count differs")
    c = load(PACKET / "cooling/source-custody.json")
    c_sources = load(PACKET / "cooling/sources.json")["sources"]
    require(len(c_sources) == c["source_records"], "Cooling source count differs")
    for row in c["verified_files"]:
        declared.append(dict(row, lane="cooling"))
    require(len(c["verified_files"]) == c["captured_originals"], "Cooling original count differs")
    cf = load(PACKET / "customer-followup/capture-receipts.json")["records"]
    cf_sources = load(PACKET / "customer-followup/sources.json")["source_records"]
    require(len(cf_sources) == len(cf), "Customer follow-up source count differs")
    for row in cf:
        if row.get("status") == "captured":
            declared.append(dict(row, lane="customer-followup", path=row["file"]))
    paths = [(x["lane"], x["path"]) for x in declared]
    require(len(paths) == len(set(paths)), "Duplicate captured original path")
    lengths = []
    for row in declared:
        expected = row.get("size_bytes", row.get("bytes"))
        require(isinstance(expected, int) and expected > 0, "Invalid original length declaration")
        require(len(row["sha256"]) == 64, "Invalid original SHA declaration")
        if originals_root is not None:
            check_record(safe_child(originals_root / row["lane"], row["path"]), row)
        lengths.append(expected)
    return {"public_source_records": len(g_public) + len(n_sources) + len(c_sources) + len(cf_sources),
            "prior_research_records": len(g_sources) - len(g_public),
            "all_source_records": len(g_sources) + len(n_sources) + len(c_sources) + len(cf_sources),
            "customer_evidence_already_in_geberit_count": True,
            "captured_original_payloads": len(declared), "declared_original_bytes": sum(lengths),
            "original_payloads_by_lane": dict(sorted(Counter(x["lane"] for x in declared).items())),
            "original_bytes_rehashed_this_execution": originals_root is not None,
            "source_check_status": "ACTUAL_ORIGINAL_BYTES_REHASHED" if originals_root else "DECLARATIONS_CHECKED_NO_ORIGINAL_BYTES_REHASHED",
            "novonesis_non_supporting_originals": {"context_only": n["context_only_originals"],
                "application_shell": n["application_shell_originals_non_support"]},
            "scope": "Captured payload counts do not measure independent evidence or verified business outcomes."}


def accounting_checks(expected_results, publication_baseline):
    baseline = load(PACKET / "reviews/accounting-baseline.json")
    manifest = load(REPO / "research/rta001-trials-v1.json")
    summary = load(REPO / "research/rta001-summary-v1.json")
    old_count = baseline["existing_trial_count"]
    if publication_baseline:
        require(canonical(manifest["trials"][:old_count]) == baseline["existing_trial_prefix_canonical_sha256"],
                "Existing RTA trial values or order changed")
        require(canonical(manifest["source_feasibility_results"]) == baseline["existing_source_feasibility_canonical_sha256"],
                "Existing source-feasibility accounting changed")
        other = {k: v for k, v in manifest.items() if k not in ("trials", "as_of_date")}
        require(canonical(other) == baseline["existing_manifest_other_fields_canonical_sha256"], "Other RTA fields changed")
        require(canonical(summary["fdr_families"]) == baseline["existing_summary_fdr_canonical_sha256"], "FDR results changed")
        for field in ("nominal_primary_supported_trials", "primary_unsupported_trials", "governance_conclusion"):
            key = {"nominal_primary_supported_trials": "existing_summary_nominal_supported",
                   "primary_unsupported_trials": "existing_summary_primary_unsupported",
                   "governance_conclusion": "existing_summary_governance_conclusion"}[field]
            require(summary[field] == baseline[key], "Existing evidence classification changed: " + field)
        for row in baseline["frozen_registry_protocol_files"]:
            raw = (REPO / row["path"]).read_bytes()
            require(sha(raw) == row["sha256"] and git_blob(raw) == row["git_blob_sha"], "Frozen file changed: " + row["path"])
    added = [r for r in manifest["trials"] if r.get("parent_accounting_group") == GROUP]
    expected_full = {PREFIX + p for p in expected_results}
    require({r["result_path"] for r in added} == expected_full, "New RTA result coverage differs")
    require(len(added) == len(expected_full), "Duplicated new RTA row")
    for row in added:
        raw = (REPO / row["result_path"]).read_bytes()
        require(row["parent_accounting_group"] == GROUP, "Incorrect accounting group")
        require(row["result_git_blob_sha"] == git_blob(raw), "New RTA Git blob mismatch")
        require(row["result_sha256"] == sha(raw), "New RTA SHA-256 mismatch")
        require(row["independent_market_trial_increment"] == 0 and row["independent_validation_evidence_increment"] == 0,
                "Calculation receipt added independent evidence")
        require(row["fdr_family"] is None and row["fdr_accounting_p_value"] is None and row["nominal_primary_p_value"] is None,
                "Calculation entered an FDR family")
    accounted = [r["result_path"] for r in manifest["trials"] if r.get("result_path")]
    accounted += manifest["source_feasibility_results"]
    actual = {p.relative_to(REPO).as_posix() for p in (REPO / "research").rglob("*result*.json")}
    require(len(accounted) == len(set(accounted)) and set(accounted) == actual, "Global result coverage mismatch")
    require(summary["explicit_trial_count"] == len(manifest["trials"]), "Stale trial count")
    require(summary["source_feasibility_result_artifact_count"] == len(manifest["source_feasibility_results"]), "Stale source count")
    require(summary["total_accounted_research_objects"] == len(manifest["trials"]) + len(manifest["source_feasibility_results"]), "Stale object count")
    return {"base_commit": baseline["base_commit"],
            "publication_baseline_check": "CHECKED" if publication_baseline else "NOT_REQUESTED",
            "existing_rows_preserved_in_order": old_count if publication_baseline else None,
            "source_feasibility_paths_preserved": baseline["existing_source_feasibility_count"] if publication_baseline else None,
            "source_feasibility_current_count": len(manifest["source_feasibility_results"]),
            "new_result_records": len(added), "manifest_trial_count": len(manifest["trials"]),
            "total_accounted_research_objects": summary["total_accounted_research_objects"],
            "repository_result_artifacts": len(actual),
            "frozen_registry_protocol_files_unchanged": len(baseline["frozen_registry_protocol_files"]) if publication_baseline else None,
            "fdr_and_existing_evidence_classifications_unchanged": True if publication_baseline else None,
            "new_git_blob_and_sha256_values_match": True,
            "independent_market_trials_added": 0, "independent_validation_evidence_added": 0,
            "scope": "The repository's separate RTA validator remains the canonical full summary/schema check."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--originals-root", type=Path,
                        help="Directory containing geberit, novonesis, cooling and customer-followup original payloads")
    parser.add_argument("--receipt", type=Path, help="Optional accounting-*.json receipt under this packet's reviews directory")
    parser.add_argument("--check-publication-baseline", action="store_true",
                        help="Check the dated prior RTA/FDR/registry snapshot for publication. Omit in future historical-packet CI.")
    args = parser.parse_args()
    require(sys.version_info[:3] == (3, 12, 14), "Pinned Python 3.12.14 is required")
    if args.originals_root:
        require(args.originals_root.is_dir(), "Originals root does not exist")
    expected = {d + "/" + r for d, _, r, _ in AUTHOR_RUNS}
    expected |= {d + "/review-results.json" for d, _, _, _ in REVIEW_RUNS}
    observed = {p.relative_to(PACKET).as_posix() for p in PACKET.rglob("*result*.json")}
    require(observed == expected, "Packet result inventory differs from explicit replay plan")
    archive = check_archival_receipts()
    sources = source_inventory(args.originals_root)
    accounting = accounting_checks(expected, args.check_publication_baseline)
    runs = []
    for row in AUTHOR_RUNS:
        result = replay_author(*row)
        runs.append(result)
        print(result["status"] + ": " + result["artifact"], file=sys.stderr, flush=True)
    for row in REVIEW_RUNS:
        result = replay_review(*row, args.originals_root)
        runs.append(result)
        print(result["status"] + ": " + result["artifact"], file=sys.stderr, flush=True)
    report = {"status": "PASS_WITH_EXPLICIT_REPRODUCTION_SCOPE", "python": sys.version.split()[0],
              "verifier_sha256": file_sha(Path(__file__)),
              "mode": "WITH_ACTUAL_ORIGINALS" if args.originals_root else "PORTABLE_ARITHMETIC_AND_DECLARATIONS",
              "artifact_count": len(runs), "status_counts": dict(sorted(Counter(r["status"] for r in runs).items())),
              "runs": runs, "archive_preservation": archive, "source_scope": sources,
              "accounting": accounting, "live_capital_allowed": False,
              "limitations": ["Arithmetic and declared byte identity do not validate customer economics, governance, assumptions or returns.",
                              "Default mode does not rehash original publisher payloads.",
                              "Default accounting checks this packet and current result coverage, permitting legitimate later RTA/FDR/registry changes. Dated preservation checks require --check-publication-baseline.",
                              "The historical failure receipt is preserved and its failure signature is reproduced, not converted into a successful valuation.",
                              "Reviewer paths are restored in temporary copies. No author, reviewer or archived bytes are modified."]}
    if args.receipt:
        target = args.receipt.resolve()
        require(target.parent == (PACKET / "reviews").resolve() and target.name.startswith("accounting-") and target.suffix == ".json",
                "Receipt must be accounting-*.json directly under packet/reviews")
        target.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("status", "python", "mode", "artifact_count", "status_counts", "source_scope", "accounting")},
                     indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
