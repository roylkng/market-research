#!/usr/bin/env python3
"""Replay dated packet arithmetic without changing author or review artifacts.

Requires CPython 3.12.14 and only the standard library. Portable mode verifies
declared hashes, archival lineage, numerical outputs and current RTA coverage.
It does not claim possession of original publisher payloads. --originals-root
additionally rehashes the explicitly declared, untracked original files.
--check-publication-baseline verifies the dated RTA and frozen-protocol snapshot.
Omit that switch in future CI after legitimate later research changes.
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
PREFIX = PACKET.relative_to(REPO).as_posix() + "/"
GROUP = "INTEGRATED-DELIVERY-AND-CONVERGENCE-20261208"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def canonical(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False).encode())


def child(root, relative):
    path = root / relative
    require(path.resolve().is_relative_to(root.resolve()), "Path escapes declared root: " + relative)
    return path


def file_check(path, declaration):
    raw = path.read_bytes()
    require(sha(raw) == declaration["sha256"], "SHA-256 differs: " + str(path))
    if "bytes" in declaration:
        require(len(raw) == declaration["bytes"], "Length differs: " + str(path))


def compare_output(expected, actual, runtime_metadata_only=False):
    require(actual.is_file(), "Generated output missing: " + str(actual))
    old, new = expected.read_bytes(), actual.read_bytes()
    if old == new:
        return {"status": "BYTE_IDENTICAL", "sha256": sha(new), "bytes": len(new)}
    if runtime_metadata_only:
        before, after = json.loads(old), json.loads(new)
        old_runtime, new_runtime = before.pop("runtime"), after.pop("runtime")
        require(str(old_runtime).startswith("3.12.14") and str(new_runtime).startswith("3.12.14"),
                "Runtime normalization is limited to exact CPython 3.12.14 build metadata")
        require(before == after, "Numerical/content difference beyond runtime build metadata: " + str(expected))
        return {"status": "IDENTICAL_JSON_VALUES_EXCEPT_RUNTIME_BUILD_METADATA",
                "preserved_sha256": sha(old), "replayed_sha256": sha(new),
                "preserved_runtime": old_runtime, "replayed_runtime": new_runtime,
                "scope": "Every other JSON value is identical. Byte identity is not claimed."}
    raise RuntimeError("Replay differs from preserved bytes: " + str(expected))


def preservation_checks(specification):
    for record in specification["pinned_files"]:
        file_check(child(PACKET, record["path"]), record)
    archive_count = 0
    for archive in specification["archival_relations"]:
        archived = child(PACKET, archive["path"])
        source_root = REPO if archive["source_root"] == "repository" else PACKET
        source = child(source_root, archive["source_path"])
        require(archived.read_bytes() == source.read_bytes(), "Archival copy changed: " + archive["path"])
        archive_count += 1
    return {"pinned_files_checked": len(specification["pinned_files"]),
            "exact_archival_copy_relations_checked": archive_count,
            "archival_copy_is_new_numerical_execution": False}


def replay(run):
    with tempfile.TemporaryDirectory(prefix="dec8-packet-") as temporary:
        temporary = Path(temporary)
        stage = temporary / "packet"
        shutil.copytree(PACKET, stage)
        output = temporary / "generated"
        output.mkdir()
        substitutions = {"python": sys.executable, "stage": str(stage),
                         "output": str(output), "temporary": str(temporary)}
        command = [part.format(**substitutions) for part in run["command"]]
        for relative in run.get("remove_before_replay", []):
            target = child(stage, relative)
            if target.exists():
                require(target.is_file(), "Replay clean target is not a file")
                target.unlink()
        process = subprocess.run(command, cwd=stage, capture_output=True, text=True, timeout=55)
        require(process.returncode == run.get("expected_exit_code", 0),
                "Replay exit differs: " + run["id"] + "\n" + process.stderr[-3000:])
        if run.get("expected_failure_signature"):
            require(run["expected_failure_signature"] in process.stderr,
                    "Expected failure signature absent: " + run["id"])
            for path in run.get("must_not_exist", []):
                require(not Path(path.format(**substitutions)).exists(), "Failed execution produced numeric output")
        outputs = {}
        for declaration in run["outputs"]:
            expected = child(PACKET, declaration["preserved"])
            actual = Path(declaration["generated"].format(**substitutions))
            require(actual.resolve().is_relative_to(temporary.resolve()), "Replay output escaped temporary copy")
            outputs[declaration["preserved"]] = compare_output(
                expected, actual, declaration.get("allow_runtime_build_metadata_only", False))
        return {"execution_id": run["id"], "status": "REPRODUCED", "outputs": outputs,
                "scope": run["scope"], "independent_market_trial_increment": 0,
                "independent_validation_evidence_increment": 0}


def original_checks(specification, originals_root):
    originals = specification.get("original_payloads", [])
    identities = [row["path"] for row in originals]
    require(len(identities) == len(set(identities)), "Duplicate original-payload path declaration")
    for row in originals:
        require(len(row["sha256"]) == 64 and row["bytes"] > 0, "Invalid source byte declaration")
        require(child(PACKET, row["source_declaration"]).is_file(), "Source custody declaration is missing")
        if originals_root is not None:
            file_check(child(originals_root, row["path"]), row)
    return {"declared_original_payload_files": len(originals),
            "declared_original_payload_bytes": sum(row["bytes"] for row in originals),
            "distinct_payload_sha256_count": len({row["sha256"] for row in originals}),
            "duplicate_content_file_copies": len(originals) - len({row["sha256"] for row in originals}),
            "originals_storage": "Session originals are outside Git. Publication contains custody declarations, not these payloads.",
            "actual_original_bytes_rehashed": originals_root is not None,
            "status": "ACTUAL_DECLARED_PAYLOAD_BYTES_REHASHED" if originals_root else "DECLARATIONS_ONLY_NO_ORIGINAL_BYTES_REHASHED",
            "scope": "File count and byte identity do not establish independent corroboration, investment validity or complete issuer coverage."}


def accounting_checks(specification, publication_baseline):
    manifest = load(REPO / "research/rta001-trials-v1.json")
    summary = load(REPO / "research/rta001-summary-v1.json")
    baseline = load(PACKET / "reviews/accounting-baseline.json")
    old_count = baseline["existing_trial_count"]
    if publication_baseline:
        require(canonical(manifest["trials"][:old_count]) == baseline["existing_trial_prefix_canonical_sha256"],
                "Prior RTA trial values/order changed")
        require(canonical(manifest["source_feasibility_results"]) == baseline["existing_source_feasibility_canonical_sha256"],
                "Source-feasibility accounting changed")
        other = {k: v for k, v in manifest.items() if k not in ("trials", "as_of_date")}
        require(canonical(other) == baseline["existing_manifest_other_fields_canonical_sha256"],
                "Other prior RTA fields changed")
        require(canonical(summary["fdr_families"]) == baseline["existing_summary_fdr_canonical_sha256"],
                "FDR family results changed")
        for field, key in (("nominal_primary_supported_trials", "existing_summary_nominal_supported"),
                           ("primary_unsupported_trials", "existing_summary_primary_unsupported"),
                           ("governance_conclusion", "existing_summary_governance_conclusion")):
            require(summary[field] == baseline[key], "Prior evidence classification changed: " + field)
        for record in baseline["frozen_registry_protocol_files"]:
            raw = (REPO / record["path"]).read_bytes()
            require(sha(raw) == record["sha256"] and blob(raw) == record["git_blob_sha"],
                    "Frozen registry/protocol file changed: " + record["path"])
    expected = {PREFIX + row["path"] for row in specification["result_artifacts"]}
    packet_actual = {path.relative_to(REPO).as_posix() for path in PACKET.rglob("*result*.json") if path.is_file()}
    require(expected == packet_actual, "Packet result inventory is incomplete or stale")
    added = [row for row in manifest["trials"] if row.get("parent_accounting_group") == GROUP]
    require({row["result_path"] for row in added} == expected and len(added) == len(expected),
            "Packet RTA paths are missing, duplicated or stale")
    for row in added:
        raw = (REPO / row["result_path"]).read_bytes()
        require(sha(raw) == row["result_sha256"] and blob(raw) == row["result_git_blob_sha"],
                "RTA result hash differs: " + row["result_path"])
        require(row["independent_market_trial_increment"] == 0 and row["independent_validation_evidence_increment"] == 0,
                "Dependent calculation was promoted to independent evidence")
        require(all(row[key] is None for key in ("fdr_family", "fdr_accounting_p_value", "nominal_primary_p_value")),
                "Dependent calculation entered multiplicity evidence")
    accounted = [row["result_path"] for row in manifest["trials"] if row.get("result_path")]
    accounted += manifest["source_feasibility_results"]
    actual = {path.relative_to(REPO).as_posix() for path in (REPO / "research").rglob("*result*.json") if path.is_file()}
    require(len(accounted) == len(set(accounted)) and set(accounted) == actual, "Global RTA result coverage differs")
    require(summary["explicit_trial_count"] == len(manifest["trials"]), "Stale explicit trial count")
    require(summary["source_feasibility_result_artifact_count"] == len(manifest["source_feasibility_results"]), "Stale source count")
    require(summary["total_accounted_research_objects"] == len(manifest["trials"]) + len(manifest["source_feasibility_results"]),
            "Stale total research-object count")
    return {"new_dependent_result_records": len(added), "explicit_trial_count": len(manifest["trials"]),
            "total_accounted_objects": summary["total_accounted_research_objects"],
            "source_feasibility_count": len(manifest["source_feasibility_results"]),
            "strict_publication_baseline_checked": publication_baseline,
            "prior_rows_preserved_in_order": old_count if publication_baseline else None,
            "frozen_registry_protocol_files_checked": len(baseline["frozen_registry_protocol_files"]) if publication_baseline else None,
            "independent_market_trials_added": 0, "independent_validation_evidence_added": 0,
            "scope": "The separate repository RTA validator remains the authoritative full schema/summary check."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--originals-root", type=Path)
    parser.add_argument("--check-publication-baseline", action="store_true")
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    require(sys.version_info[:3] == (3, 12, 14), "Exact CPython 3.12.14 required")
    specification = load(PACKET / "reviews/accounting-execution-map.json")
    require(specification["status"] == "FINAL_FROZEN", "Final packet inventory is not frozen")
    preserved = preservation_checks(specification)
    originals = original_checks(specification, args.originals_root)
    runs = []
    for declaration in specification["runs"]:
        result = replay(declaration)
        runs.append(result)
        print("REPRODUCED: " + declaration["id"], file=sys.stderr, flush=True)
    accounting = accounting_checks(specification, args.check_publication_baseline)
    report = {"status": "PASS_WITH_EXPLICIT_SCOPE", "python": sys.version.split()[0],
              "verifier_sha256": sha(Path(__file__).read_bytes()),
              "execution_map_sha256": sha((PACKET / "reviews/accounting-execution-map.json").read_bytes()),
              "replay_count": len(runs), "runs": runs, "preservation": preserved,
              "originals": originals, "accounting": accounting, "live_capital_allowed": False,
              "limitations": ["Numerical reproduction does not validate operating assumptions, legal conclusions or investor returns.",
                              "Archived copies count as dependent accounting artifacts, not new market trials or additional executions.",
                              "Portable mode does not rehash publisher originals. Those payloads remain outside Git.",
                              "Default checks permit future legitimate RTA additions. Dated preservation uses the explicit strict-baseline switch."]}
    if args.receipt:
        target = args.receipt.resolve()
        require(target.parent == (PACKET / "reviews").resolve() and target.name.startswith("accounting-") and target.suffix == ".json",
                "Receipt must be accounting-*.json immediately under packet/reviews")
        target.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "python", "replay_count", "preservation", "originals", "accounting")},
                     indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
