from __future__ import annotations

import copy
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from marketlab.alpha import AlphaContractError, digest
from marketlab.alpha_preopen_successor import preopen_successor_readiness
from marketlab.alpha_prospective_futures_sources import validate_futures_source_ledger
from marketlab.alpha_prospective_sources import validate_source_ledger
from marketlab.alpha_sc003_preopen import preopen_readiness_summary, validate_sc003_ledger
from marketlab.alpha_t004_outcomes import T004_HORIZONS
from marketlab.alpha_t004_readiness import validate_t004_readiness
from marketlab.alpha_t006_outcomes import T006_HORIZONS
from marketlab.alpha_t012_decisions import validate_t012_decision_ledger
from marketlab.alpha_t012_outcomes import validate_t012_outcome_ledger
from marketlab.alpha_t012_preopen import (
    CALENDAR_SHA256 as T012_CALENDAR_SHA256,
)
from marketlab.alpha_t012_preopen import (
    FIRST_FEATURE_SESSION as T012_FIRST_FEATURE_SESSION,
)
from marketlab.alpha_trials import trial_state, validate_trial_ledger
from marketlab.calendar_snapshot import CalendarSnapshot
from marketlab.rm001_c002 import validate_forecast_ledger, validate_outcome_ledger
from marketlab.rm001_industry_timing import (
    START_OBSERVATION_DATE as INDUSTRY_START,
)
from marketlab.rm001_industry_timing import (
    industry_readiness_summary,
    validate_industry_source_ledger,
)
from marketlab.rm001_size_timing import (
    START_OBSERVATION_DATE as SIZE_START,
)
from marketlab.rm001_size_timing import (
    size_timing_summary,
    validate_size_source_ledger,
)

HEALTH_IST = ZoneInfo("Asia/Kolkata")
NSE_CASH_SESSION_CLOSE_IST = time(15, 30)
SC001_SOURCE_DECISION_CUTOFF_IST = time(18, 30)


def health_clock_markers(snapshot_utc: str) -> dict[str, str | bool]:
    """Use one real UTC instant for both exchange-close and source-due gates.

    A morning workflow run cannot claim today's source is stale. Market
    close (15:30 IST) is distinct from the SC001 evidence cutoff (18:30).
    """
    if not isinstance(snapshot_utc, str):
        raise TypeError("health snapshot timestamp must be a string")
    try:
        observed = datetime.fromisoformat(snapshot_utc)
    except ValueError as exc:
        raise ValueError("health snapshot UTC timestamp invalid") from exc
    if observed.tzinfo is None or observed.utcoffset() != timedelta(0):
        raise ValueError("health snapshot time must be explicitly UTC")
    ist = observed.astimezone(HEALTH_IST)
    local_clock = ist.time()
    return {
        "as_of_date": ist.date().isoformat(),
        "after_market_close": local_clock >= NSE_CASH_SESSION_CLOSE_IST,
        "sc001_source_cutoff_passed": local_clock >= SC001_SOURCE_DECISION_CUTOFF_IST,
    }


HEALTH_ID = "MARKETLAB-PROSPECTIVE-HEALTH-v1"
C002_START = date(2026, 10, 5)
T006_FEASIBILITY_START = date(2026, 9, 30)
T006_FEASIBILITY_REQUIRED_SESSIONS = 5


def _canonical_hash(payload: dict[str, Any]) -> str:
    unsigned = copy.deepcopy(payload)
    unsigned.pop("summary_sha256", None)
    return digest(unsigned)


def _count_records(payload: dict[str, Any]) -> int:
    for count_field, list_field in (
        ("decision_count", "decisions"),
        ("outcome_count", "outcomes"),
        ("entry_count", "entries"),
        ("record_count", "records"),
    ):
        if count_field in payload or list_field in payload:
            rows = payload.get(list_field, [])
            if not isinstance(rows, list):
                raise AlphaContractError(
                    f"prospective health expected list field: {list_field}"
                )
            declared = int(payload.get(count_field, len(rows)) or 0)
            if declared != len(rows):
                raise AlphaContractError(
                    f"prospective health count mismatch: {count_field}"
                )
            return len(rows)
    raise AlphaContractError("prospective health cannot infer record count")


def _latest_expected_session(
    calendar: CalendarSnapshot,
    *,
    as_of_date: date,
    after_market_close: bool,
) -> str | None:
    eligible = []
    for session in calendar.sessions:
        session_day = date.fromisoformat(session.session_date)
        if (
            session_day < as_of_date
            or session_day == as_of_date
            and after_market_close
        ):
            eligible.append(session.session_date)
    return max(eligible) if eligible else None


def _sc001_state(
    ledger: dict[str, Any],
    *,
    expected_session: str | None,
) -> dict[str, Any]:
    validate_source_ledger(ledger)
    eligible = [
        row
        for row in ledger["attempts"]
        if row.get("eligible_before_cutoff") is True
    ]
    eligible.sort(
        key=lambda row: (
            str(row["session_date"]),
            str(row["captured_at_utc"]),
            int(row["seq"]),
        )
    )
    distinct_sessions = sorted(
        {str(row["session_date"]) for row in eligible}
    )
    latest = distinct_sessions[-1] if distinct_sessions else None
    if expected_session is None:
        state = "NO_EXPECTED_SESSION"
    elif latest is None:
        state = "NO_ELIGIBLE_CAPTURE"
    elif latest == expected_session:
        state = "HEALTHY"
    elif latest < expected_session:
        state = "STALE"
    else:
        state = "AHEAD_OF_EXPECTED_CALENDAR"
    return {
        "state": state,
        "ledger_sha256": ledger["ledger_sha256"],
        "eligible_session_count": len(distinct_sessions),
        "latest_eligible_session": latest,
        "expected_latest_session": expected_session,
    }


def _sc002_state(ledger: dict[str, Any]) -> dict[str, Any]:
    validate_futures_source_ledger(ledger)
    attempts = ledger.get("attempts")
    if not isinstance(attempts, list):
        raise AlphaContractError("SC002 attempts must be a list")
    declared = int(ledger.get("attempt_count", len(attempts)) or 0)
    if declared != len(attempts):
        raise AlphaContractError("SC002 attempt count mismatch")
    ready_sessions = sorted(
        {
            str(row["session_date"])
            for row in attempts
            if row.get("futures", {}).get("status") == "READY"
        }
    )
    eligible_sessions = sorted(
        {
            str(row["session_date"])
            for row in attempts
            if row.get("eligible_before_cutoff") is True
        }
    )
    late_ready = sorted(set(ready_sessions) - set(eligible_sessions))
    if eligible_sessions:
        state = "SAME_DAY_FUTURES_TIMING_READY"
    elif ready_sessions:
        state = "BLOCKED_SAME_DAY_FUTURES_TIMING"
    else:
        state = "WAITING_FOR_FUTURES_SOURCE"
    return {
        "state": state,
        "ledger_sha256": ledger.get("ledger_sha256"),
        "attempt_count": len(attempts),
        "ready_session_count": len(ready_sessions),
        "eligible_before_1830_session_count": len(eligible_sessions),
        "late_ready_session_count": len(late_ready),
        "latest_ready_session": ready_sessions[-1] if ready_sessions else None,
    }


def _sc003_state(ledger: dict[str, Any]) -> dict[str, Any]:
    validate_sc003_ledger(ledger)
    summary = preopen_readiness_summary(ledger)
    return {
        "state": (
            "READY_FOR_SUCCESSOR_DESIGN"
            if summary["successor_preopen_design_ready"]
            else "WAITING_FOR_TIMING_EVIDENCE"
        ),
        "ledger_sha256": ledger["ledger_sha256"],
        "distinct_target_session_count": summary[
            "distinct_target_session_count"
        ],
        "ready_before_preopen_cutoff_session_count": summary[
            "distinct_ready_before_cutoff_session_count"
        ],
        "minimum_ready_sessions": summary[
            "minimum_ready_sessions_for_successor_design"
        ],
        "additional_ready_sessions_needed": summary[
            "additional_ready_sessions_needed"
        ],
    }


def _rm001_size_state(
    ledger: dict[str, Any],
    *,
    as_of_date: date,
) -> dict[str, Any]:
    validate_size_source_ledger(ledger)
    summary = size_timing_summary(ledger)
    if as_of_date < SIZE_START:
        state = "BEFORE_FROZEN_START"
    elif summary["prospective_size_source_timing_ready"]:
        state = "READY_FOR_PROSPECTIVE_SIZE_USE_DESIGN"
    else:
        state = "WAITING_FOR_SIZE_TIMING_EVIDENCE"
    return {
        "state": state,
        "start_date": SIZE_START.isoformat(),
        "ledger_sha256": ledger["ledger_sha256"],
        "distinct_target_session_count": summary[
            "distinct_target_session_count"
        ],
        "ready_before_cutoff_session_count": summary[
            "distinct_ready_before_cutoff_session_count"
        ],
        "minimum_ready_sessions": summary[
            "minimum_ready_sessions_for_prospective_size"
        ],
        "additional_ready_sessions_needed": summary[
            "additional_ready_sessions_needed"
        ],
        "prospective_size_source_timing_ready": summary[
            "prospective_size_source_timing_ready"
        ],
        "prospective_size_use_enabled": summary[
            "prospective_size_use_enabled"
        ],
    }


def _rm001_industry_state(
    ledger: dict[str, Any],
    *,
    as_of_date: date,
) -> dict[str, Any]:
    validate_industry_source_ledger(ledger)
    summary = industry_readiness_summary(ledger)
    if as_of_date < INDUSTRY_START:
        state = "BEFORE_FROZEN_START"
    elif summary["prospective_industry_source_ready"]:
        state = "READY_FOR_INDUSTRY_FACTOR_DESIGN"
    else:
        state = "WAITING_FOR_INDUSTRY_TIMING_EVIDENCE"
    return {
        "state": state,
        "start_date": INDUSTRY_START.isoformat(),
        "ledger_sha256": ledger["ledger_sha256"],
        "ready_before_cutoff_session_count": summary[
            "ready_before_cutoff_session_count"
        ],
        "minimum_ready_sessions": summary[
            "minimum_ready_sessions_for_factor_design"
        ],
        "additional_ready_sessions_needed": summary[
            "additional_ready_sessions_needed"
        ],
        "prospective_industry_source_ready": summary[
            "prospective_industry_source_ready"
        ],
        "industry_factor_enabled": summary["industry_factor_enabled"],
        "historical_backfill_allowed": summary[
            "historical_backfill_allowed"
        ],
    }


def _project_t004_first_possible_session(
    calendar: CalendarSnapshot,
    *,
    readiness: dict[str, Any],
) -> dict[str, Any] | None:
    if readiness.get("state") != "DELIVERY_SOURCE_WARMUP_BLOCKED":
        return None
    warmup = readiness.get("delivery_warmup")
    if not isinstance(warmup, dict):
        raise AlphaContractError("T004 warmup projection requires readiness details")
    needed = int(warmup.get("additional_clean_prior_sessions_needed") or 0)
    if needed <= 0:
        raise AlphaContractError("T004 warmup projection requires positive remaining sessions")

    session_date = str(readiness.get("session_date") or "")
    sessions = [session.session_date for session in calendar.sessions]
    if session_date not in sessions:
        return {
            "state": "CALENDAR_SESSION_NOT_FOUND",
            "readiness_session": session_date,
            "additional_clean_prior_sessions_needed": needed,
            "projected_first_possible_decision_session": None,
            "assumption": "ALL_SUBSEQUENT_REQUIRED_DELIVERY_SESSIONS_CLEAN",
            "guaranteed": False,
        }
    index = sessions.index(session_date)
    target = index + needed
    projected = sessions[target] if target < len(sessions) else None
    return {
        "state": (
            "PROJECTED"
            if projected is not None
            else "CALENDAR_RANGE_INSUFFICIENT"
        ),
        "readiness_session": session_date,
        "additional_clean_prior_sessions_needed": needed,
        "projected_first_possible_decision_session": projected,
        "assumption": "ALL_SUBSEQUENT_REQUIRED_DELIVERY_SESSIONS_CLEAN",
        "guaranteed": False,
    }


def _t006_source_feasibility(
    calendar: CalendarSnapshot,
    ledger: dict[str, Any],
) -> dict[str, Any]:
    validate_futures_source_ledger(ledger)
    sessions = [
        session.session_date
        for session in calendar.sessions
        if date.fromisoformat(session.session_date) >= T006_FEASIBILITY_START
    ][:T006_FEASIBILITY_REQUIRED_SESSIONS]
    if len(sessions) < T006_FEASIBILITY_REQUIRED_SESSIONS:
        raise AlphaContractError(
            "T006 source-feasibility calendar lacks required evidence sessions"
        )

    classifications = []
    eligible_count = 0
    late_ready_count = 0
    observed_not_ready_count = 0
    no_observation_count = 0

    attempts = ledger.get("attempts")
    if not isinstance(attempts, list):
        raise AlphaContractError("SC002 attempts must be a list")

    for session_date in sessions:
        rows = [
            row
            for row in attempts
            if str(row.get("session_date") or "") == session_date
        ]
        if any(row.get("eligible_before_cutoff") is True for row in rows):
            classification = "ELIGIBLE_BEFORE_CUTOFF"
            eligible_count += 1
        elif any(
            row.get("futures", {}).get("status") == "READY"
            for row in rows
        ):
            classification = "READY_AFTER_CUTOFF"
            late_ready_count += 1
        elif rows:
            classification = "OBSERVED_NOT_READY"
            observed_not_ready_count += 1
        else:
            classification = "NO_OBSERVATION"
            no_observation_count += 1
        classifications.append(
            {
                "session_date": session_date,
                "classification": classification,
                "attempt_count": len(rows),
                "earliest_ready_capture_utc": min(
                    (
                        str(row["captured_at_utc"])
                        for row in rows
                        if row.get("futures", {}).get("status") == "READY"
                    ),
                    default=None,
                ),
            }
        )

    if eligible_count > 0:
        state = "TIMING_FEASIBLE"
    elif late_ready_count == T006_FEASIBILITY_REQUIRED_SESSIONS:
        state = "TIMING_INFEASIBLE_FOR_FROZEN_T006"
    else:
        state = "ACCUMULATING_EVIDENCE"

    return {
        "state": state,
        "start_session": T006_FEASIBILITY_START.isoformat(),
        "required_session_count": T006_FEASIBILITY_REQUIRED_SESSIONS,
        "expected_sessions": sessions,
        "eligible_before_cutoff_session_count": eligible_count,
        "ready_after_cutoff_session_count": late_ready_count,
        "observed_not_ready_session_count": observed_not_ready_count,
        "no_observation_session_count": no_observation_count,
        "session_classifications": classifications,
        "source_ledger_sha256": ledger.get("ledger_sha256"),
        "alpha_or_return_outcomes_opened": False,
    }


def _trial_state(
    *,
    decision_ledger: dict[str, Any],
    outcome_ledger: dict[str, Any],
    horizons: tuple[int, ...],
    blocked_reason: str | None = None,
    warning_if_empty: str | None = None,
) -> dict[str, Any]:
    """Count outcome artifacts by their frozen decision/horizon identity.

    One decision can have several recorded horizons. Maturity here means a
    recorded outcome, not a valid paired IC or a completed primary assessment.
    """
    decisions = _count_records(decision_ledger)
    outcomes = _count_records(outcome_ledger)
    decision_sessions: set[str] = set()
    for row in decision_ledger["decisions"]:
        session = row.get("session_date")
        if not isinstance(session, str) or not session or session in decision_sessions:
            raise AlphaContractError("prospective trial decision identity is invalid or duplicated")
        decision_sessions.add(session)
    seen: set[tuple[str, int]] = set()
    by_horizon = {horizon: 0 for horizon in horizons}
    for row in outcome_ledger["outcomes"]:
        session = row.get("decision_session")
        horizon = row.get("horizon_sessions")
        if not isinstance(session, str) or session not in decision_sessions:
            raise AlphaContractError("prospective trial outcome has no matching decision")
        if type(horizon) is not int or horizon not in by_horizon:
            raise AlphaContractError("prospective trial outcome horizon is not registered")
        key = (session, horizon)
        if key in seen:
            raise AlphaContractError("prospective trial outcome identity is duplicated")
        seen.add(key)
        by_horizon[horizon] += 1
    decisions_with_outcomes = len({session for session, _ in seen})
    if decisions:
        state = "ACTIVE"
    elif blocked_reason:
        state = blocked_reason
    elif warning_if_empty:
        state = warning_if_empty
    else:
        state = "WAITING_FOR_FIRST_DECISION"
    return {
        "state": state,
        "decision_count": decisions,
        "outcome_count": outcomes,
        "outcome_count_unit": "decision_session_horizon_pairs",
        "decisions_with_outcomes": decisions_with_outcomes,
        "outcome_count_by_horizon": {
            str(horizon): count for horizon, count in by_horizon.items()
        },
        "mature_outcome_fraction": (
            None if decisions == 0 else decisions_with_outcomes / decisions
        ),
        "mature_outcome_fraction_basis": "decisions_with_any_recorded_horizon / decision_count",
        "mature_outcome_fraction_by_horizon": {
            str(horizon): None if decisions == 0 else count / decisions
            for horizon, count in by_horizon.items()
        },
        "decision_ledger_sha256": decision_ledger.get("ledger_sha256"),
        "outcome_ledger_sha256": outcome_ledger.get("ledger_sha256"),
    }


def _c002_state(
    *,
    forecast_ledger: dict[str, Any],
    outcome_ledger: dict[str, Any],
    as_of_date: date,
) -> dict[str, Any]:
    validate_forecast_ledger(forecast_ledger)
    validate_outcome_ledger(outcome_ledger)
    forecasts = len(forecast_ledger["entries"])
    sealed = sum(
        row.get("status") == "SEALED"
        for row in forecast_ledger["entries"]
    )
    outcomes = len(outcome_ledger["entries"])
    scored = sum(
        row.get("status") == "SCORED"
        for row in outcome_ledger["entries"]
    )
    if as_of_date < C002_START:
        state = "BEFORE_FROZEN_START"
    elif sealed == 0:
        state = "WAITING_FOR_FIRST_FORECAST"
    elif scored < 20:
        state = "PROSPECTIVE_ACCUMULATION"
    else:
        state = "PRIMARY_SAMPLE_MINIMUM_REACHED"
    return {
        "state": state,
        "start_date": C002_START.isoformat(),
        "forecast_entry_count": forecasts,
        "sealed_forecast_count": sealed,
        "outcome_entry_count": outcomes,
        "scored_outcome_count": scored,
        "minimum_evaluated_dates": 20,
        "forecast_ledger_sha256": forecast_ledger["ledger_sha256"],
        "outcome_ledger_sha256": outcome_ledger["ledger_sha256"],
    }


def _t012_state(
    *,
    calendar: CalendarSnapshot,
    trial_ledger: dict[str, Any],
    decision_ledger: dict[str, Any],
    outcome_ledger: dict[str, Any],
) -> dict[str, Any]:
    """Read actual T012 registration, distinct from SC003 readiness."""
    validate_trial_ledger(trial_ledger)
    validate_t012_decision_ledger(decision_ledger)
    validate_t012_outcome_ledger(outcome_ledger)
    state = trial_state(trial_ledger, "AE001-T012")
    registration = state["registration"]
    protocol = registration["payload"]
    if protocol.get("status") != "FROZEN_BEFORE_FIRST_ELIGIBLE_PREOPEN_DECISION":
        raise AlphaContractError("T012 health requires frozen registration")
    if protocol.get("earliest_feature_session") != T012_FIRST_FEATURE_SESSION:
        raise AlphaContractError("T012 health first feature date mismatch")
    if protocol.get("calendar_sha256") != T012_CALENDAR_SHA256:
        raise AlphaContractError("T012 health trial calendar source drift")
    if calendar.sha256 != T012_CALENDAR_SHA256:
        raise AlphaContractError("T012 health snapshot calendar source drift")
    if protocol.get("live_capital_allowed") is not False:
        raise AlphaContractError("T012 health cannot permit live capital")

    available = sum(
        session.session_date >= T012_FIRST_FEATURE_SESSION
        for session in calendar.sessions
    )
    count = decision_ledger["decision_count"]
    outcomes = outcome_ledger["outcomes"]
    primary = next(
        (event for event in state["results"]
         if event["payload"].get("result_kind") == "PRIMARY_5D"),
        None,
    )
    if primary is not None:
        status = "PRIMARY_ASSESSED"
    elif outcomes:
        status = "PROSPECTIVE_OUTCOMES_ACCUMULATING"
    elif count:
        status = "PROSPECTIVE_DECISIONS_ACCUMULATING"
    else:
        status = "PREREGISTERED_AWAITING_FIRST_DECISION"
    shortfall = max(0, 60 - available)
    return {
        "state": status,
        "trial_id": "AE001-T012",
        "trial_registered": True,
        "trial_registration_event_sha256": registration["event_sha256"],
        "first_eligible_feature_session": T012_FIRST_FEATURE_SESSION,
        "decision_count": count,
        "decision_ledger_sha256": decision_ledger["ledger_sha256"],
        "outcome_count": outcome_ledger["outcome_count"],
        "outcome_ledger_sha256": outcome_ledger["ledger_sha256"],
        "h1_outcome_count": sum(row["horizon_sessions"] == 1 for row in outcomes),
        "h5_outcome_count": sum(row["horizon_sessions"] == 5 for row in outcomes),
        "minimum_primary_decisions": 60,
        "minimum_valid_paired_ic_sessions": 50,
        "primary_assessed": primary is not None,
        "primary_status": None if primary is None else primary["payload"].get("status"),
        "calendar_last_session": calendar.sessions[-1].session_date,
        "frozen_calendar_max_possible_feature_sessions": available,
        "calendar_minimum_60_session_shortfall": shortfall,
        "forward_only_calendar_extension_required": shortfall > 0,
        "forward_calendar_extension_not_backfillable": True,
        "source_readiness_not_equivalent_to_prediction": True,
        "live_capital_allowed": False,
    }


def build_prospective_health_summary(
    *,
    as_of_date: str,
    after_market_close: bool,
    calendar: CalendarSnapshot,
    sc001_ledger: dict[str, Any],
    sc002_ledger: dict[str, Any],
    sc003_ledger: dict[str, Any],
    rm001_sc001_size_ledger: dict[str, Any],
    rm001_sc002_industry_ledger: dict[str, Any],
    t004_decision_ledger: dict[str, Any],
    t004_outcome_ledger: dict[str, Any],
    t004_readiness: dict[str, Any],
    t006_decision_ledger: dict[str, Any],
    t006_outcome_ledger: dict[str, Any],
    c002_forecast_ledger: dict[str, Any],
    c002_outcome_ledger: dict[str, Any],
    h024_summary: dict[str, Any],
    sc001_source_cutoff_passed: bool | None = None,
    t012_trial_ledger: dict[str, Any] | None = None,
    t012_decision_ledger: dict[str, Any] | None = None,
    t012_outcome_ledger: dict[str, Any] | None = None,
) -> dict[str, Any]:
    # Preserve old retrospective callers while allowing realtime producers
    # to distinguish NSE 15:30 close from the actual 18:30 SC001 deadline.
    if type(after_market_close) is not bool:
        raise TypeError("after_market_close must be boolean")
    if sc001_source_cutoff_passed is None:
        source_cutoff_passed = after_market_close
    elif type(sc001_source_cutoff_passed) is bool:
        source_cutoff_passed = sc001_source_cutoff_passed
    else:
        raise TypeError("SC001 source cutoff state must be boolean")
    if source_cutoff_passed and not after_market_close:
        raise AlphaContractError("source cutoff cannot pass before exchange market close")
    day = date.fromisoformat(as_of_date)
    expected_session = _latest_expected_session(
        calendar,
        as_of_date=day,
        after_market_close=source_cutoff_passed,
    )
    sc001 = _sc001_state(
        sc001_ledger,
        expected_session=expected_session,
    )
    sc002 = _sc002_state(sc002_ledger)
    sc003 = _sc003_state(sc003_ledger)
    preopen_successor = preopen_successor_readiness(
        sc003_ledger,
        calendar=calendar,
    )
    rm001_size = _rm001_size_state(
        rm001_sc001_size_ledger,
        as_of_date=day,
    )
    rm001_industry = _rm001_industry_state(
        rm001_sc002_industry_ledger,
        as_of_date=day,
    )

    validate_t004_readiness(t004_readiness)
    t004_decisions = _count_records(t004_decision_ledger)
    if t004_decisions:
        t004 = _trial_state(
            decision_ledger=t004_decision_ledger,
            outcome_ledger=t004_outcome_ledger,
            horizons=T004_HORIZONS,
        )
    else:
        readiness_state = str(t004_readiness["state"])
        if readiness_state == "DELIVERY_SOURCE_WARMUP_BLOCKED":
            t004 = _trial_state(
                decision_ledger=t004_decision_ledger,
                outcome_ledger=t004_outcome_ledger,
                horizons=T004_HORIZONS,
                blocked_reason="DELIVERY_SOURCE_WARMUP_BLOCKED",
            )
        elif readiness_state == "SESSION_EXCLUDED":
            t004 = _trial_state(
                decision_ledger=t004_decision_ledger,
                outcome_ledger=t004_outcome_ledger,
                horizons=T004_HORIZONS,
                warning_if_empty="LATEST_ELIGIBLE_SESSION_EXCLUDED",
            )
        elif readiness_state in {"SEALED", "ALREADY_SEALED"}:
            raise AlphaContractError(
                "T004 readiness says sealed but decision ledger is empty"
            )
        else:
            t004 = _trial_state(
                decision_ledger=t004_decision_ledger,
                outcome_ledger=t004_outcome_ledger,
                horizons=T004_HORIZONS,
                warning_if_empty="WAITING_FOR_FIRST_DECISION",
            )
    t004["readiness_sha256"] = t004_readiness["readiness_sha256"]
    t004["latest_readiness_session"] = t004_readiness["session_date"]
    t004["readiness_state"] = t004_readiness["state"]
    t004_projection = _project_t004_first_possible_session(
        calendar,
        readiness=t004_readiness,
    )
    if t004_projection is not None:
        t004["eligibility_projection"] = t004_projection
    if t004_readiness["state"] == "DELIVERY_SOURCE_WARMUP_BLOCKED":
        warmup = t004_readiness["delivery_warmup"]
        t004["delivery_warmup"] = {
            "blocking_sessions": warmup["blocking_sessions"],
            "consecutive_clean_prior_sessions": warmup[
                "consecutive_clean_prior_sessions"
            ],
            "additional_clean_prior_sessions_needed": warmup[
                "additional_clean_prior_sessions_needed"
            ],
            "required_prior_sessions": warmup["required_prior_sessions"],
        }

    t006_feasibility = _t006_source_feasibility(calendar, sc002_ledger)
    t006_block = None
    if t006_feasibility["state"] == "TIMING_INFEASIBLE_FOR_FROZEN_T006":
        t006_block = "BLOCKED_BY_CONFIRMED_SC002_TIMING_INFEASIBILITY"
    elif sc002["eligible_before_1830_session_count"] == 0:
        t006_block = "BLOCKED_BY_SC002_SAME_DAY_FUTURES_TIMING"
    t006 = _trial_state(
        decision_ledger=t006_decision_ledger,
        outcome_ledger=t006_outcome_ledger,
        horizons=T006_HORIZONS,
        blocked_reason=t006_block,
    )
    t006["source_timing_feasibility"] = t006_feasibility

    t012_inputs = (t012_trial_ledger, t012_decision_ledger, t012_outcome_ledger)
    if all(ledger is None for ledger in t012_inputs):
        t012 = None
    elif all(ledger is not None for ledger in t012_inputs):
        t012 = _t012_state(
            calendar=calendar,
            trial_ledger=t012_trial_ledger,
            decision_ledger=t012_decision_ledger,
            outcome_ledger=t012_outcome_ledger,
        )
    else:
        raise AlphaContractError("T012 health requires all three canonical ledgers")

    c002 = _c002_state(
        forecast_ledger=c002_forecast_ledger,
        outcome_ledger=c002_outcome_ledger,
        as_of_date=day,
    )

    h024_primary = str(
        h024_summary.get("primary_classification") or "UNKNOWN"
    )
    h024 = {
        "state": h024_primary,
        "current_primary_event_count": int(
            h024_summary.get("current_primary_event_count") or 0
        ),
        "market_data_cutoff_session": h024_summary.get(
            "market_data_cutoff_session"
        ),
        "summary_sha256": h024_summary.get("summary_sha256"),
    }

    blockers = []
    if sc001["state"] == "STALE":
        blockers.append("SC001_STALE")
    if sc002["state"] == "BLOCKED_SAME_DAY_FUTURES_TIMING":
        blockers.append("SC002_SAME_DAY_FUTURES_TIMING")
    if t004["state"] == "DELIVERY_SOURCE_WARMUP_BLOCKED":
        blockers.append("T004_DELIVERY_WARMUP")
    if t006["state"].startswith("BLOCKED_"):
        blockers.append("T006_SOURCE_TIMING")
    if t012 is not None and t012["forward_only_calendar_extension_required"]:
        blockers.append("T012_FUTURE_CALENDAR_EXTENSION_REQUIRED")

    summary: dict[str, Any] = {
        "schema_version": 1,
        "health_id": HEALTH_ID,
        "as_of_date": day.isoformat(),
        "after_market_close": after_market_close,
        "sc001_source_cutoff_passed": source_cutoff_passed,
        "calendar_version": calendar.version,
        "calendar_sha256": calendar.sha256,
        "latest_expected_market_session": expected_session,
        "components": {
            "SC001": sc001,
            "SC002": sc002,
            "SC003": sc003,
            "T005_PREOPEN_SUCCESSOR": preopen_successor,
            "RM001_SC001_SIZE": rm001_size,
            "RM001_SC002_INDUSTRY": rm001_industry,
            "T004": t004,
            "T006": t006,
            "RM001_C002": c002,
            "H024": h024,
        },
        "blockers": blockers,
        "blocker_count": len(blockers),
        "live_capital_allowed": False,
    }
    if t012 is not None:
        summary["components"]["T012"] = t012
    summary["summary_sha256"] = _canonical_hash(summary)
    return summary
