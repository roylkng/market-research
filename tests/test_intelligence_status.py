"""Semantic checks for the bounded, read-only intelligence status join."""
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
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


def test_assisted_arms_do_not_silently_expand_the_fixed_cohort_or_merge_targets():
    a = {"symbol": "A", "isin": "ISIN_A", "scope": "CONSOLIDATED", "target": "OWNER_PAT"}
    b = {"symbol": "B", "isin": "ISIN_B", "scope": "STANDALONE", "target": "PAT"}
    outside = {**a, "isin": "ISIN_C", "symbol": "C"}
    scale = {"target_period_end": "2026-12-31", "predictions": [a, b], "assisted": [a, outside], "actuals": []}
    supplement = {"target_period_end": "2026-12-31", "cases": [{**a, "target": "GROUP_PAT"}], "actuals": []}
    result = status.forecast_summary(scale, supplement, {}, AS_OF)
    assert result["fixed_baseline_count"] == 2
    assert [r["in_fixed_baseline"] for r in result["members"]] == [True, True, True, False, False]
    assert scale["predictions"] == [a, b]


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
