"""Read existing research states into one dated board. No acquisition or upstream writes.

Only byte hashes and explicit source fields are verified here. This does not authenticate
original filings, accept extractions, score investments, or change any frozen protocol.
The output must be outside the repository, including when private followthrough is used.
"""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import io
import json
import math
import re
import zipfile
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from marketlab.intelligence_review_coverage import build_review_coverage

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

# These are reviewed source formats, not a recursive JSON-field discovery rule.
# A selector beginning with "$" addresses the source document. Other selectors
# address the selected company row. Unknown formats stay in the denominator.
def case_section(rows="", kind="COMPANY_DECISION", transforms=None, **fields):
    return {"rows": rows, "kind": kind, "transforms": transforms or {}, "fields": {
        "symbol": "symbol", "isin": "isin", "review_due": "review_due",
        "source_cutoff": "source_cutoff", "forecast_link": "forecast_link", **fields}}


CASE_ADAPTERS = {
    "cohort-and-franchise-underwriting-2026-11-30/decision_register.json": (
        "cohort_franchise_companies_v1", [case_section(
            "companies", decision_date="$as_of", disposition="disposition",
            next_evidence="decisive_check", price_date="$price_date")]),
    "decision-deepening-2026-11-28/decision_register.json": (
        "deepening_full_cases_v1", [case_section(
            "full_cases", decision_date="$research_completed_date_ist",
            disposition="action", price_date="$price_date")]),
    "delivery-and-convergence-2026-12-08/bluestar/decision.json": (
        "bluestar_security_object_v1", [case_section(
            symbol="security/nse", isin="security/isin", decision_date="as_of",
            disposition="action", next_evidence="three_decision_changers",
            price_date="reference_price/date")]),
    "delivery-and-convergence-2026-12-08/convergence/decision.json": (
        "convergence_security_symbol_v1", [case_section(
            symbol="security", decision_date="assessment_date_ist", disposition="disposition",
            next_evidence="next_decisive_observation", price_date="price_date")]),
    "delivery-and-convergence-2026-12-08/daikin/decision.json": (
        "daikin_security_code_v1", [case_section(
            symbol="security/code", decision_date="as_of", disposition="disposition",
            next_evidence="decisive_unknowns", price_date="reference_price/date")]),
    "delivery-economics-2026-12-04/geberit/decision.json": (
        "geberit_security_object_v1", [case_section(
            symbol="security/ticker", isin="security/isin", decision_date="research_date",
            disposition="decision", next_evidence="next_evidence_ranked",
            price_date="reference_price/date")]),
    "delivery-economics-2026-12-04/novonesis/decision.json": (
        "novonesis_security_text_v1", [case_section(
            symbol="security", isin="security", decision_date="decision_date",
            disposition="disposition", next_evidence="decisive_unknowns", price_date="reference/date",
            transforms={"symbol": "novonesis_symbol", "isin": "novonesis_isin"})]),
    "discovery-continuation-2026-11-19/decision_register.json": (
        "continuation_19nov_cases_v1", [case_section(
            "cases", decision_date="decision_date", disposition="decision",
            next_evidence="reopen", price_date="price_date")]),
    "discovery-continuation-2026-11-20/decision_register.json": (
        "continuation_20nov_cases_v1", [case_section(
            "cases", decision_date="decision_date", disposition="disposition",
            next_evidence="reopen", price_date="price_date")]),
    "discovery-continuation-2026-11-29/decision_register.json": (
        "continuation_29nov_cases_v1", [case_section(
            "cases", decision_date="$assessment_date_ist", disposition="decision_code",
            next_evidence="next_decisive_check", price_date="$market_reference_date")]),
    "discovery-expansion-2026-11-21/decision_register.json": (
        "expansion_21nov_decisions_v1", [case_section(
            "decisions", decision_date="$as_of", disposition="decision",
            next_evidence="condition", price_date="$source_price_date")]),
    "discovery-upgrade-2026-11-18/decision_register.json": (
        "upgrade_18nov_cases_v1", [case_section(
            "cases", decision_date="$research_date_ist", disposition="decision",
            next_evidence="reopen", price_date="price_date")]),
    "franchise-options-underwriting-2026-11-30/control_print/decision.json": (
        "control_print_flat_v1", [case_section(
            decision_date="as_of", disposition="decision", next_evidence="reopen_conditions",
            price_date="price_date")]),
    "franchise-options-underwriting-2026-11-30/decision_register.json": (
        "franchise_options_decisions_v1", [case_section(
            "decisions", decision_date="$reviewed_at_ist", disposition="decision",
            next_evidence="next_evidence", price_date="$price_date")]),
    "franchise-options-underwriting-2026-11-30/discovery/vimta/decision.json": (
        "vimta_flat_v1", [case_section(
            decision_date="as_of", disposition="decision", next_evidence="reopen_conditions",
            price_date="price_date")]),
    "funded-needs-and-exploration-2026-12-03/rational/decision.json": (
        "rational_security_object_v1", [case_section(
            symbol="security/ticker", isin="security/isin", decision_date="as_of",
            disposition="decision", next_evidence="decisive_unknowns",
            source_cutoff="information_cutoff", price_date="reference_price/date")]),
    "funded-needs-and-exploration-2026-12-03/veralto/decision.json": (
        "veralto_security_text_v1", [case_section(
            symbol="security", decision_date="as_of", disposition="disposition",
            next_evidence="decisive_unknowns", price_date="reference_price/date",
            transforms={"symbol": "nyse_common_symbol"})]),
    "future-thesis-discovery-2026-11-30/decision_register.json": (
        "future_discovery_companies_v1", [case_section(
            "companies", kind="RESEARCH_DISCOVERY", decision_date="$research_date_india",
            disposition="research_action", next_evidence="decisive_evidence")]),
    "future-thesis-underwriting-2026-11-30/decision_register.json": (
        "future_underwriting_companies_v1", [case_section(
            "companies", decision_date="$as_of_date", disposition="disposition",
            next_evidence="decisive_check", price_date="$price_reference_date")]),
    "global-outlook-and-discovery-2026-12-02/pricol/decision.json": (
        "pricol_purchase_classification_v1", [case_section(
            decision_date="date_ist", disposition="purchase_classification",
            next_evidence="required_next_evidence", source_cutoff="filing_cutoff_ist",
            price_date="price_session")]),
    "india-funding-and-discovery-2026-12-10/discovery/decisions.json": (
        "india_funding_discovery_companies_v1", [case_section(
            "companies", kind="RESEARCH_DISCOVERY", decision_date="$as_of_date",
            disposition="action", next_evidence="next_task")]),
    "long-term-opportunities-2026-11-21/decision_register.json": (
        "long_term_nested_cases_and_followons_v1", [
            case_section("case_summaries/financial_infrastructure", symbol="selected_symbol",
                         isin="current_price/isin", decision_date="research_date",
                         disposition="decision", next_evidence="observables",
                         price_date="current_price/date"),
            case_section("case_summaries/power", decision_date="as_of",
                         disposition="current_price_judgment", next_evidence="decisive_unknowns",
                         price_date="price_date", kind="NARRATIVE_COMPANY_ASSESSMENT"),
            case_section("case_summaries/health", symbol="primary_symbol", isin="price/isin",
                         decision_date="as_of", disposition="case_status",
                         next_evidence="observables", price_date="price/date"),
            case_section("followon_assessments_2026_11_21/ranked_cases", kind="FOLLOWON_DECISION",
                         decision_date="$review_date", disposition="judgment",
                         next_evidence="reopen", price_date="price_date")]),
    "india-capacity-and-value-2026-12-10/pricol/decision.json": (
        "pricol_reference_session_v1", [case_section(
            decision_date="research_date", disposition="research_disposition",
            next_evidence="next_decisive_evidence", price_date="reference_session",
            transforms={"price_date": "nse_eq_session_date"})]),
}


def pointer_value(doc, pointer):
    """Read one explicit RFC 6901 pointer without searching for matching keys."""
    value = doc
    for token in pointer.lstrip("/").split("/") if pointer else ():
        key = token.replace("~1", "/").replace("~0", "~")
        if isinstance(value, dict) and key in value:
            value = value[key]
        elif isinstance(value, list) and key.isdigit() and int(key) < len(value):
            value = value[int(key)]
        else:
            return False, None
    return True, value


def selected_field(doc, pointer, selectors):
    for selector in selectors if isinstance(selectors, tuple) else (selectors,):
        target = "/" + selector[1:] if selector.startswith("$") else pointer + "/" + selector
        present, value = pointer_value(doc, target)
        if present:
            return value, {"json_pointer": target, "source_value": value}
    return None, None


def transform_case_field(value, transform):
    patterns = {
        "novonesis_symbol": (r"Novozymes A/S, part of Novonesis Group, Nasdaq Copenhagen (NSIS B), (DK0060336014)", 1),
        "novonesis_isin": (r"Novozymes A/S, part of Novonesis Group, Nasdaq Copenhagen (NSIS B), (DK0060336014)", 2),
        "nyse_common_symbol": (r"NYSE ([A-Z]+) common", 1),
        "nse_eq_session_date": (r"(\d{4}-\d{2}-\d{2}) NSE EQ", 1),
    }
    pattern, group = patterns[transform]
    matched = re.fullmatch(pattern, value) if isinstance(value, str) else None
    if not matched:
        raise ValueError(f"Source value does not match the explicit {transform} format")
    return matched.group(group)


def adapt_case_document(doc, relative, sha256, forecast_members, as_of):
    """Retain history and provenance. Adapt only reviewed company-row containers."""
    key = relative.removeprefix(INTEGRATED)
    adapter = CASE_ADAPTERS.get(key)
    if adapter is None and isinstance(doc, dict) and doc.get("symbol") and any(
            doc.get(k) for k in ("decision_date_ist", "decision_date", "research_date")):
        adapter = ("flat_symbol_decision_v1", [case_section(
            decision_date=("decision_date_ist", "decision_date", "research_date"),
            disposition=("research_disposition", "disposition"),
            next_evidence=("next_decisive_evidence", "highest_value_next_evidence", "reopen_conditions"),
            source_cutoff=("source_cutoff", "source_cutoff_ist", "information_cutoff", "filing_cutoff_ist"),
            price_date=("price_date", "reference_price/date", "price_reference/date", "reference_trade_date"))])
    if adapter is None:
        return [], [{"path": relative, "source_record_pointer": "", "level": "FILE_FORMAT",
                     "reason": "UNRECOGNIZED_NAMED_DECISION_FORMAT"}], None
    name, sections = adapter
    records, errors = [], []
    for section in sections:
        container = "/" + section["rows"] if section["rows"] else ""
        present, value = pointer_value(doc, container)
        if not present or not isinstance(value, (dict, list)):
            errors.append({"path": relative, "source_record_pointer": container,
                           "level": "CONTAINER", "reason": "EXPECTED_REVIEWED_OBJECT_OR_ARRAY_MISSING"})
            continue
        rows = [(container + "/" + str(i), row) for i, row in enumerate(value)] if isinstance(value, list) else [(container, value)]
        for pointer, row in rows:
            try:
                if not isinstance(row, dict):
                    raise TypeError("Expected a company object in the reviewed container")
                fields = {key: None for key in (
                    "symbol", "isin", "decision_date", "disposition", "next_evidence",
                    "review_due", "source_cutoff", "price_date", "forecast_link")}
                provenance = {key: None for key in fields}
                for field, selector in section["fields"].items():
                    fields[field], provenance[field] = selected_field(doc, pointer, selector)
                for field, transform in section["transforms"].items():
                    fields[field] = transform_case_field(fields[field], transform)
                    provenance[field]["transform"] = transform
                when = local_day(fields["decision_date"])
                if not isinstance(fields["symbol"], str) or not fields["symbol"] or when is None:
                    raise ValueError("Explicit symbol and dated decision are required")
                matches = [r for r in forecast_members if r["symbol"] == fields["symbol"]]
                case_id = relative + "#" + pointer
                records.append({**fields, "case_id": case_id,
                    "version_id": case_id + "@" + sha256,
                    "path": relative, "source_sha256": sha256,
                    "source_record_pointer": pointer, "adapter": name,
                    "record_kind": section["kind"], "field_provenance": provenance,
                    "source_record": row,
                    "decision_date_status": "AFTER_AS_OF" if when > as_of else "DATED",
                    "forecast_symbol_matches": matches,
                    "forecast_link_status": "SOURCE_LINK_REQUIRES_FULL_IDENTITY_REVIEW" if fields["forecast_link"] is not None
                    else "SYMBOL_MATCH_REQUIRES_SCOPE_TARGET_REVIEW" if matches else "NO_MATCH_IN_CHECKED_REGISTERS"})
            except (ValueError, TypeError) as error:
                errors.append({"path": relative, "source_record_pointer": pointer,
                               "level": "ROW", "reason": str(error)})
    return records, errors, name


def count(value):
    return len(value) if isinstance(value, (list, dict)) else None


def local_day(value):
    if not isinstance(value, str):
        return None
    if len(value) == 10:
        return date.fromisoformat(value)
    stamp = datetime.fromisoformat(value)
    return stamp.astimezone(IST).date() if stamp.tzinfo else None


def freshness(value, as_of):
    observed = local_day(value)
    age = (as_of - observed).days if observed else None
    status = "UNKNOWN" if age is None else (
        "AFTER_AS_OF" if age < 0 else "STALE" if age > 1 else "WITHIN_ONE_CALENDAR_DAY")
    return {"source_clock": value, "source_date_ist": str(observed) if observed else None,
            "age_calendar_days": age, "status": status,
            "policy": "One calendar day is a display flag, not an exchange-session SLA."}


def checkpoint_budgets(checkpoint):
    if checkpoint.get("format") != "CC001-PILOT-STATE-v2":
        expanded = checkpoint.get("expanded_bytes")
        return {"storage_format": checkpoint.get("format"),
                "headroom_bytes": 128 * 1024 * 1024 - expanded if expanded is not None else None,
                "headroom_basis": "Legacy expanded-byte display against the 128 MiB pilot cap."}
    active, active_limit = checkpoint.get("active_expanded_bytes"), checkpoint.get("active_limit_bytes")
    compressed, compressed_limit = checkpoint.get("storage_compressed_bytes"), checkpoint.get("compressed_limit_bytes")
    return {"storage_format": checkpoint["format"], "headroom_bytes": None,
            "active_headroom_bytes": active_limit - active if active is not None and active_limit is not None else None,
            "compressed_headroom_bytes": compressed_limit - compressed if compressed is not None and compressed_limit is not None else None,
            **{key: checkpoint.get(key) for key in (
                "active_expanded_bytes", "active_limit_bytes", "source_expanded_bytes", "source_object_count",
                "source_compressed_bytes", "metadata_compressed_bytes", "storage_compressed_bytes",
                "compressed_limit_bytes", "source_object_max_bytes")},
            "headroom_basis": "V2 active metadata and compressed storage budgets are separate. Total restored expanded bytes are not the active budget.",
            "admission_status": "NOT_EVALUATED_PENDING_SOURCE_METADATA_RESERVES_AND_FREE_DISK_REQUIRED"}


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
            "forecast_created_at_utc": row.get("forecast_created_at_utc"),
            "target_period_end": row.get("target_period_end") or period,
            "register": register, "arm": arm, "recorded_status": status,
            "forecast_value": value, "unit": row.get("unit"),
            "source_cutoff": row.get("source_cutoff"),
            "source_cutoff_precision": row.get("source_cutoff_precision"),
            "source_provenance": row.get("source_provenance"),
            "actual_pat_cr": row.get("actual_pat_cr"),
            "source_valid_reported": row.get("source_valid"),
            "source_review_status": row.get("source_review_status", row.get("source_status", row.get("sourceStatus"))),
            "issued_numeric_assisted_record": issued if arm in (
                "ASSISTED", "ASSISTED_SUPPLEMENT", "ASSISTED_DATED_SUPPLEMENT") else None}


def identity(row):
    fields = ("isin", "scope", "target", "target_period_end")
    return tuple(row.get(k) for k in fields) if all(row.get(k) for k in fields) else None


def forecast_summary(scale, supplement, pilot, as_of, dated_supplements=()):
    members = []
    for register, doc, field, arm in (
        ("scale", scale, "predictions", "FIXED_BASELINE"),
        ("scale", scale, "assisted", "ASSISTED"),
        ("supplement", supplement, "cases", "ASSISTED_SUPPLEMENT"),
        ("pilot", pilot, "specs", "SEPARATE_PILOT"),
    ):
        members.extend(member(row, doc.get("target_period_end"), register, arm)
                       for row in doc.get(field, []) if isinstance(row, dict))
    members.extend(member(row, None, "dated_supplement", "ASSISTED_DATED_SUPPLEMENT")
                   for row in dated_supplements)
    baseline = [r for r in members if r["arm"] == "FIXED_BASELINE"]
    keys = {identity(r) for r in baseline if identity(r)}
    for row in members:
        row["in_fixed_baseline"] = identity(row) in keys if identity(row) else None
    baseline_counts = Counter(identity(r) for r in baseline if identity(r))
    assisted = [r for r in members if r["arm"] in (
        "ASSISTED", "ASSISTED_SUPPLEMENT", "ASSISTED_DATED_SUPPLEMENT")]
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
                **{key: doc.get(key) for key in ("research_date_ist", "evidence_cutoff_utc", "source_cutoff")},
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


def checked_manifest_bytes(manifest_path, entry, read_bytes):
    relative = Path(entry["path"])
    source = (manifest_path.parent / relative).resolve()
    if relative.is_absolute() or not source.is_relative_to(manifest_path.parent.resolve()):
        raise ValueError("Manifest source must stay inside the companion packet")
    raw = read_bytes(source, "RETAINED_RECOVERY_SOURCE")
    if raw is None or hashlib.sha256(raw).hexdigest() != entry.get("sha256"):
        raise ValueError("Retained source SHA256 is missing or does not match the manifest")
    if entry.get("git_blob_sha1") and hashlib.sha1(
            f"blob {len(raw)}\0".encode() + raw).hexdigest() != entry["git_blob_sha1"]:
        raise ValueError("Retained source Git blob does not match the manifest")
    return raw


def load_forecast_supplements(path, read, read_bytes, baseline_sha256, as_of):
    summary = {"status": "NOT_PROVIDED", "manifest_path": str(path) if path else None,
               "entry_count": None, "loaded_entry_count": None, "errors": [], "documents": []}
    if path is None:
        return [], summary
    rows = []
    try:
        manifest = read(path, "FORECAST_RECOVERY_MANIFEST")
        if manifest.get("schema_version") != "forecast-supplement-recovery-manifest-v1":
            raise ValueError("Missing or unsupported forecast recovery manifest")
        if manifest.get("immutable_original_register_sha256") != baseline_sha256 or baseline_sha256 is None:
            raise ValueError("Forecast manifest does not match the checked frozen baseline bytes")
        entries = manifest.get("entries")
        if not isinstance(entries, list):
            raise TypeError("Forecast manifest entries must be an explicit array")
        summary.update(entry_count=len(entries), source_document=manifest)
        for index, entry in enumerate(entries):
            try:
                raw = checked_manifest_bytes(path, entry, read_bytes)
                doc = json.loads(raw)
                if not isinstance(doc, dict):
                    raise TypeError("Forecast supplement must be an object")
                if doc.get("classification") == "DATED_SUPPLEMENT_NOT_ALPHA":
                    normalized = dict(doc)
                    forecast_field = "forecasts.assisted_driver"
                    cutoff = doc.get("cutoff_ist", doc.get("cutoff_ist_date"))
                    cutoff_day = local_day(cutoff)
                    if doc.get("scope") not in ("CONSOLIDATED", "STANDALONE") or doc.get("unit") != "INR_CRORE":
                        raise ValueError("Unrecognized standard supplement scope or unit")
                    precision = "OFFSET_TIMESTAMP" if "cutoff_ist" in doc else "DATE_ONLY"
                    cutoff_timestamp = cutoff if precision == "OFFSET_TIMESTAMP" else None
                elif (doc.get("schema") == "dated_company_forecast_supplement"
                      and doc.get("symbol") == "FINEORG"
                      and doc.get("scope") == "consolidated PAT attributable to owners of parent"
                      and doc.get("unit") == "INR crore" and "target" not in doc):
                    normalized = {**doc, "scope": "CONSOLIDATED", "target": "PAT_ATTRIBUTABLE_TO_OWNERS", "unit": "INR_CRORE"}
                    forecast_field = "forecasts.assisted"
                    cutoff = doc.get("publication_cutoff_ist")
                    matched = re.fullmatch(r"(\d{4}-\d{2}-\d{2}) after market close, date precision; no later information admitted", cutoff or "")
                    cutoff_day = date.fromisoformat(matched.group(1)) if matched else None
                    precision, cutoff_timestamp = "DATE_WITH_AFTER_CLOSE_DESCRIPTION", None
                else:
                    raise ValueError("Unrecognized dated forecast source format")
                if cutoff_day is None or cutoff_day > as_of or entry.get("source_cutoff_raw") != cutoff or entry.get("source_cutoff_date_ist") != str(cutoff_day):
                    raise ValueError("Forecast cutoff is missing, mismatched or after the display date")
                if entry.get("source_cutoff_precision") != precision or entry.get("source_cutoff_timestamp_ist") != cutoff_timestamp:
                    raise ValueError("Forecast cutoff precision differs from the retained original")
                for key in ("symbol", "isin", "scope", "target", "target_period_end", "unit"):
                    if not normalized.get(key) or normalized[key] != entry.get(key):
                        raise ValueError(f"Forecast manifest/source identity mismatch: {key}")
                present, value = pointer_value(doc, "/" + forecast_field.replace(".", "/"))
                if not present or entry.get("forecast_field") != forecast_field or entry.get("forecast_pat_cr") != value:
                    raise ValueError("Forecast value or field differs from the retained original")
                # Original status and source-validity fields are not replaced by a
                # recovery manifest's descriptive ISSUED_FORECAST label.
                normalized.update(forecast_pat_cr=value, source_cutoff=cutoff,
                                  source_cutoff_precision=entry.get("source_cutoff_precision"),
                                  source_provenance={"manifest_path": str(path), "manifest_entry": entry})
                if entry.get("source_valid") is False:
                    normalized["source_valid"] = False
                rows.append(normalized)
                summary["documents"].append({"manifest_entry_index": index,
                                             "source_document": doc, "source_sha256": entry["sha256"]})
            except (KeyError, ValueError, TypeError, OSError) as error:
                summary["errors"].append({"manifest_entry_index": index, "reason": str(error)})
        summary.update(status="PARTIALLY_LOADED" if rows and summary["errors"] else "REJECTED" if summary["errors"] else "LOADED",
                       loaded_entry_count=len(rows))
    except (ValueError, TypeError, OSError, AttributeError) as error:
        summary.update(status="REJECTED", loaded_entry_count=0)
        summary["errors"].append({"reason": str(error)})
    return rows, summary


def apply_entry_recovery(forward, original, path, read, read_bytes, comparison_sha256, as_of):
    result = {**forward, "original_register_status": forward["status"], "recovered_entry_marks": None,
              "entry_recovery": {"verification_status": "NOT_PROVIDED", "manifest_path": str(path) if path else None}}
    if path is None:
        return result
    recovery = result["entry_recovery"]
    try:
        manifest = read(path, "ENTRY_EVIDENCE_RECOVERY_MANIFEST")
        recovery["source_document"] = manifest
        if manifest.get("schema_version") != "seven-name-entry-evidence-recovery-v1":
            raise ValueError("Missing or unsupported entry recovery manifest")
        original_receipt = manifest.get("original_comparison", {})
        if (original_receipt.get("repo_path") != PATHS["forward"]
                or original_receipt.get("sha256") != comparison_sha256 or comparison_sha256 is None
                or original_receipt.get("entry_rule") != forward.get("entry_rule")):
            raise ValueError("Recovery does not match the original comparison bytes and entry rule")
        if manifest.get("entry_session") != forward.get("first_post_boundary_session_in_retained_pf001"):
            raise ValueError("Recovery session does not match the retained first eligible session")
        recovered_day = local_day(manifest.get("recovered_at_utc"))
        if manifest.get("status") != "ENTRY_EVIDENCE_RECOVERED_RETROSPECTIVELY" or recovered_day is None:
            raise ValueError("Recovery must preserve its actual retrospective clock and status")
        recovery.update(recovered_at_utc=manifest["recovered_at_utc"],
                        recovery_date_ist=str(recovered_day),
                        recovery_clock_status="AFTER_AS_OF" if recovered_day > as_of else "ON_OR_BEFORE_AS_OF",
                        recovery_record_available_as_of_display=recovered_day <= as_of)
        expected = (original.get("future_comparison", {}).get("candidate_names", [])
                    + original.get("future_comparison", {}).get("other_reviewed_names", []))
        rows = manifest.get("rows", [])
        if (len(expected) != 7 or not isinstance(rows, list) or len(rows) != 7
                or {row.get("symbol") for row in rows} != set(expected)):
            raise ValueError("Recovery must retain exactly the original seven names without replacement")
        raw = checked_manifest_bytes(path, manifest["source"], read_bytes)
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            csv_names = [name for name in archive.namelist() if name.lower().endswith(".csv")]
            if len(csv_names) != 1:
                raise ValueError("Expected one official bhavcopy CSV in the retained ZIP")
            source_rows = list(csv.DictReader(archive.read(csv_names[0]).decode("utf-8-sig").splitlines()))
        for row in rows:
            matched = [r for r in source_rows if r.get("TckrSymb") == row.get("symbol")
                       and r.get("ISIN") == row.get("isin") and r.get("SctySrs") == "EQ"
                       and r.get("TradDt") == manifest["entry_session"]]
            if len(matched) != 1 or row.get("raw_row") != matched[0] or row.get("series") != "EQ" or row.get("price_field") != "ClsPric":
                raise ValueError("Recovered identity, date or raw row differs from the official retained CSV")
            value = float(matched[0]["ClsPric"])
            if not math.isfinite(value) or value <= 0 or row.get("close_inr") != value:
                raise ValueError("Recovered close differs from the retained ClsPric")
        recovery.update(verification_status="VERIFIED", verified_row_count=len(rows),
                        source_check="Retained ZIP bytes and exact CSV rows checked. Original financial-source review and executable fills are not implied.")
        result.update(status="ENTRY_RECOVERY_AFTER_AS_OF" if recovered_day > as_of
                      else "ENTRY_EVIDENCE_RECOVERED_RETROSPECTIVELY", recovered_entry_marks=rows)
    except (KeyError, ValueError, TypeError, OSError, AttributeError, zipfile.BadZipFile) as error:
        recovery.update(verification_status="REJECTED", reason=str(error))
    return result


def build(repo: Path, cc001_dir: Path, as_of: date, followthrough: Path | None = None,
          supplemental_forecasts: Path | None = None, entry_recovery: Path | None = None):
    sources = []

    def read_bytes(path, plane="REPOSITORY_SNAPSHOT"):
        entry = {"path": str(path), "plane": plane, "sha256": None, "status": "MISSING"}
        sources.append(entry)
        if not path.is_file():
            return None
        raw = path.read_bytes()
        entry.update(sha256=hashlib.sha256(raw).hexdigest(), status="READ_AND_BYTE_HASHED")
        return raw

    def read(path, plane="REPOSITORY_SNAPSHOT", allow_array=False):
        raw = read_bytes(path, plane)
        if raw is None:
            return {}
        try:
            value = json.loads(raw)
            if not isinstance(value, dict) and not (allow_array and isinstance(value, list)):
                raise TypeError("Expected JSON object" + (" or array" if allow_array else ""))
            return value
        except (json.JSONDecodeError, UnicodeDecodeError, TypeError) as error:
            sources[-1].update(status="INVALID_JSON_OR_SCHEMA", reason=str(error),
                               source_bytes_base64=base64.b64encode(raw).decode("ascii"))
            return {}

    inputs = {name: read(repo / path) for name, path in PATHS.items()}
    input_hashes = {name: next(s["sha256"] for s in sources if s["path"] == str(repo / relative))
                    for name, relative in PATHS.items()}
    cc = {}
    for name in ("latest", "checkpoint", "news_inbox"):
        path = cc001_dir / (name.replace("_", "-") + ".json")
        if not path.exists():
            path = cc001_dir / ("cc001_" + name + ".json")
        cc[name] = read(path, "EXTERNAL_CC001_STATE_EXPORT")
    latest, checkpoint, news = cc["latest"], cc["checkpoint"], cc["news_inbox"]
    expanded = checkpoint.get("expanded_bytes")
    cc_status = {"freshness": {**freshness(latest.get("recorded_at"), as_of),
                              "basis": "STATE_EXPORT_CLOCK_ONLY",
                              "establishes_fresh_acquisition": False},
                 "evidence_freshness": {
                     "last_capture": freshness(latest.get("last_capture_at"), as_of),
                     "last_financial_source_capture": freshness(latest.get("last_financial_source_capture_at"), as_of),
                     "last_financial_extraction": freshness(latest.get("last_financial_extraction_at"), as_of),
                     "limits": "Capture clocks can include price or other context responses. Extraction clocks can reflect reprocessing. Neither proves complete market coverage or accepted facts."},
                 "capture_count": latest.get("capture_count"),
                 "intake_step_outcome": latest.get("intake_step_outcome"),
                 "coverage": latest.get("coverage"),
                 "unreviewed_period_records": latest.get("unreviewed"),
                 "active_period_records": latest.get("active_period_records"),
                 "decision_context_counts": latest.get("decision_context_counts"),
                 "news_status": latest.get("news_reader_status"),
                 "price_context_status": latest.get("price_context_status"),
                 "news_coverage": news.get("coverage"), "news_deferred": news.get("deferred"),
                 "news_failures": news.get("failures"), "news_bytes_acquired": news.get("bytes_acquired"),
                 "expanded_bytes": expanded,
                 **checkpoint_budgets(checkpoint),
                 "source_commit": latest.get("source_commit"), "run_url": latest.get("run_url")}
    health, fund, attr = inputs["health"], inputs["fund"], inputs["attribution"]
    nav = attr.get("nav_history", [])
    dated_supplements, supplement_manifest = load_forecast_supplements(
        supplemental_forecasts, read, read_bytes, input_hashes["scale"], as_of)
    forecasts = forecast_summary(inputs["scale"], inputs["supplement"], inputs["pilot"], as_of, dated_supplements)
    forecasts.update(dated_supplement_manifest=supplement_manifest,
                     separate_pilot_count=count(inputs["pilot"].get("specs")))
    forward = apply_entry_recovery(forward_status(inputs["forward"], attr, as_of), inputs["forward"],
                                   entry_recovery, read, read_bytes, input_hashes["forward"], as_of)
    cases, unparsed, unparsed_records, documents = [], [], [], []
    file_counts = Counter()
    candidates = sorted({path for pattern in ("decision.json", "decisions.json", "decision_register.json")
                         for path in (repo / INTEGRATED).rglob(pattern)})
    for path in candidates:
        doc = read(path, allow_array=True)
        relative = str(path.relative_to(repo))
        digest = sources[-1]["sha256"]
        records, errors, adapter = adapt_case_document(doc, relative, digest, forecasts["members"], as_of)
        parse_status = "PARTIALLY_PARSED" if records and errors else "UNPARSED" if errors else "PARSED"
        file_counts[parse_status] += 1
        documents.append({"path": relative, "sha256": digest, "adapter": adapter,
                          "parse_status": parse_status, "parsed_records": len(records),
                          "parse_errors": len(errors), "source_document": doc})
        cases.extend(records)
        unparsed_records.extend(errors)
        if errors:
            unparsed.append(relative)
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
            "assisted_announcement_review": build_review_coverage(repo, as_of),
            "prospective_health": {"freshness": freshness(health.get("as_of_date"), as_of),
                                   "blockers": health.get("blockers"), "components": health.get("components")},
            "pf001_validation": {"last_session_date": fund.get("last_session_date"),
                                 "open_position_count": count(fund.get("open_positions")),
                                 "closed_position_count": count(fund.get("closed_positions")),
                                 "latest_nav": nav[-1] if nav else None,
                                 "benchmark": attr.get("benchmark"),
                                 "interpretation": "Cash opportunity cost is not stock-selection skill."},
            "forecasts": forecasts, "scorecard_coverage": inputs["scorecard"].get("coverage"),
            "forward_comparison": forward,
            "cases": {"adapter_schema": "named-decision-adapters-v1",
                      "records": cases, "documents": documents,
                      "unparsed_paths": unparsed, "unparsed_records": unparsed_records,
                      "counts": {"named_files_enumerated": len(candidates),
                                 "fully_parsed_files": file_counts["PARSED"],
                                 "partially_parsed_files": file_counts["PARTIALLY_PARSED"],
                                 "unparsed_files": file_counts["UNPARSED"],
                                 "parsed_primary_records": len(cases),
                                 "unparsed_primary_records": len(unparsed_records) if all(
                                     e["level"] == "ROW" for e in unparsed_records) else None,
                                 "parse_errors": len(unparsed_records)},
                      "coverage": "Explicit adapters for primary company decisions in named decision files. Historical revisions and same-day records retained, no latest-wins merge.",
                      "limits": "Not a complete decision inventory. Secondary peer lists and screens remain in full source documents, outside primary-record counts. No inferred cutoffs, price dates, forecast links, review deadlines or scenario-IRR ranking."},
            "external_followthrough": external, "sources": sources}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--cc001-dir", type=Path, required=True)
    parser.add_argument("--as-of", type=date.fromisoformat, required=True)
    parser.add_argument("--followthrough", type=Path)
    parser.add_argument("--supplemental-forecasts", type=Path)
    parser.add_argument("--entry-recovery", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(args.repo.resolve()):
        parser.error("Derived output must be outside the repository. Upstream files are read only.")
    report = build(args.repo, args.cc001_dir, args.as_of, args.followthrough,
                   args.supplemental_forecasts, args.entry_recovery)
    if any(args.output.resolve() == Path(item["path"]).resolve() for item in report["sources"]):
        parser.error("Output would replace an input source. Choose a new derived output path.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    print(args.output)


if __name__ == "__main__":
    main()
