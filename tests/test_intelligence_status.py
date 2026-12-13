"""Semantic checks for the bounded, read-only intelligence status join."""
import base64
import csv
import hashlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from datetime import date
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/build_intelligence_status.py"
spec = importlib.util.spec_from_file_location("intelligence_status", SCRIPT)
status = importlib.util.module_from_spec(spec)
spec.loader.exec_module(status)
AS_OF = date(2026, 12, 13)


def put(root, relative, value):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))
    return path


def test_failed_desk_does_not_stop_other_lanes_or_make_unknown_counts_zero(tmp_path):
    repo, exports = tmp_path / "repo", tmp_path / "exports"
    put(repo, status.PATHS["health"], {"as_of_date": "2026-12-13", "components": {"T004": {"state": "ACTIVE"}}})
    put(repo, status.PATHS["fund"], {"open_positions": {}, "closed_positions": [], "last_session_date": "2026-12-11"})
    source = put(exports, "latest.json", {"recorded_at": "2026-11-26T23:22:08+00:00", "unreviewed": 754,
                                           "active_period_records": 754, "news_reader_status": "FAILED"})
    before = source.read_bytes()
    board = status.build(repo, exports, AS_OF)
    assert board["cc001"]["freshness"]["source_date_ist"] == "2026-11-27"
    assert board["cc001"]["freshness"]["age_calendar_days"] == 16
    assert board["cc001"]["freshness"]["status"] == "STALE"
    assert board["cc001"]["unreviewed_period_records"] == 754
    assert board["prospective_health"]["components"]["T004"]["state"] == "ACTIVE"
    assert board["pf001_validation"]["open_position_count"] == 0
    assert board["cc001"]["headroom_bytes"] is None
    assert board["forecasts"]["fixed_baseline_count"] is None
    assert source.read_bytes() == before
    receipt = next(s for s in board["sources"] if s["path"] == str(source))
    assert receipt["sha256"] == hashlib.sha256(before).hexdigest()
    assert receipt["plane"] == "EXTERNAL_CC001_STATE_EXPORT"


def test_malformed_sources_are_retained_and_do_not_hide_independent_lanes(tmp_path):
    repo, exports = tmp_path / "repo", tmp_path / "exports"
    health = put(repo, status.PATHS["health"], {"as_of_date": "2026-12-13", "components": {"T004": {"state": "ACTIVE"}}})
    identity = {"symbol": "A", "isin": "ISIN_A", "scope": "CONSOLIDATED", "target": "PAT", "target_period_end": "2026-12-31"}
    put(repo, status.PATHS["scale"], {"predictions": [identity], "assisted": []})
    put(repo, status.INTEGRATED + "valid/decision.json", {"symbol": "A", "decision_date": "2026-12-10", "disposition": "WATCH"})
    broken = put(repo, status.INTEGRATED + "broken/decision.json", {})
    broken.write_bytes(b'{"symbol":')
    manifest = tmp_path / "bad_manifest.json"
    manifest.write_bytes(b'{"entries":')
    board = status.build(repo, exports, AS_OF, supplemental_forecasts=manifest)
    assert board["prospective_health"]["components"]["T004"]["state"] == "ACTIVE"
    assert board["forecasts"]["fixed_baseline_count"] == 1
    assert board["forecasts"]["dated_supplement_manifest"]["status"] == "REJECTED"
    assert board["cases"]["counts"]["named_files_enumerated"] == 2
    assert board["cases"]["counts"]["fully_parsed_files"] == 1
    assert board["cases"]["counts"]["unparsed_files"] == 1
    receipt = next(r for r in board["sources"] if r["path"] == str(broken))
    assert receipt["status"] == "INVALID_JSON_OR_SCHEMA"
    assert base64.b64decode(receipt["source_bytes_base64"]) == broken.read_bytes()
    health.write_text("[]")
    independent = status.build(repo, exports, AS_OF)
    assert independent["prospective_health"]["components"] is None
    assert independent["forecasts"]["fixed_baseline_count"] == 1
    assert len(independent["cases"]["records"]) == 1


def test_fresh_export_does_not_refresh_old_or_unknown_source_evidence(tmp_path):
    repo, exports = tmp_path / "repo", tmp_path / "exports"
    latest = {"recorded_at": "2026-12-13T10:00:00+00:00", "intake_step_outcome": "failure",
              "last_capture_at": "2026-12-12T09:00:00+00:00",
              "last_financial_source_capture_at": "2026-11-26T23:22:08+00:00",
              "last_financial_extraction_at": "2026-12-13T09:30:00+00:00", "capture_count": 951}
    put(exports, "latest.json", latest)
    put(exports, "news-inbox.json", {"bytes_acquired": 0, "failures": [{"reason": "HTTP 403"}]})
    cc = status.build(repo, exports, AS_OF)["cc001"]
    assert cc["freshness"]["status"] == "WITHIN_ONE_CALENDAR_DAY"
    assert cc["freshness"]["basis"] == "STATE_EXPORT_CLOCK_ONLY"
    assert cc["freshness"]["establishes_fresh_acquisition"] is False
    assert cc["evidence_freshness"]["last_financial_source_capture"]["status"] == "STALE"
    assert cc["evidence_freshness"]["last_financial_extraction"]["status"] == "WITHIN_ONE_CALENDAR_DAY"
    assert cc["capture_count"] == 951 and cc["intake_step_outcome"] == "failure"
    assert cc["news_bytes_acquired"] == 0 and len(cc["news_failures"]) == 1
    put(exports, "latest.json", {"recorded_at": latest["recorded_at"]})
    old = status.build(repo, exports, AS_OF)["cc001"]
    assert old["evidence_freshness"]["last_capture"]["status"] == "UNKNOWN"
    assert old["evidence_freshness"]["last_financial_source_capture"]["status"] == "UNKNOWN"
    assert old["capture_count"] is None


def test_assisted_arms_do_not_silently_expand_the_fixed_cohort_or_merge_targets():
    a = {"symbol": "A", "isin": "ISIN_A", "scope": "CONSOLIDATED", "target": "OWNER_PAT"}
    b = {"symbol": "B", "isin": "ISIN_B", "scope": "STANDALONE", "target": "PAT"}
    outside = {**a, "isin": "ISIN_C", "symbol": "C"}
    scale = {"target_period_end": "2026-12-31", "predictions": [a, b], "assisted": [a, outside], "actuals": []}
    supplement = {"target_period_end": "2026-12-31", "research_date_ist": "2026-11-28",
                  "evidence_cutoff_utc": "2026-11-27T19:53:02Z", "cases": [
                      {**a, "target": "GROUP_PAT", "forecast_created_at_utc": "2026-11-28T10:00:00Z"}], "actuals": []}
    result = status.forecast_summary(scale, supplement, {"source_cutoff": "Literal pilot cutoff"}, AS_OF)
    assert result["fixed_baseline_count"] == 2
    assert [r["in_fixed_baseline"] for r in result["members"]] == [True, True, True, False, False]
    assert scale["predictions"] == [a, b]
    assert result["members"][-1]["forecast_created_at_utc"] == "2026-11-28T10:00:00Z"
    assert result["members"][-1]["source_cutoff"] is None
    assert result["registers"]["supplement"]["evidence_cutoff_utc"] == "2026-11-27T19:53:02Z"
    assert result["registers"]["supplement"]["research_date_ist"] == "2026-11-28"
    assert result["registers"]["pilot"]["source_cutoff"] == "Literal pilot cutoff"


def test_v2_storage_headroom_does_not_treat_restored_originals_as_active_metadata():
    mib = 1024 * 1024
    result = status.checkpoint_budgets({"format": "CC001-PILOT-STATE-v2",
        "expanded_bytes": 400 * mib, "active_expanded_bytes": 20 * mib,
        "active_limit_bytes": 128 * mib, "storage_compressed_bytes": 50 * mib,
        "compressed_limit_bytes": 80 * mib, "source_expanded_bytes": 380 * mib})
    assert result["headroom_bytes"] is None
    assert result["active_headroom_bytes"] == 108 * mib
    assert result["compressed_headroom_bytes"] == 30 * mib
    assert result["admission_status"].startswith("NOT_EVALUATED")
    assert status.checkpoint_budgets({"expanded_bytes": 120 * mib})["headroom_bytes"] == 8 * mib


def test_unmatured_pat_and_overdue_entry_are_different_failures():
    doc = {"research_date": "2026-11-27", "future_comparison": {
        "entry": "First official regular NSE session strictly after 2026-11-27, use verified final close.",
        "entry_marks": None, "outcomes": None, "horizons_sessions": [63, 252]}}
    attribution = {"nav_history": [{"session_date": "2026-11-26"}, {"session_date": "2026-11-30"}]}
    forward = status.forward_status(doc, attribution, AS_OF)
    assert forward["status"] == "ENTRY_CAPTURE_OVERDUE_IN_CHECKED_REGISTER"
    assert forward["first_post_boundary_session_in_retained_pf001"] == "2026-11-30"
    assert forward["outcomes"] is None
    assert status.target_state("2026-12-31", [], AS_OF) == "TARGET_PERIOD_NOT_ENDED"
    assert status.target_state("2026-09-30", None, AS_OF) == "ACTUALS_STATE_NOT_RECORDED"
    doc["future_comparison"]["entry"] = "Wait for a later approval."
    assert not status.forward_status(doc, attribution, AS_OF)["entry_rule_recognized"]
    assert status.forward_status(doc, attribution, AS_OF)["first_post_boundary_session_in_retained_pf001"] is None


def test_abstentions_and_repeated_identities_cannot_inflate_issued_coverage():
    a = {"symbol": "A", "isin": "ISIN_A", "scope": "CONSOLIDATED", "target": "OWNER_PAT"}
    b = {**a, "symbol": "B", "isin": "ISIN_B"}
    scale = {"target_period_end": "2026-12-31", "predictions": [a, a, b],
             "assisted": [{**a, "forecasts": {"assisted_driver": 12.0}}]}
    supplement = {"target_period_end": "2026-12-31", "cases": [
        {**a, "status": "FORECAST", "source_valid": True, "forecast_pat_cr": 13.0},
        {**b, "status": "ABSTAIN", "source_valid": False, "forecast_pat_cr": 5.0}]}
    result = status.forecast_summary(scale, supplement, {}, AS_OF)
    assert result["fixed_baseline_count"] == 3
    assert result["unique_fixed_baseline_identities"] == 2
    assert result["repeated_baseline_identity_rows"] == 1
    assert result["unique_issued_assisted_in_fixed_cohort"] == 1
    assert result["repeated_assisted_identity_rows"] == 1
    assert result["assisted_attempted_rows"] == 3
    assert result["members"][-1]["recorded_status"] == "ABSTAIN"
    assert result["members"][-1]["issued_numeric_assisted_record"] is False


def test_same_day_decisions_and_external_episode_blanks_remain_distinct(tmp_path):
    repo = tmp_path / "repo"
    first = {"symbol": "A", "isin": "ISIN_A", "decision_date": "2026-12-10", "disposition": "WATCH"}
    put(repo, status.INTEGRATED + "a/decision.json", first)
    put(repo, status.INTEGRATED + "b/decision.json", {**first, "disposition": "WAIT_FOR_FUNDING"})
    unparsed = status.INTEGRATED + "c/decision_register.json"
    put(repo, unparsed, {"nested_cases": [first]})
    follow = tmp_path / "follow.csv"
    follow.write_text("id,symbol,raw_price_change_pct,status\na,A,,MISSING\nb,A,0,RAW_REFERENCE\n")
    board = status.build(repo, tmp_path / "exports", AS_OF, follow)
    assert len(board["cases"]["records"]) == 2
    assert unparsed in board["cases"]["unparsed_paths"]
    assert all(r["review_due"] is None for r in board["cases"]["records"])
    external = board["external_followthrough"]
    assert external["episode_count"] == 2
    assert external["episodes"][0]["raw_price_change_pct"] is None
    assert external["episodes"][1]["raw_price_change_pct"] == "0"
    assert external["classification"] == "EXTERNAL_REPORTED_NOT_ORIGINAL_SOURCE_VERIFIED"
    assert board["point_in_time_reconstruction"] is False


def test_reviewed_company_register_and_foreign_security_keep_lossless_provenance(tmp_path):
    repo = tmp_path / "repo"
    register = {"as_of": "2026-11-30", "price_date": "2026-11-27", "probabilities": None,
                "companies": [{"symbol": "A", "disposition": "WAIT", "decisive_check": "Paid renewal",
                               "paths": {"working": {"return": 0.1, "unknown": None}}}],
                "secondary_peers": [{"symbol": "B", "status": "COMPARATOR_ONLY"}]}
    first = put(repo, status.INTEGRATED + "cohort-and-franchise-underwriting-2026-11-30/decision_register.json", register)
    questions = [{"question": "Paid customer savings?", "next_evidence": ["Contract", "Renewal"]}]
    foreign = {"as_of": "2026-12-03", "information_cutoff": "2026-12-02",
               "security": {"ticker": "RAA", "isin": "DE0007010803", "currency": "EUR"},
               "decision": "WAIT_FOR_PRICE_OR_EVIDENCE", "decisive_unknowns": questions,
               "reference_price": {"date": "2026-12-02", "price": 630.5}, "probabilities_assigned": None}
    put(repo, status.INTEGRATED + "funded-needs-and-exploration-2026-12-03/rational/decision.json", foreign)
    put(repo, status.INTEGRATED + "unrelated.json", {"symbol": "DO_NOT_SCRAPE", "as_of": "2026-12-03"})
    before = first.read_bytes()
    board = status.build(repo, tmp_path / "exports", AS_OF)
    records = {r["symbol"]: r for r in board["cases"]["records"]}
    assert set(records) == {"A", "RAA"}
    assert board["cases"]["counts"]["named_files_enumerated"] == 2
    assert board["cases"]["counts"]["fully_parsed_files"] == 2
    assert board["cases"]["documents"][0]["source_document"] == register
    assert records["A"]["source_record"] == register["companies"][0]
    assert records["A"]["source_record_pointer"] == "/companies/0"
    assert records["A"]["source_sha256"] == hashlib.sha256(before).hexdigest()
    assert records["A"]["field_provenance"]["decision_date"]["json_pointer"] == "/as_of"
    assert records["A"]["source_cutoff"] is None
    assert records["A"]["forecast_link"] is None
    assert records["RAA"]["source_cutoff"] == "2026-12-02"
    assert records["RAA"]["price_date"] == "2026-12-02"
    assert records["RAA"]["next_evidence"] == questions
    assert records["RAA"]["field_provenance"]["symbol"]["json_pointer"] == "/security/ticker"
    assert first.read_bytes() == before


def test_historical_and_same_day_superseding_records_are_not_latest_wins(tmp_path):
    repo = tmp_path / "repo"
    put(repo, status.INTEGRATED + "cohort-and-franchise-underwriting-2026-11-30/decision_register.json",
        {"as_of": "2026-11-30", "price_date": "2026-11-30", "companies": [
            {"symbol": "CONTROLPR", "disposition": "CONDITIONAL_CANDIDATE", "decisive_check": "Paid repeat orders"}]})
    put(repo, status.INTEGRATED + "franchise-options-underwriting-2026-11-30/control_print/decision.json",
        {"as_of": "2026-11-30", "symbol": "CONTROLPR", "decision": "WAIT",
         "reopen_conditions": ["Finite support"], "supersedes_descriptive_label": "CONDITIONAL_CANDIDATE"})
    put(repo, status.INTEGRATED + "franchise-options-underwriting-2026-11-30/decision_register.json",
        {"reviewed_at_ist": "2026-11-30T23:56:56+05:30", "price_date": "2026-11-30", "decisions": [
            {"symbol": "CONTROLPR", "decision": "WAIT_FOR_FINITE_SUPPORT", "next_evidence": "Cash-loss trajectory"}]})
    put(repo, status.INTEGRATED + "later/decision.json",
        {"symbol": "CONTROLPR", "decision_date": "2026-12-14", "disposition": "LATER_REVIEW"})
    records = status.build(repo, tmp_path / "exports", AS_OF)["cases"]["records"]
    assert len(records) == 4
    assert len({r["case_id"] for r in records}) == 4
    assert len({r["version_id"] for r in records}) == 4
    assert {r["disposition"] for r in records} == {
        "CONDITIONAL_CANDIDATE", "WAIT", "WAIT_FOR_FINITE_SUPPORT", "LATER_REVIEW"}
    later = next(r for r in records if r["disposition"] == "LATER_REVIEW")
    assert later["decision_date_status"] == "AFTER_AS_OF"
    reviewed = next(r for r in records if r["disposition"] == "WAIT_FOR_FINITE_SUPPORT")
    assert reviewed["decision_date"] == "2026-11-30T23:56:56+05:30"
    assert all(r["forecast_link"] is None for r in records)


def test_nested_followons_and_unknown_formats_have_honest_denominators(tmp_path):
    repo = tmp_path / "repo"
    source = {"review_date": "2026-11-21", "case_summaries": {
        "financial_infrastructure": {"selected_symbol": "CAMS", "research_date": "2026-11-21",
                                     "decision": "CONDITIONAL", "observables": {"1_year": ["Retention"]}},
        "power": {"symbol": "APARINDS", "as_of": "2026-11-21", "current_price_judgment": "Strong business, demanding price"},
        "health": {"primary_symbol": "VIJAYA", "as_of": "2026-11-21", "case_status": "WATCH"}},
        "followon_assessments_2026_11_21": {
            "incremental_review_time": "2026-11-21 after prior long-term cases",
            "ranked_cases": [{"symbol": "CAMS", "judgment": "WATCH_CASH", "reopen": "Collected cash"}]}}
    put(repo, status.INTEGRATED + "long-term-opportunities-2026-11-21/decision_register.json", source)
    unknown = {"nested_cases": [{"symbol": "UNKNOWN", "decision_date": "2026-11-21"}]}
    put(repo, status.INTEGRATED + "unsupported/decision_register.json", unknown)
    board = status.build(repo, tmp_path / "exports", AS_OF)
    cases = board["cases"]
    assert cases["counts"]["named_files_enumerated"] == 2
    assert cases["counts"]["fully_parsed_files"] == 1
    assert cases["counts"]["unparsed_files"] == 1
    assert cases["counts"]["parsed_primary_records"] == 4
    assert cases["counts"]["unparsed_primary_records"] is None
    cams = [r for r in cases["records"] if r["symbol"] == "CAMS"]
    assert len(cams) == 2
    followon = next(r for r in cams if r["record_kind"] == "FOLLOWON_DECISION")
    assert followon["decision_date"] == "2026-11-21"
    assert followon["source_record_pointer"] == "/followon_assessments_2026_11_21/ranked_cases/0"
    assert followon["price_date"] is None
    assert cases["documents"][-1]["source_document"] == unknown


def test_manifest_forecasts_preserve_original_status_identity_and_cutoff_precision(tmp_path):
    repo, packet = tmp_path / "repo", tmp_path / "packet"
    a = {"symbol": "A", "isin": "ISIN_A", "scope": "CONSOLIDATED", "target": "PAT_ATTRIBUTABLE_TO_OWNERS",
         "target_period_end": "2026-12-31", "unit": "INR_CRORE"}
    b, fine = {**a, "symbol": "B", "isin": "ISIN_B"}, {**a, "symbol": "FINEORG", "isin": "ISIN_FINE"}
    baseline = put(repo, status.PATHS["scale"], {"target_period_end": "2026-12-31", "predictions": [a, b, fine],
        "assisted": [{**a, "forecasts": {"assisted_driver": 10.0}}]})
    put(repo, status.PATHS["supplement"], {"cases": []})
    put(repo, status.PATHS["pilot"], {"specs": [a]})
    entries = []
    for index, (identity, extra) in enumerate(((a, {}), (b, {"status": "ABSTAIN", "source_valid": False}), (fine, {}))):
        doc = {**identity, **extra, "classification": "DATED_SUPPLEMENT_NOT_ALPHA",
               "cutoff_ist_date": "2026-12-10", "forecasts": {"assisted_driver": 12.0}, "actual_pat_cr": None}
        cutoff, precision, field = "2026-12-10", "DATE_ONLY", "forecasts.assisted_driver"
        if identity["symbol"] == "FINEORG":
            doc.pop("classification")
            doc.pop("target")
            doc.pop("cutoff_ist_date")
            cutoff = "2026-12-11 after market close, date precision; no later information admitted"
            precision, field = "DATE_WITH_AFTER_CLOSE_DESCRIPTION", "forecasts.assisted"
            doc.update(schema="dated_company_forecast_supplement",
                       scope="consolidated PAT attributable to owners of parent", unit="INR crore",
                       publication_cutoff_ist=cutoff, forecasts={"assisted": 12.0})
        source = put(packet, f"originals/{index}.json", doc)
        raw = source.read_bytes()
        entries.append({**identity, "path": f"originals/{index}.json", "sha256": hashlib.sha256(raw).hexdigest(),
                        "git_blob_sha1": hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest(),
                        "source_cutoff_raw": cutoff, "source_cutoff_date_ist": cutoff[:10],
                        "source_cutoff_timestamp_ist": None, "source_cutoff_precision": precision,
                        "forecast_field": field, "forecast_pat_cr": 12.0})
    entries.append({**entries[0], "sha256": "0" * 64})
    manifest = put(packet, "forecast.json", {"schema_version": "forecast-supplement-recovery-manifest-v1",
        "immutable_original_register_sha256": hashlib.sha256(baseline.read_bytes()).hexdigest(), "entries": entries})
    board = status.build(repo, tmp_path / "exports", AS_OF, supplemental_forecasts=manifest)
    forecasts = board["forecasts"]
    assert forecasts["fixed_baseline_count"] == 3
    assert forecasts["unique_issued_assisted_in_fixed_cohort"] == 2
    assert forecasts["repeated_assisted_identity_rows"] == 1
    assert forecasts["separate_pilot_count"] == 1
    assert forecasts["dated_supplement_manifest"]["status"] == "PARTIALLY_LOADED"
    assert forecasts["dated_supplement_manifest"]["entry_count"] == 4
    assert forecasts["dated_supplement_manifest"]["loaded_entry_count"] == 3
    recovered = {r["symbol"]: r for r in forecasts["members"] if r["arm"] == "ASSISTED_DATED_SUPPLEMENT"}
    assert recovered["B"]["issued_numeric_assisted_record"] is False
    assert recovered["B"]["recorded_status"] == "ABSTAIN"
    assert recovered["B"]["source_valid_reported"] is False
    assert recovered["FINEORG"]["scope"] == "CONSOLIDATED"
    assert recovered["FINEORG"]["target"] == "PAT_ATTRIBUTABLE_TO_OWNERS"
    assert recovered["FINEORG"]["source_cutoff_precision"] == "DATE_WITH_AFTER_CLOSE_DESCRIPTION"
    assert all(r["actual_pat_cr"] is None for r in recovered.values())
    assert status.build(repo, tmp_path / "exports", AS_OF)["forecasts"]["dated_supplement_manifest"]["status"] == "NOT_PROVIDED"


def test_entry_recovery_checks_retained_rows_without_rewriting_original_marks(tmp_path):
    repo, packet = tmp_path / "repo", tmp_path / "packet"
    names = list("ABCDEFG")
    entry_rule = "First official regular NSE session strictly after 2026-11-27, use verified final close."
    original = put(repo, status.PATHS["forward"], {"research_date": "2026-11-27", "future_comparison": {
        "entry": entry_rule, "candidate_names": names[:4], "other_reviewed_names": names[4:],
        "entry_marks": None, "outcomes": None, "horizons_sessions": [63, 252]}})
    put(repo, status.PATHS["attribution"], {"nav_history": [{"session_date": "2026-11-30"}]})
    rows = [{"TradDt": "2026-11-30", "TckrSymb": symbol, "ISIN": f"ISIN_{symbol}",
             "SctySrs": "EQ", "ClsPric": str(100 + i)} for i, symbol in enumerate(names)]
    csv_buffer = io.StringIO()
    writer = csv.DictWriter(csv_buffer, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    packet.mkdir(parents=True)
    archive = packet / "original.zip"
    with zipfile.ZipFile(archive, "w") as zip_file:
        zip_file.writestr("official.csv", csv_buffer.getvalue())
    manifest_doc = {"schema_version": "seven-name-entry-evidence-recovery-v1",
        "status": "ENTRY_EVIDENCE_RECOVERED_RETROSPECTIVELY", "recovered_at_utc": "2026-12-13T10:00:00Z",
        "original_comparison": {"repo_path": status.PATHS["forward"],
            "sha256": hashlib.sha256(original.read_bytes()).hexdigest(), "entry_rule": entry_rule},
        "entry_session": "2026-11-30", "source": {"path": "original.zip", "sha256": hashlib.sha256(archive.read_bytes()).hexdigest()},
        "rows": [{"symbol": r["TckrSymb"], "isin": r["ISIN"], "series": "EQ", "price_field": "ClsPric",
                  "close_inr": float(r["ClsPric"]), "raw_row": r} for r in rows]}
    manifest = put(packet, "entry.json", manifest_doc)
    before = original.read_bytes()
    board = status.build(repo, tmp_path / "exports", AS_OF, entry_recovery=manifest)
    result = board["forward_comparison"]
    assert result["status"] == "ENTRY_EVIDENCE_RECOVERED_RETROSPECTIVELY"
    assert result["entry_recovery"]["verification_status"] == "VERIFIED"
    assert result["original_register_status"] == "ENTRY_CAPTURE_OVERDUE_IN_CHECKED_REGISTER"
    assert len(result["recovered_entry_marks"]) == 7
    assert result["entry_marks"] is None and result["outcomes"] is None
    assert original.read_bytes() == before
    earlier = status.build(repo, tmp_path / "exports", date(2026, 12, 12), entry_recovery=manifest)["forward_comparison"]
    assert earlier["entry_recovery"]["verification_status"] == "VERIFIED"
    assert earlier["entry_recovery"]["recovery_clock_status"] == "AFTER_AS_OF"
    assert earlier["entry_recovery"]["recovery_record_available_as_of_display"] is False
    assert earlier["status"] == "ENTRY_RECOVERY_AFTER_AS_OF"
    assert earlier["original_register_status"] == "ENTRY_CAPTURE_OVERDUE_IN_CHECKED_REGISTER"
    manifest_doc["rows"][0]["close_inr"] = 999.0
    put(packet, "entry.json", manifest_doc)
    rejected = status.build(repo, tmp_path / "exports", AS_OF, entry_recovery=manifest)["forward_comparison"]
    assert rejected["entry_recovery"]["verification_status"] == "REJECTED"
    assert rejected["status"] == "ENTRY_CAPTURE_OVERDUE_IN_CHECKED_REGISTER"
    assert rejected["recovered_entry_marks"] is None


def test_cli_refuses_to_overwrite_repository_and_external_input(tmp_path):
    repo = tmp_path / "repo"
    source = put(repo, status.PATHS["health"], {"as_of_date": "2026-12-13"})
    follow = tmp_path / "follow.csv"
    follow.write_text("id,symbol\na,A\n")
    for output in (source, follow):
        before = output.read_bytes()
        run = subprocess.run([sys.executable, str(SCRIPT), "--repo", str(repo),
                              "--cc001-dir", str(tmp_path / "exports"), "--as-of", "2026-12-13",
                              "--followthrough", str(follow), "--output", str(output)],
                             capture_output=True, text=True, check=False)
        assert run.returncode != 0
        assert output.read_bytes() == before


def load_tests(loader, tests, pattern):
    """Keep this small reader's checks runnable with the standard library alone."""
    suite = unittest.TestSuite()
    for name, function in list(globals().items()):
        if name.startswith("test_") and callable(function):
            def invoke(function=function):
                with tempfile.TemporaryDirectory() as temporary:
                    function(Path(temporary)) if function.__code__.co_argcount else function()
            suite.addTest(unittest.FunctionTestCase(invoke, description=name))
    return suite


if __name__ == "__main__":
    unittest.main()
