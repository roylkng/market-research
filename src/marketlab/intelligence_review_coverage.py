"""Read source-bound assisted reviews without changing the source acceptance ledger.

Every received row remains in its snapshot denominator. A routing family is only
metadata. Matching source bytes and a named review establish custody, not truth,
independent review, forecast validation or a stock recommendation.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

from marketlab.company_change import canonical_hash, timestamp
from marketlab.company_change_news import route

SCHEMA = "assisted-announcement-review-manifest-v1"
IST = timezone(timedelta(hours=5, minutes=30))
GENERIC_SUBJECTS = {"general updates", "updates"}


def _attachment_url(value: object) -> str | None:
    """NSE uses '-' for absent attachments. Preserve the row, not a false URL."""
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parts = urlsplit(value)
        return value if parts.scheme in {"http", "https"} and parts.netloc else None
    except ValueError:
        return None


def _blob(repo: Path, reference: dict) -> tuple[bytes, str]:
    if not isinstance(reference, dict):
        raise TypeError("Source reference must be an object")
    relative = reference.get("path")
    if not isinstance(relative, str) or not relative:
        raise ValueError("Source reference requires a repository path")
    path = (repo / relative).resolve()
    if not path.is_relative_to(repo.resolve()):
        raise ValueError("Source reference leaves the repository")
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != reference.get("sha256"):
        raise ValueError("Source byte hash differs: " + relative)
    return raw, relative


def _published(row: dict) -> datetime:
    return datetime.strptime(row["exchdisstime"], "%d-%b-%Y %H:%M:%S").replace(tzinfo=IST)


def _sequence(row: dict) -> str | None:
    value = row.get("seq_id")
    if isinstance(value, str) and value.strip():
        return value
    if type(value) is int:
        return str(value)
    return None


def _review(repo: Path, proposal: dict, row: dict, feed_time: datetime,
            manifest_time: datetime, cutoff: datetime) -> dict:
    if not isinstance(proposal, dict):
        raise TypeError("Review must be an object")
    expected = {"seq_id": _sequence(row), "symbol": row.get("symbol"),
                "isin": row.get("sm_isin"), "url": row.get("attchmntFile"),
                "row_sha256": canonical_hash(row)}
    if any(not isinstance(value, str) or not value.strip() for value in expected.values()) or any(
            proposal.get(key) != value for key, value in expected.items()):
        raise ValueError("Review identity or full exchange-row hash differs")
    if _attachment_url(expected["url"]) is None:
        raise ValueError("Review requires an actual HTTP attachment URL")
    if proposal.get("status") != "ASSISTED_ORIGINAL_REVIEW":
        raise ValueError("Review must declare assisted original-document scope")
    reviewer = proposal.get("reviewer")
    if not isinstance(reviewer, str) or not reviewer.strip():
        raise ValueError("Review needs a named attestation")
    original, original_path = _blob(repo, proposal["original"])
    if not original:
        raise ValueError("Original is empty")
    review_bytes, review_path = _blob(repo, proposal["review"])
    if not review_bytes.strip():
        raise ValueError("Review record is empty")
    acquisition_raw, acquisition_path = _blob(repo, proposal["original"]["receipt"])
    acquisition = json.loads(acquisition_raw)
    if (acquisition.get("status") != 200
            or acquisition.get("sha256") != proposal["original"]["sha256"]
            or acquisition.get("requested_url") != expected["url"]
            or acquisition.get("bytes") != len(original)):
        raise ValueError("Original acquisition receipt differs from URL or retained bytes")
    acquired = timestamp(proposal["original"]["captured_at_utc"])
    if acquired != timestamp(acquisition["captured_at_utc"]):
        raise ValueError("Original capture clock differs from acquisition receipt")
    reviewed = timestamp(proposal["review"]["recorded_at_utc"])
    published = _published(row)
    if not published <= acquired <= reviewed <= manifest_time < cutoff:
        raise ValueError("Original, review and manifest clocks are inconsistent")
    if not published <= feed_time <= reviewed:
        raise ValueError("Publication, feed capture and review clocks are inconsistent")
    for key in ("next_observation", "research_effect"):
        if not isinstance(proposal.get(key), str) or not proposal[key].strip():
            raise ValueError("Review requires explicit " + key)
    return {**expected, "reviewer": reviewer, "original_path": original_path,
            "original_sha256": proposal["original"]["sha256"],
            "original_acquisition_receipt": acquisition_path,
            "source_acquired_at_utc": acquired.isoformat(), "review_path": review_path,
            "review_sha256": proposal["review"]["sha256"],
            "review_recorded_at_utc": reviewed.isoformat(),
            "dissemination_to_review_seconds": (reviewed - published).total_seconds(),
            "research_effect": proposal["research_effect"],
            "next_observation": proposal["next_observation"],
            "identity_note": proposal.get("identity_note", "Only the original feed identity is bound. Current security identity is not established by this projection."),
            "current_security_identity_verified_by_projection": False,
            "price_or_forecast_join_performed": False,
            "classification": "ASSISTED_REVIEW_CUSTODY_CHECKED_NOT_INDEPENDENT_TRUTH"}


def _latest_snapshot_lineage(snapshots: list[dict]) -> dict:
    """Match validated reviews to an unchanged row in the latest response.

    Original snapshot counts and attestation clocks remain unchanged. A match is
    evidence lineage, not a new reading or an intraday knowledge reconstruction.
    Full row equality intentionally rejects even a metadata-only source revision.
    """
    result = {"schema": "assisted-review-latest-response-lineage-v1",
              "status": "NO_RETAINED_RESPONSE", "rows": [],
              "snapshot_counts_rewritten": False, "review_clocks_rewritten": False,
              "point_in_time_reconstruction": False,
              "semantic_accuracy_independently_verified": False}
    if not snapshots:
        return result
    captures = {s["feed_sha256"]: max(timestamp(c["captured_at_utc"])
                for c in s["capture_occurrences"]) for s in snapshots}
    latest_time = max(captures.values())
    candidates = [s for s in snapshots if captures[s["feed_sha256"]] == latest_time]
    if len(candidates) != 1:
        result.update(status="AMBIGUOUS_LATEST_CAPTURE",
                      candidate_feed_sha256s=sorted(s["feed_sha256"] for s in candidates))
        return result
    latest = candidates[0]
    prior_rows = {}
    for snapshot in snapshots:
        if snapshot["feed_sha256"] == latest["feed_sha256"]:
            continue
        # Only an earlier retained response can supply review lineage.
        if timestamp(snapshot["feed_captured_at_utc"]) >= latest_time:
            continue
        for row in snapshot["rows"]:
            if row["reviews"]:
                prior_rows.setdefault(row["row_sha256"], []).append((snapshot, row))
    hashes = Counter(row["row_sha256"] for row in latest["rows"])
    sequences = Counter(row["event_id"] for row in latest["rows"])
    for row in latest["rows"]:
        links = []
        unique = (row["event_id"] is not None and hashes[row["row_sha256"]] == 1
                  and sequences[row["event_id"]] == 1)
        if unique:
            for snapshot, prior in prior_rows.get(row["row_sha256"], []):
                for review in prior["reviews"]:
                    links.append({"source_feed_sha256": snapshot["feed_sha256"],
                        "source_feed_path": snapshot["feed_path"],
                        "review_path": review["review_path"],
                        "review_sha256": review["review_sha256"],
                        "reviewer": review["reviewer"],
                        "original_sha256": review["original_sha256"],
                        "review_recorded_at_utc": review["review_recorded_at_utc"],
                        "source_acquired_at_utc": review["source_acquired_at_utc"],
                        "review_predates_latest_capture":
                            timestamp(review["review_recorded_at_utc"]) <= latest_time})
        direct = bool(row["reviews"])
        covered = unique and (direct or bool(links))
        result["rows"].append({"event_id": row["event_id"], "symbol": row["symbol"],
            "row_sha256": row["row_sha256"], "source_url": row["source_url"],
            "unique_row_and_sequence": unique,
            "direct_review_in_latest_response": direct,
            "matched_earlier_response_review_links": links,
            "has_source_bound_review": covered,
            "state": ("DIRECT_ASSISTED_REVIEW" if covered and direct else
                      "EXACT_ROW_MATCH_TO_REVIEWED_EARLIER_RESPONSE" if covered else
                      "AMBIGUOUS_LATEST_ROW" if not unique else row["state"])})
    rows = result["rows"]
    covered = sum(row["has_source_bound_review"] for row in rows)
    result.update(status="LOADED", feed_sha256=latest["feed_sha256"],
        feed_path=latest["feed_path"], latest_capture_at_utc=latest_time.isoformat(),
        counts={"received_rows": len(rows),
            "directly_reviewed_rows": sum(row["direct_review_in_latest_response"]
                                          and row["unique_row_and_sequence"] for row in rows),
            "additional_rows_matched_to_earlier_response_reviews": sum(
                row["has_source_bound_review"] and not row["direct_review_in_latest_response"]
                for row in rows),
            "rows_with_source_bound_review": covered,
            "unreviewed_rows": len(rows) - covered,
            "unreviewed_original_url_present": sum(not row["has_source_bound_review"]
                and row["source_url"] is not None for row in rows),
            "original_url_missing": sum(row["source_url"] is None for row in rows),
            "ambiguous_rows": sum(not row["unique_row_and_sequence"] for row in rows)},
        limits="Exact full-row matches reuse existing review lineage without a new review attestation. Changed rows and ambiguous identities receive no carried review. Attachment URLs are not re-fetched by lineage matching. This is date-bounded research coverage, not information known at the latest feed capture, economic-event deduplication or investment validation.")
    return result


def build_review_coverage(repo: Path, as_of: date) -> dict:
    """Project explicit manifests. Bad reviews stay visible and do not erase rows.

    Identical feed hashes share a denominator across manifests. Different response
    snapshots remain separate because their overlapping rows are not independent.
    Historical display is date-bounded, not an intraday information reconstruction.
    """
    cutoff = datetime.combine(as_of + timedelta(days=1), time(), IST)
    snapshots, manifests = {}, []
    paths = sorted((repo / "research/integrated").rglob("event_review_manifest.json"))
    for path in paths:
        receipt = {"path": str(path.relative_to(repo)), "status": "REJECTED", "errors": []}
        manifests.append(receipt)
        try:
            raw = path.read_bytes()
            receipt["sha256"] = hashlib.sha256(raw).hexdigest()
            manifest = json.loads(raw)
            if not isinstance(manifest, dict) or manifest.get("schema") != SCHEMA:
                raise ValueError("Unsupported assisted-review manifest")
            recorded = timestamp(manifest["recorded_at_utc"])
            receipt["recorded_at_utc"] = recorded.isoformat()
            if recorded >= cutoff:
                receipt["status"] = "AFTER_AS_OF"
                continue
            feed_raw, feed_path = _blob(repo, manifest["feed"])
            acquisition_raw, acquisition_path = _blob(repo, manifest["feed"]["receipt"])
            acquisition = json.loads(acquisition_raw)
            feed_sha = hashlib.sha256(feed_raw).hexdigest()
            if (acquisition.get("sha256") != feed_sha or acquisition.get("status") != 200
                    or acquisition.get("bytes") != len(feed_raw)):
                raise ValueError("Feed acquisition receipt does not bind successful source bytes")
            captured = timestamp(acquisition["captured_at_utc"])
            if captured > recorded:
                raise ValueError("Manifest predates feed capture")
            feed = json.loads(feed_raw)
            if not isinstance(feed, list) or any(not isinstance(row, dict) for row in feed):
                raise ValueError("Exchange response must contain object rows")
            receipt["received_rows"] = len(feed)
            # Validate canonical row hashes before admitting a snapshot. A malformed
            # payload must not leave a partial snapshot that fails outside this guard.
            row_hashes = [canonical_hash(row) for row in feed]
            if feed_sha not in snapshots:
                snapshots[feed_sha] = {"feed_path": feed_path, "feed_sha256": feed_sha,
                    "feed_acquisition_receipt": acquisition_path,
                    "feed_captured_at_utc": captured.isoformat(), "_rows": feed,
                    "_reviews": {}, "manifest_paths": [], "review_errors": [],
                    "capture_occurrences": [], "duplicate_review_attestations": 0}
            snapshot = snapshots[feed_sha]
            occurrence = {"receipt_path": acquisition_path,
                          "receipt_sha256": manifest["feed"]["receipt"]["sha256"],
                          "captured_at_utc": captured.isoformat()}
            if occurrence not in snapshot["capture_occurrences"]:
                snapshot["capture_occurrences"].append(occurrence)
            snapshot["feed_captured_at_utc"] = min(
                item["captured_at_utc"] for item in snapshot["capture_occurrences"])
            snapshot["feed_acquisition_receipt"] = min(
                snapshot["capture_occurrences"], key=lambda item: item["captured_at_utc"])["receipt_path"]
            snapshot["manifest_paths"].append(receipt["path"])
            if not isinstance(manifest.get("reviews"), list):
                raise TypeError("Manifest reviews must be an array")
            row_index = {}
            for index, row_hash in enumerate(row_hashes):
                row_index.setdefault(row_hash, []).append(index)
            sequence_counts = Counter(_sequence(row) for row in feed)
            for index, proposal in enumerate(manifest["reviews"]):
                try:
                    matches = row_index.get(proposal.get("row_sha256"), [])
                    if len(matches) != 1:
                        raise ValueError("Review does not identify exactly one retained row")
                    row_number = matches[0]
                    row = feed[row_number]
                    if sequence_counts[_sequence(row)] != 1:
                        raise ValueError("Ambiguous exchange sequence in received snapshot")
                    review = _review(repo, proposal, row, captured, recorded, cutoff)
                    reviews = snapshot["_reviews"].setdefault(row_number, {})
                    attestation = {key: value for key, value in review.items() if key not in {
                        "original_path", "original_acquisition_receipt", "review_path",
                        "source_acquired_at_utc"}}
                    identity = canonical_hash(attestation)
                    if identity in reviews:
                        snapshot["duplicate_review_attestations"] += 1
                    else:
                        reviews[identity] = review
                except (ValueError, TypeError, KeyError, AttributeError, OSError) as error:
                    issue = {"manifest_path": receipt["path"], "review_index": index,
                             "reason": str(error)}
                    receipt["errors"].append(issue)
                    snapshot["review_errors"].append(issue)
            receipt["status"] = "PARTIALLY_LOADED" if receipt["errors"] else "LOADED"
        except (ValueError, TypeError, KeyError, AttributeError, OSError) as error:
            receipt["errors"].append({"reason": str(error)})

    output = []
    for snapshot in snapshots.values():
        rows = []
        for index, row in enumerate(snapshot.pop("_rows")):
            reviews = list(snapshot["_reviews"].get(index, {}).values())
            issues = [key for key in ("symbol", "sm_isin", "desc", "attchmntFile", "exchdisstime")
                      if row.get(key) is not None and not isinstance(row.get(key), str)]
            subject = row.get("desc") if isinstance(row.get("desc"), str) else ""
            reported_url = row.get("attchmntFile")
            url = _attachment_url(reported_url)
            state = "ASSISTED_ORIGINAL_REVIEW" if reviews else (
                "ORIGINAL_URL_MISSING" if url is None
                else "UNREVIEWED_ORIGINAL_AVAILABLE")
            try:
                published = _published(row).isoformat()
            except (KeyError, TypeError, ValueError):
                published = None
            rows.append({"row_index_zero_based": index, "row_sha256": canonical_hash(row),
                "event_id": "NSE-" + _sequence(row) if _sequence(row) is not None else None,
                "symbol": row.get("symbol") if isinstance(row.get("symbol"), str) else None,
                "isin": row.get("sm_isin") if isinstance(row.get("sm_isin"), str) else None,
                "invalid_scalar_metadata_fields": issues,
                "exchange_subject": subject, "source_url": url,
                "reported_attachment_value": reported_url if isinstance(reported_url, str) else None,
                "disseminated_at_ist": published, "metadata_family": route(subject),
                "metadata_family_is_economic_judgment": False,
                "generic_subject": subject.lower().strip() in GENERIC_SUBJECTS,
                "state": state, "reviews": reviews,
                "review_status_implies_investment_support": False})
        snapshot.pop("_reviews")
        states = Counter(row["state"] for row in rows)
        snapshot.update(rows=rows, counts={
            "received_rows": len(rows),
            "distinct_symbols": len({row["symbol"] for row in rows if row["symbol"]}),
            "assisted_reviewed_rows": states["ASSISTED_ORIGINAL_REVIEW"],
            "unreviewed_rows": len(rows) - states["ASSISTED_ORIGINAL_REVIEW"],
            "unreviewed_original_url_present": states["UNREVIEWED_ORIGINAL_AVAILABLE"],
            "original_url_missing": states["ORIGINAL_URL_MISSING"],
            "generic_subject_rows": sum(row["generic_subject"] for row in rows),
            "reviewed_generic_subject_rows": sum(row["generic_subject"] and bool(row["reviews"])
                                                for row in rows),
            "review_records": sum(len(row["reviews"]) for row in rows)},
            metadata_family_counts=dict(sorted(Counter(row["metadata_family"] for row in rows).items())))
        output.append(snapshot)
    return {"schema": "assisted-review-coverage-v1", "as_of_date_ist": str(as_of),
            "manifest_count": len(manifests), "snapshot_count": len(output),
            "manifests": manifests, "snapshots": output,
            "latest_response_lineage": _latest_snapshot_lineage(output),
            "cross_snapshot_counts_are_not_additive": True,
            "source_bytes_and_declared_clocks_checked": True,
            "semantic_accuracy_independently_verified": False,
            "point_in_time_reconstruction": False, "upstream_acceptance_ledger_mutated": False,
            "live_capital_allowed": False, "validated_predictive_edge": False,
            "limits": "Coverage of explicitly retained responses only. Generic titles and routing families do not establish materiality. Missing URLs remain unresolved. Named assisted review is distinct from independent semantic verification, a company recommendation or a validated forecast."}
