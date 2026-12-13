"""Read existing research states into one dated board. No acquisition or upstream writes.

Only byte hashes and explicit source fields are verified here. This does not authenticate
original filings, accept extractions, score investments, or change any frozen protocol.
The output must be outside the repository, including when private followthrough is used.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
INTEGRATED = "research/integrated/"
PATHS = {
    "health": "research/prospective/health/latest.json",
    "fund": "research/paper-funds/PF001/prospective-validation-state.json",
    "attribution": "research/paper-funds/PF001/prospective-validation-attribution.json",
    "scale": INTEGRATED + "forecast-scale-2026-11-27/forecast_register.json",
    "pilot": INTEGRATED + "forecast-pilot-2026-11-27/forecast_register.json",
    "supplement": INTEGRATED + "forecast-supplement-2026-11-28/forecast_register.json",
    "scorecard": INTEGRATED + "forecast-supplement-2026-11-28/scorecard.json",
    "forward": INTEGRATED + "convergence-audit-2026-11-27.json",
}


def count(value):
    return len(value) if isinstance(value, (list, dict)) else None


def local_day(value):
    if not isinstance(value, str):
        return None
    if len(value) == 10:
        return date.fromisoformat(value)
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return stamp.astimezone(IST).date() if stamp.tzinfo else None


def freshness(value, as_of):
    observed = local_day(value)
    age = (as_of - observed).days if observed else None
    status = "UNKNOWN" if age is None else (
        "AFTER_AS_OF" if age < 0 else "STALE" if age > 1 else "WITHIN_ONE_CALENDAR_DAY")
    return {"source_clock": value, "source_date_ist": str(observed) if observed else None,
            "age_calendar_days": age, "status": status,
            "policy": "One calendar day is a display flag, not an exchange-session SLA."}


def target_state(period, actuals, as_of):
    end = local_day(period)
    if end is None:
        return "UNKNOWN_TARGET_PERIOD"
    if end >= as_of:
        return "TARGET_PERIOD_NOT_ENDED"
    if actuals is None:
        return "ACTUALS_STATE_NOT_RECORDED"
    return "ACTUAL_ROWS_RECORDED_REVIEW_REQUIRED" if count(actuals) else (
        "AWAITING_FIRST_RELEASE_NO_DEADLINE_INFERRED")


def member(row, period, register, arm):
    value = row.get("forecast_pat_cr")
    if value is None:
        value = row.get("forecasts", {}).get("assisted_driver")
    numeric = type(value) in (int, float) and math.isfinite(value)
    status = row.get("status")
    issued = numeric and status in (None, "FORECAST") and row.get("source_valid") is not False
    return {**{key: row.get(key) for key in ("symbol", "isin", "scope", "target")},
            "target_period_end": row.get("target_period_end") or period,
            "register": register, "arm": arm, "recorded_status": status,
            "source_valid_reported": row.get("source_valid"),
            "source_review_status": row.get("source_review_status", row.get("source_status", row.get("sourceStatus"))),
            "issued_numeric_assisted_record": issued if arm in ("ASSISTED", "ASSISTED_SUPPLEMENT") else None}


def identity(row):
    fields = ("isin", "scope", "target", "target_period_end")
    return tuple(row.get(k) for k in fields) if all(row.get(k) for k in fields) else None


def forecast_summary(scale, supplement, pilot, as_of):
    members = []
    for register, doc, field, arm in (
        ("scale", scale, "predictions", "FIXED_BASELINE"),
        ("scale", scale, "assisted", "ASSISTED"),
        ("supplement", supplement, "cases", "ASSISTED_SUPPLEMENT"),
        ("pilot", pilot, "specs", "SEPARATE_PILOT"),
    ):
        members.extend(member(row, doc.get("target_period_end"), register, arm)
                       for row in doc.get(field, []) if isinstance(row, dict))
    baseline = [r for r in members if r["arm"] == "FIXED_BASELINE"]
    keys = {identity(r) for r in baseline if identity(r)}
    for row in members:
        row["in_fixed_baseline"] = identity(row) in keys if identity(row) else None
    baseline_counts = Counter(identity(r) for r in baseline if identity(r))
    assisted = [r for r in members if r["arm"] in ("ASSISTED", "ASSISTED_SUPPLEMENT")]
    assisted_counts = Counter(identity(r) for r in assisted if identity(r))
    issued_keys = {identity(r) for r in assisted
                   if r["in_fixed_baseline"] and r["issued_numeric_assisted_record"]}
    baseline_present = isinstance(scale.get("predictions"), list)
    assisted_present = isinstance(scale.get("assisted"), list) and isinstance(supplement.get("cases"), list)
    return {"fixed_baseline_count": count(scale.get("predictions")),
            "unique_fixed_baseline_identities": len(keys) if baseline_present else None,
            "repeated_baseline_identity_rows": sum(n - 1 for n in baseline_counts.values()) if baseline_present else None,
            "unique_issued_assisted_in_fixed_cohort": len(issued_keys) if baseline_present and assisted_present else None,
            "repeated_assisted_identity_rows": sum(n - 1 for n in assisted_counts.values()) if assisted_present else None,
            "assisted_attempted_rows": len(assisted) if assisted_present else None,
            "missing_full_identity_by_arm": dict(Counter(r["arm"] for r in members if identity(r) is None)),
            "coverage_count_basis": "Full ISIN/scope/target/period identities. Issued assisted records require a finite number, no abstention status and no explicit source-invalid flag. Source validity is reported, not authenticated. Repeated identities remain visible and are counted once.",
            "accounting_driver_count_reported": scale.get("summary", {}).get(
                "accounting_driver_forecasts"),
            "members": members,
            "registers": {name: {
                "target_period_end": doc.get("target_period_end"),
                "actual_rows_recorded": count(doc.get("actuals")),
                "status": target_state(doc.get("target_period_end"), doc.get("actuals"), as_of),
            } for name, doc in (("scale", scale), ("supplement", supplement), ("pilot", pilot))},
            "limits": "Arms overlap. Do not sum them as independent issuers or stock-return trials."}


def forward_status(doc, attribution, as_of):
    forward = doc.get("future_comparison", {})
    boundary = doc.get("research_date")
    rule = forward.get("entry", "")
    recognized = rule.startswith(f"First official regular NSE session strictly after {boundary},")
    sessions = [r["session_date"] for r in attribution.get("nav_history", [])
                if r.get("session_date") and boundary
                and boundary < r["session_date"] <= str(as_of)]
    due = min(sessions) if sessions and recognized else None
    status = "UNKNOWN" if not forward else "ENTRY_CAPTURE_NOT_YET_OBSERVED"
    if forward.get("entry_marks") is not None:
        status = "ENTRY_MARKS_RECORDED_REVIEW_REQUIRED"
    elif due:
        status = "ENTRY_CAPTURE_OVERDUE_IN_CHECKED_REGISTER"
    return {"status": status, "first_post_boundary_session_in_retained_pf001": due,
            "entry_rule": forward.get("entry"), "entry_marks": forward.get("entry_marks"),
            "entry_rule_recognized": recognized,
            "outcomes": forward.get("outcomes"),
            "candidate_names": forward.get("candidate_names"),
            "other_reviewed_names": forward.get("other_reviewed_names"),
            "horizons_sessions": forward.get("horizons_sessions"),
            "limit": "An overdue entry mark is distinct from a matured return horizon."}


def build(repo: Path, cc001_dir: Path, as_of: date, followthrough: Path | None = None):
    sources = []

    def read(path, plane="REPOSITORY_SNAPSHOT"):
        entry = {"path": str(path), "plane": plane, "sha256": None, "status": "MISSING"}
        sources.append(entry)
        if not path.is_file():
            return {}
        raw = path.read_bytes()
        entry.update(sha256=hashlib.sha256(raw).hexdigest(), status="READ_AND_BYTE_HASHED")
        value = json.loads(raw)
        if not isinstance(value, (dict, list)):
            raise ValueError(f"Expected JSON object or array: {path}")
        return value

    inputs = {name: read(repo / path) for name, path in PATHS.items()}
    cc = {}
    for name in ("latest", "checkpoint", "news_inbox"):
        path = cc001_dir / (name.replace("_", "-") + ".json")
        if not path.exists():
            path = cc001_dir / ("cc001_" + name + ".json")
        cc[name] = read(path, "EXTERNAL_CC001_STATE_EXPORT")
    latest, checkpoint, news = cc["latest"], cc["checkpoint"], cc["news_inbox"]
    expanded = checkpoint.get("expanded_bytes")
    cc_status = {"freshness": freshness(latest.get("recorded_at"), as_of),
                 "coverage": latest.get("coverage"),
                 "unreviewed_period_records": latest.get("unreviewed"),
                 "active_period_records": latest.get("active_period_records"),
                 "decision_context_counts": latest.get("decision_context_counts"),
                 "news_status": latest.get("news_reader_status"),
                 "price_context_status": latest.get("price_context_status"),
                 "news_coverage": news.get("coverage"), "news_deferred": news.get("deferred"),
                 "expanded_bytes": expanded,
                 "headroom_bytes": 128 * 1024 * 1024 - expanded if expanded is not None else None,
                 "source_commit": latest.get("source_commit"), "run_url": latest.get("run_url")}
    health, fund, attr = inputs["health"], inputs["fund"], inputs["attribution"]
    nav = attr.get("nav_history", [])
    forecasts = forecast_summary(inputs["scale"], inputs["supplement"], inputs["pilot"], as_of)
    cases, unparsed = [], []
    candidates = sorted({path for pattern in ("decision.json", "decisions.json", "decision_register.json")
                         for path in (repo / INTEGRATED).rglob(pattern)})
    for path in candidates:
        doc = read(path)
        when = next((doc.get(k) for k in ("decision_date_ist", "decision_date", "research_date")
                     if isinstance(doc, dict) and doc.get(k)), None)
        if not isinstance(doc, dict) or not doc.get("symbol") or not when:
            unparsed.append(str(path.relative_to(repo)))
            continue
        matches = [r for r in forecasts["members"] if r["symbol"] == doc["symbol"]]
        cases.append({"path": str(path.relative_to(repo)), "symbol": doc["symbol"],
                      "isin": doc.get("isin"), "decision_date": when,
                      "decision_date_status": "AFTER_AS_OF" if local_day(when) > as_of else "DATED",
                      "disposition": doc.get("research_disposition", doc.get("disposition")),
                      "next_evidence": next((doc.get(k) for k in (
                          "next_decisive_evidence", "highest_value_next_evidence", "reopen_conditions")
                          if doc.get(k)), None),
                      "review_due": doc.get("review_due"),
                      "forecast_symbol_matches": matches,
                      "forecast_link_status": "SYMBOL_MATCH_REQUIRES_SCOPE_TARGET_REVIEW" if matches
                      else "NO_MATCH_IN_CHECKED_REGISTERS"})
    external = None
    if followthrough:
        raw = followthrough.read_bytes()
        sources.append({"path": str(followthrough), "plane": "EXTERNAL_REPORTED_FOLLOWTHROUGH",
                        "sha256": hashlib.sha256(raw).hexdigest(), "status": "READ_AND_BYTE_HASHED"})
        rows = [{k: value if value != "" else None for k, value in row.items()}
                for row in csv.DictReader(raw.decode("utf-8-sig").splitlines())]
        external = {"classification": "EXTERNAL_REPORTED_NOT_ORIGINAL_SOURCE_VERIFIED",
                    "episodes": rows, "episode_count": len(rows),
                    "status_counts": dict(Counter(r.get("status") for r in rows)),
                    "limit": "Rows and same-company episodes retained. No trade, adjusted return or alpha claim."}
    return {"schema": "intelligence-status-readonly-v1", "as_of_date_ist": str(as_of),
            "point_in_time_reconstruction": False,
            "live_capital_allowed": False, "validated_predictive_edge": False,
            "source_check": "Bytes hashed, not original-source authentication or independent fact review.",
            "cc001": cc_status,
            "prospective_health": {"freshness": freshness(health.get("as_of_date"), as_of),
                                   "blockers": health.get("blockers"), "components": health.get("components")},
            "pf001_validation": {"last_session_date": fund.get("last_session_date"),
                                 "open_position_count": count(fund.get("open_positions")),
                                 "closed_position_count": count(fund.get("closed_positions")),
                                 "latest_nav": nav[-1] if nav else None,
                                 "benchmark": attr.get("benchmark"),
                                 "interpretation": "Cash opportunity cost is not stock-selection skill."},
            "forecasts": forecasts, "scorecard_coverage": inputs["scorecard"].get("coverage"),
            "forward_comparison": forward_status(inputs["forward"], attr, as_of),
            "cases": {"records": cases, "unparsed_paths": unparsed,
                      "coverage": "Named decision files only. Historical revisions and same-day cases retained, no latest-wins merge.",
                      "limits": "Not a complete decision inventory. No inferred review deadlines or scenario-IRR ranking."},
            "external_followthrough": external, "sources": sources}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--cc001-dir", type=Path, required=True)
    parser.add_argument("--as-of", type=date.fromisoformat, required=True)
    parser.add_argument("--followthrough", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(args.repo.resolve()):
        parser.error("Derived output must be outside the repository. Upstream files are read only.")
    report = build(args.repo, args.cc001_dir, args.as_of, args.followthrough)
    if any(args.output.resolve() == Path(item["path"]).resolve() for item in report["sources"]):
        parser.error("Output would replace an input source. Choose a new derived output path.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    print(args.output)


if __name__ == "__main__":
    main()
