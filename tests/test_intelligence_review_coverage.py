"""Coverage must retain unseen rows and reject false source or clock joins."""
import copy
import hashlib
import json
from datetime import date

import pytest

from marketlab.company_change import canonical_hash
from marketlab.intelligence_review_coverage import SCHEMA, build_review_coverage

DAY = date(2026, 12, 14)


def put(repo, name, value):
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = value if isinstance(value, bytes) else json.dumps(value).encode()
    path.write_bytes(raw)
    return {"path": name, "sha256": hashlib.sha256(raw).hexdigest()}


def fixture(repo):
    rows = [
        {"seq_id": "1", "symbol": "ALPHA", "sm_isin": "INE000000001",
         "desc": "General Updates", "attchmntFile": "https://example.org/alpha.pdf",
         "exchdisstime": "14-Dec-2026 16:00:00", "voiceSummary": "untrusted claim"},
        {"seq_id": "2", "symbol": "BETA", "sm_isin": "INE000000002",
         "desc": "Clarification - Financial Results", "attchmntFile": None,
         "exchdisstime": "14-Dec-2026 16:01:00"},
        {"seq_id": "3", "symbol": "GAMMA", "sm_isin": "INE000000003",
         "desc": "Shareholders meeting", "attchmntFile": "https://example.org/gamma.pdf",
         "exchdisstime": "14-Dec-2026 16:02:00"},
    ]
    feed = put(repo, "sources/feed.json", rows)
    feed["receipt"] = put(repo, "sources/feed-acquisition.json", {
        "status": 200, "sha256": feed["sha256"],
        "bytes": (repo / feed["path"]).stat().st_size,
        "captured_at_utc": "2026-12-14T11:00:00Z"})
    original = put(repo, "sources/alpha.pdf", b"original alpha filing")
    original["captured_at_utc"] = "2026-12-14T11:01:00Z"
    original["receipt"] = put(repo, "sources/alpha-acquisition.json", {
        "status": 200, "requested_url": rows[0]["attchmntFile"],
        "sha256": original["sha256"], "bytes": (repo / original["path"]).stat().st_size,
        "captured_at_utc": original["captured_at_utc"]})
    review = put(repo, "research/integrated/case/review.json", {"finding": "bounded finding"})
    review["recorded_at_utc"] = "2026-12-14T11:02:00Z"
    item = {"seq_id": "1", "symbol": "ALPHA", "isin": "INE000000001",
            "url": rows[0]["attchmntFile"], "row_sha256": canonical_hash(rows[0]),
            "status": "ASSISTED_ORIGINAL_REVIEW", "reviewer": "source-reviewer",
            "original": original, "review": review, "research_effect": "retain watch",
            "next_observation": "Disclosed cash collection"}
    manifest = {"schema": SCHEMA, "recorded_at_utc": "2026-12-14T11:03:00Z",
                "feed": feed, "reviews": [item]}
    path = "research/integrated/case/event_review_manifest.json"
    put(repo, path, manifest)
    return path, manifest, rows


def test_generic_review_missing_original_and_routine_rows_keep_distinct_states(tmp_path):
    fixture(tmp_path)
    result = build_review_coverage(tmp_path, DAY)
    snapshot = result["snapshots"][0]
    assert snapshot["counts"]["received_rows"] == 3
    assert snapshot["counts"]["assisted_reviewed_rows"] == 1
    assert snapshot["counts"]["unreviewed_rows"] == 2
    assert snapshot["counts"]["original_url_missing"] == 1
    assert snapshot["counts"]["reviewed_generic_subject_rows"] == 1
    assert [r["state"] for r in snapshot["rows"]] == [
        "ASSISTED_ORIGINAL_REVIEW", "ORIGINAL_URL_MISSING", "UNREVIEWED_ORIGINAL_AVAILABLE"]
    assert snapshot["rows"][2]["metadata_family"] == "ROUTINE"
    assert "untrusted claim" not in json.dumps(result)
    assert result["semantic_accuracy_independently_verified"] is False
    assert result["upstream_acceptance_ledger_mutated"] is False


@pytest.mark.parametrize("change", ["identity", "url", "row", "source", "review", "clock"])
def test_bad_review_cannot_remove_row_from_backlog(tmp_path, change):
    path, manifest, _ = fixture(tmp_path)
    item = manifest["reviews"][0]
    if change == "identity":
        item["isin"] = "INE000000099"
    elif change == "url":
        item["url"] = "https://example.org/another.pdf"
    elif change == "row":
        item["row_sha256"] = "0" * 64
    elif change in {"source", "review"}:
        key = "original" if change == "source" else "review"
        (tmp_path / item[key]["path"]).write_bytes(b"changed bytes")
    else:
        item["review"]["recorded_at_utc"] = "2026-12-14T10:00:00Z"
    put(tmp_path, path, manifest)
    snapshot = build_review_coverage(tmp_path, DAY)["snapshots"][0]
    assert snapshot["counts"]["received_rows"] == 3
    assert snapshot["counts"]["assisted_reviewed_rows"] == 0
    assert snapshot["counts"]["unreviewed_rows"] == 3
    assert len(snapshot["review_errors"]) == 1


def test_future_manifest_not_visible_and_same_snapshot_not_double_counted(tmp_path):
    _, manifest, _ = fixture(tmp_path)
    assert build_review_coverage(tmp_path, date(2026, 12, 13))["snapshot_count"] == 0
    put(tmp_path, "research/integrated/copy/event_review_manifest.json", manifest)
    result = build_review_coverage(tmp_path, DAY)
    assert result["manifest_count"] == 2
    assert result["snapshot_count"] == 1
    assert result["snapshots"][0]["counts"]["review_records"] == 1
    assert result["snapshots"][0]["counts"]["received_rows"] == 3


def test_bad_manifest_and_conflicting_reviews_do_not_hide_other_evidence(tmp_path):
    _, manifest, _ = fixture(tmp_path)
    other = copy.deepcopy(manifest)
    other["reviews"][0]["review"] = put(
        tmp_path, "research/integrated/other/review.json", {"finding": "opposing reading"})
    other["reviews"][0]["review"]["recorded_at_utc"] = "2026-12-14T11:02:30Z"
    other["reviews"][0]["reviewer"] = "other-reviewer"
    other["reviews"][0]["research_effect"] = "Question earlier interpretation"
    put(tmp_path, "research/integrated/other/event_review_manifest.json", other)
    put(tmp_path, "research/integrated/broken/event_review_manifest.json", b"{broken")
    result = build_review_coverage(tmp_path, DAY)
    assert result["manifest_count"] == 3
    assert result["snapshots"][0]["counts"]["assisted_reviewed_rows"] == 1
    assert result["snapshots"][0]["counts"]["review_records"] == 2
    assert any(m["status"] == "REJECTED" for m in result["manifests"])
    assert {r["research_effect"] for r in result["snapshots"][0]["rows"][0]["reviews"]} == {
        "retain watch", "Question earlier interpretation"}


def test_feed_receipt_or_raw_payload_mismatch_prevents_false_coverage(tmp_path):
    path, manifest, rows = fixture(tmp_path)
    rows[0]["voiceSummary"] = "changed metadata"
    manifest["feed"].update(put(tmp_path, "sources/feed.json", rows))
    put(tmp_path, path, manifest)
    result = build_review_coverage(tmp_path, DAY)
    assert result["snapshot_count"] == 0
    assert result["manifests"][0]["status"] == "REJECTED"


def refresh_feed(repo, manifest, rows):
    manifest["feed"].update(put(repo, "sources/feed.json", rows))
    manifest["feed"]["receipt"] = put(repo, "sources/feed-acquisition.json", {
        "status": 200, "sha256": manifest["feed"]["sha256"],
        "bytes": (repo / manifest["feed"]["path"]).stat().st_size,
        "captured_at_utc": "2026-12-14T11:00:00Z"})


@pytest.mark.parametrize("reported_url", ["-", "", " ", "https://", "not-a-url"])
def test_exchange_attachment_markers_remain_unresolved(tmp_path, reported_url):
    path, manifest, rows = fixture(tmp_path)
    rows[0]["attchmntFile"] = reported_url
    item = manifest["reviews"][0]
    item["url"] = reported_url
    item["row_sha256"] = canonical_hash(rows[0])
    refresh_feed(tmp_path, manifest, rows)
    put(tmp_path, path, manifest)
    snapshot = build_review_coverage(tmp_path, DAY)["snapshots"][0]
    assert snapshot["counts"]["received_rows"] == 3
    assert snapshot["counts"]["original_url_missing"] == 2
    assert snapshot["counts"]["assisted_reviewed_rows"] == 0
    assert len(snapshot["review_errors"]) == 1
    assert snapshot["rows"][0]["source_url"] is None
    assert snapshot["rows"][0]["reported_attachment_value"] == reported_url


@pytest.mark.parametrize("fault", ["receipt_url", "receipt_clock", "empty_review",
                                    "blank_url", "null_sequence", "future_publication"])
def test_review_requires_actual_receipt_and_coherent_source_identity(tmp_path, fault):
    path, manifest, rows = fixture(tmp_path)
    item = manifest["reviews"][0]
    acquisition = json.loads((tmp_path / item["original"]["receipt"]["path"]).read_text())
    if fault == "receipt_url":
        acquisition["requested_url"] = "https://example.org/other.pdf"
    elif fault == "receipt_clock":
        acquisition["captured_at_utc"] = "2026-12-14T11:00:59Z"
    elif fault == "empty_review":
        item["review"].update(put(tmp_path, item["review"]["path"], b""))
    elif fault == "blank_url":
        rows[0]["attchmntFile"] = item["url"] = acquisition["requested_url"] = " "
    elif fault == "null_sequence":
        rows[0]["seq_id"] = None
        item["seq_id"] = "None"
    else:
        rows[0]["exchdisstime"] = "14-Dec-2026 17:00:00"
        item["original"]["captured_at_utc"] = acquisition["captured_at_utc"] = "2026-12-14T11:31:00Z"
        item["review"]["recorded_at_utc"] = "2026-12-14T11:32:00Z"
        manifest["recorded_at_utc"] = "2026-12-14T11:33:00Z"
    item["original"]["receipt"] = put(tmp_path, "sources/alpha-acquisition.json", acquisition)
    item["row_sha256"] = canonical_hash(rows[0])
    refresh_feed(tmp_path, manifest, rows)
    put(tmp_path, path, manifest)
    snapshot = build_review_coverage(tmp_path, DAY)["snapshots"][0]
    assert snapshot["counts"]["received_rows"] == 3
    assert snapshot["counts"]["assisted_reviewed_rows"] == 0
    assert len(snapshot["review_errors"]) == 1


@pytest.mark.parametrize("fault", ["nonfinite", "invalid_symbol", "invalid_reviews"])
def test_malformed_input_cannot_abort_independent_status_projection(tmp_path, fault):
    path, manifest, rows = fixture(tmp_path)
    if fault == "nonfinite":
        rows[2]["value"] = float("nan")
    elif fault == "invalid_symbol":
        rows[2]["symbol"] = ["GAMMA"]
    else:
        manifest["reviews"] = None
    refresh_feed(tmp_path, manifest, rows)
    put(tmp_path, path, manifest)
    result = build_review_coverage(tmp_path, DAY)
    if fault == "nonfinite":
        assert result["manifests"][0]["status"] == "REJECTED"
        assert result["manifests"][0]["received_rows"] == 3
    else:
        assert result["snapshots"][0]["counts"]["received_rows"] == 3
        if fault == "invalid_symbol":
            assert result["snapshots"][0]["rows"][2]["invalid_scalar_metadata_fields"] == ["symbol"]
        else:
            assert result["snapshots"][0]["counts"]["unreviewed_rows"] == 3


def test_repeated_capture_and_mirrored_files_preserve_one_row_denominator(tmp_path):
    _, manifest, _ = fixture(tmp_path)
    mirror = copy.deepcopy(manifest)
    item = mirror["reviews"][0]
    for key in ("original", "review"):
        raw = (tmp_path / item[key]["path"]).read_bytes()
        item[key].update(put(tmp_path, "mirrored/" + key, raw))
    put(tmp_path, "research/integrated/mirror/event_review_manifest.json", mirror)
    recaptured = copy.deepcopy(manifest)
    recaptured["feed"]["receipt"] = put(tmp_path, "sources/recapture.json", {
        "status": 200, "sha256": manifest["feed"]["sha256"],
        "bytes": (tmp_path / manifest["feed"]["path"]).stat().st_size,
        "captured_at_utc": "2026-12-14T11:04:00Z"})
    recaptured["recorded_at_utc"] = "2026-12-14T11:05:00Z"
    recaptured["reviews"] = []
    put(tmp_path, "research/integrated/recapture/event_review_manifest.json", recaptured)
    result = build_review_coverage(tmp_path, DAY)
    assert all(item["status"] == "LOADED" for item in result["manifests"])
    assert result["snapshot_count"] == 1
    snapshot = result["snapshots"][0]
    assert snapshot["counts"]["received_rows"] == 3
    assert snapshot["counts"]["review_records"] == 1
    assert len(snapshot["capture_occurrences"]) == 2
    assert snapshot["duplicate_review_attestations"] == 1


def later_response(repo, rows, *, captured="2026-12-14T11:10:00Z",
                   recorded="2026-12-14T11:11:00Z", name="later"):
    feed = put(repo, f"sources/{name}.json", rows)
    feed["receipt"] = put(repo, f"sources/{name}-acquisition.json", {
        "status": 200, "sha256": feed["sha256"],
        "bytes": (repo / feed["path"]).stat().st_size,
        "captured_at_utc": captured})
    manifest = {"schema": SCHEMA, "recorded_at_utc": recorded,
                "feed": feed, "reviews": []}
    path = f"research/integrated/{name}/event_review_manifest.json"
    put(repo, path, manifest)
    return path, manifest


def test_latest_response_matches_existing_review_without_rewriting_history(tmp_path):
    _, manifest, rows = fixture(tmp_path)
    later_response(tmp_path, rows + [{**rows[2], "seq_id": "4", "symbol": "DELTA"}])
    result = build_review_coverage(tmp_path, DAY)
    assert sorted(s["counts"]["assisted_reviewed_rows"] for s in result["snapshots"]) == [0, 1]
    latest = result["latest_response_lineage"]
    assert latest["counts"] == {
        "received_rows": 4, "directly_reviewed_rows": 0,
        "additional_rows_matched_to_earlier_response_reviews": 1,
        "rows_with_source_bound_review": 1, "unreviewed_rows": 3,
        "unreviewed_original_url_present": 2, "original_url_missing": 1,
        "ambiguous_rows": 0}
    link = latest["rows"][0]["matched_earlier_response_review_links"][0]
    assert link["review_recorded_at_utc"] == "2026-12-14T11:02:00+00:00"
    assert link["review_sha256"] == manifest["reviews"][0]["review"]["sha256"]
    assert link["review_predates_latest_capture"] is True
    assert latest["review_clocks_rewritten"] is False


@pytest.mark.parametrize("change", ["url", "metadata", "identity", "duplicate_sequence"])
def test_latest_response_revision_or_ambiguity_cannot_inherit_review(tmp_path, change):
    _, _, rows = fixture(tmp_path)
    later = copy.deepcopy(rows)
    if change == "url":
        later[0]["attchmntFile"] = "https://example.org/replacement.pdf"
    elif change == "metadata":
        later[0]["voiceSummary"] = "new exchange-generated summary"
    elif change == "identity":
        later[0]["sm_isin"] = "INE000000099"
    else:
        later.append({**later[0], "desc": "Another description with the same sequence"})
    later_response(tmp_path, later)
    latest = build_review_coverage(tmp_path, DAY)["latest_response_lineage"]
    assert latest["counts"]["rows_with_source_bound_review"] == 0
    assert latest["counts"]["unreviewed_rows"] == len(later)
    assert latest["rows"][0]["matched_earlier_response_review_links"] == []


def test_rejected_source_review_and_future_response_cannot_create_lineage(tmp_path):
    _, manifest, rows = fixture(tmp_path)
    (tmp_path / manifest["reviews"][0]["original"]["path"]).write_bytes(b"tampered")
    later_response(tmp_path, rows + [{**rows[2], "seq_id": "4"}])
    later_response(tmp_path, rows + [{**rows[2], "seq_id": "5"}], name="future",
                   captured="2026-12-15T11:10:00Z", recorded="2026-12-15T11:11:00Z")
    result = build_review_coverage(tmp_path, DAY)
    assert result["snapshot_count"] == 2
    assert result["latest_response_lineage"]["counts"]["rows_with_source_bound_review"] == 0
    assert result["latest_response_lineage"]["counts"]["received_rows"] == 4


def test_identical_latest_capture_times_do_not_silently_choose_a_response(tmp_path):
    _, _, rows = fixture(tmp_path)
    later_response(tmp_path, rows + [{**rows[2], "seq_id": "4"}])
    later_response(tmp_path, rows + [{**rows[2], "seq_id": "5"}], name="tied")
    latest = build_review_coverage(tmp_path, DAY)["latest_response_lineage"]
    assert latest["status"] == "AMBIGUOUS_LATEST_CAPTURE"
    assert len(latest["candidate_feed_sha256s"]) == 2
    assert latest["rows"] == []


def test_direct_and_matched_review_cover_one_latest_row(tmp_path):
    _, original, rows = fixture(tmp_path)
    path, latest = later_response(tmp_path, rows + [{**rows[2], "seq_id": "4"}],
                                  recorded="2026-12-14T11:13:00Z")
    item = copy.deepcopy(original["reviews"][0])
    item["review"].update(put(tmp_path, "research/integrated/later/recheck.json",
                              {"finding": "Re-read original and retained the earlier interpretation"}))
    item["review"]["recorded_at_utc"] = "2026-12-14T11:12:00Z"
    latest["reviews"] = [item]
    put(tmp_path, path, latest)
    result = build_review_coverage(tmp_path, DAY)["latest_response_lineage"]
    assert result["counts"]["directly_reviewed_rows"] == 1
    assert result["counts"]["additional_rows_matched_to_earlier_response_reviews"] == 0
    assert result["counts"]["rows_with_source_bound_review"] == 1
    assert len(result["rows"][0]["matched_earlier_response_review_links"]) == 1
