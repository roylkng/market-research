"""Append this packet's dependent artifacts once, preserving the dated baseline.

Run only after the final execution map and every referenced result are frozen.
The ordinary RTA summary builder and coverage validator must run afterward.
"""
import hashlib
import json
from pathlib import Path

PACKET = Path(__file__).resolve().parents[1]
REPO = PACKET.parents[2]
PREFIX = PACKET.relative_to(REPO).as_posix() + "/"
GROUP = "INTEGRATED-DELIVERY-AND-CONVERGENCE-20261208"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())


def main():
    specification = json.loads((PACKET / "reviews/accounting-execution-map.json").read_text())
    assert specification["status"] == "FINAL_FROZEN", "Final packet inventory is not frozen"
    baseline = json.loads((PACKET / "reviews/accounting-baseline.json").read_text())
    path = REPO / "research/rta001-trials-v1.json"
    old_bytes = path.read_bytes()
    manifest = json.loads(old_bytes)
    assert sha(old_bytes) == baseline["old_manifest_byte_sha256"], "Baseline changed or packet already appended"
    assert len(manifest["trials"]) == baseline["existing_trial_count"]
    assert not any(row.get("parent_accounting_group") == GROUP for row in manifest["trials"])
    artifacts = specification["result_artifacts"]
    paths = {PREFIX + row["path"] for row in artifacts}
    assert len(paths) == len(artifacts)
    actual = {file.relative_to(REPO).as_posix() for file in PACKET.rglob("*result*.json") if file.is_file()}
    assert paths == actual, (sorted(paths - actual), sorted(actual - paths))
    new_rows = []
    for number, artifact in enumerate(artifacts, 1):
        assert (PACKET / artifact["source"]).is_file(), "Missing artifact narrative source"
        result_path = PREFIX + artifact["path"]
        raw = (REPO / result_path).read_bytes()
        payload = json.loads(raw)
        assert payload.get("live_capital_allowed") is not True
        assert sha(raw) == artifact["sha256"], artifact["path"]
        result_git_blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        note = (
            "Dependent calculation or preserved archival-copy accounting only. "
            "No realized return outcome, calibrated probability, independent market trial, "
            "independent validation evidence, alpha test or FDR membership. "
            "Numerical reproduction does not validate assumptions, customer economics, "
            "governance, legal conclusions or future returns. Existing records, protocols "
            "and capital authority are preserved. " + artifact["note"]
        )
        row = {
            "trial_id": GROUP + f"-{number:02d}-" + artifact["id_suffix"],
            "category": "SOLVER_STABILITY",
            "registration_mode": "CONTEMPORANEOUS_VALUATION_CALCULATION_ACCOUNTING",
            "accounted_on": "2026-12-08",
            "source": PREFIX + artifact["source"],
            "result_path": result_path,
            "result_state": artifact["result_state"],
            "reported_primary_supported": None,
            "primary_endpoint": "VALUATION_CALCULATION_REPRODUCTION_OR_ARCHIVAL_PRESERVATION_ONLY",
            "p_value_status": "NO_REALIZED_RETURN_OUTCOME",
            "nominal_primary_p_value": None,
            "fdr_accounting_p_value": None,
            "fdr_family": None,
            "scientifically_preregistered_before_outcomes": False,
            "return_outcomes_opened": False,
            "independent_market_trial_increment": 0,
            "independent_validation_evidence_increment": 0,
            "accounting_unit": "DEPENDENT_EXECUTED_RESULT_OR_EXACT_ARCHIVAL_COPY_ARTIFACT",
            "parent_accounting_group": GROUP,
            "artifact_relation": artifact["artifact_relation"],
            "new_numerical_execution_increment": artifact["new_numerical_execution_increment"],
            "result_git_blob_sha": result_git_blob,
            "result_sha256": sha(raw),
            "notes": note,
        }
        if artifact.get("lineage"):
            row["lineage"] = artifact["lineage"]
        new_rows.append(row)
    manifest["trials"].extend(new_rows)
    manifest["as_of_date"] = "2026-12-08"
    assert canonical(manifest["trials"][:baseline["existing_trial_count"]]) == baseline["existing_trial_prefix_canonical_sha256"]
    other = {key: value for key, value in manifest.items() if key not in ("trials", "as_of_date")}
    assert canonical(other) == baseline["existing_manifest_other_fields_canonical_sha256"]
    path.write_text(json.dumps(manifest, indent=2) + "\n")
    receipt = {
        "status": "APPENDED_DEPENDENT_RECORDS_ONLY",
        "base_commit": baseline["base_commit"],
        "previous_explicit_trial_count": baseline["existing_trial_count"],
        "new_dependent_artifact_records": len(new_rows),
        "new_numerical_execution_count_including_reviews": sum(row["new_numerical_execution_increment"] for row in new_rows),
        "new_explicit_trial_count": len(manifest["trials"]),
        "source_feasibility_count": len(manifest["source_feasibility_results"]),
        "independent_market_trial_increment": 0,
        "independent_validation_evidence_increment": 0,
        "previous_rows_preserved_in_order": True,
        "other_manifest_fields_preserved": True,
        "manifest_byte_sha256": sha(path.read_bytes()),
        "execution_map_sha256": sha((PACKET / "reviews/accounting-execution-map.json").read_bytes()),
    }
    (PACKET / "reviews/accounting-registration.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
