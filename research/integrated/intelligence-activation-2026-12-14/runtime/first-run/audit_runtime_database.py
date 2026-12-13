"""Read-only retained database comparison for the first deployed daily run."""
from pathlib import Path
import collections
import datetime
import hashlib
import json
import sqlite3

BASE = Path("/workspace/scratch/4d4aa62f3af6/publication_20261214/runtime_after")
RUN = BASE / "run-49160187783"

def connect(path):
    db = sqlite3.connect("file:" + str(path) + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db

def table_rows(db, table):
    return [dict(r) for r in db.execute('SELECT * FROM "' + table + '"')]

def logical(db):
    return {name: sorted([tuple(r) for r in db.execute('SELECT * FROM "' + name + '"')], key=repr)
            for name, in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")}

def snapshot(db):
    return {
        "capture_count": db.execute("SELECT COUNT(*) FROM captures").fetchone()[0],
        "distinct_raw_hashes": db.execute("SELECT COUNT(DISTINCT raw_sha256) FROM captures").fetchone()[0],
        "last_capture_at": db.execute("SELECT MAX(captured_at) FROM captures").fetchone()[0],
        "last_financial_source_capture_at": db.execute("SELECT MAX(c.captured_at) FROM captures c JOIN extractions e ON e.capture_id=c.id").fetchone()[0],
        "last_financial_extraction_at": db.execute("SELECT MAX(known_at) FROM extractions").fetchone()[0],
        "extraction_versions": db.execute("SELECT COUNT(*) FROM extractions").fetchone()[0],
        "active_period_event_keys": db.execute("SELECT COUNT(DISTINCT event_key) FROM extractions").fetchone()[0],
        "discovered_rows": db.execute("SELECT COUNT(*) FROM cc_discovery_queue").fetchone()[0],
        "discovery_states": {r[0]: r[1] for r in db.execute("SELECT state,COUNT(*) FROM cc_discovery_queue GROUP BY state")},
        "all_recipe_news_readings": db.execute("SELECT COUNT(*) FROM cc_news_readings").fetchone()[0],
        "all_recipe_news_attempts": db.execute("SELECT COUNT(*) FROM cc_news_attempts").fetchone()[0],
    }

before = connect(BASE / "before/evidence.sqlite3")
after = connect(RUN / "after-evidence.sqlite3")
raw = connect(RUN / "uncheckpointed/evidence.sqlite3")
b, a = snapshot(before), snapshot(after)
preserved = {}
for table in ["captures", "extractions", "cc_discovery_batches", "cc_news_readings", "cc_news_attempts", "reviews", "decisions"]:
    old = {r["id"]: r for r in table_rows(before, table)}
    new = {r["id"]: r for r in table_rows(after, table)}
    missing = sorted(set(old) - set(new))
    changed = [key for key in old.keys() & new.keys() if old[key] != new[key]]
    preserved[table] = {"before_count": len(old), "after_count": len(new), "missing_count": len(missing), "changed_count": len(changed)}
    assert not missing and not changed, (table, missing, changed)
bcap = {r["id"]: r for r in table_rows(before, "captures")}
acap = {r["id"]: r for r in table_rows(after, "captures")}
new_captures = [r for key, r in acap.items() if key not in bcap]
financial_ids = {r[0] for r in after.execute("SELECT DISTINCT capture_id FROM extractions")}
news = json.loads((RUN / "checkpointed/news-inbox.json").read_text())
latest = json.loads((RUN / "checkpointed/latest.json").read_text())
for key in ["capture_count", "last_capture_at", "last_financial_source_capture_at", "last_financial_extraction_at", "extraction_versions"]:
    assert a[key] == latest[key], (key, a[key], latest[key])
assert a["discovery_states"] == latest["coverage"]["counts"]
assert a["active_period_event_keys"] == latest["active_period_records"] == 903
assert logical(after) == logical(raw), "Checkpoint and uncheckpointed database logical values differ"
assert all(datetime.datetime.fromisoformat(r["captured_at"]) > datetime.datetime.fromisoformat("2026-12-13T20:32:01+00:00") for r in new_captures)
output = {
    "before_state": "fa66970396fb06bcade1444a05eaed8d62047c24",
    "after_state": "a624b15a7eb681dcdc975dc3f7d15cef895f0ee0",
    "before": b, "after": a,
    "delta": {k: a[k] - b[k] for k in ["capture_count", "distinct_raw_hashes", "extraction_versions", "active_period_event_keys", "discovered_rows", "all_recipe_news_readings", "all_recipe_news_attempts"]},
    "preserved_immutable_tables": preserved,
    "checkpoint_and_uncheckpointed_database_logical_values_identical": True,
    "persisted_latest_fields_match_database": True,
    "new_capture_count": len(new_captures),
    "new_financial_capture_records": sum(r["id"] in financial_ids for r in new_captures),
    "new_financial_distinct_document_hashes": len({r["raw_sha256"] for r in new_captures if r["id"] in financial_ids}),
    "new_capture_lanes": dict(collections.Counter(json.loads(r["metadata"]).get("lane", "FINANCIAL_RECIPE_CAPTURE") for r in new_captures)),
    "new_capture_first_at": min(r["captured_at"] for r in new_captures),
    "new_capture_last_at": max(r["captured_at"] for r in new_captures),
    "current_news_recipe": news["recipe_sha256"],
    "current_recipe_news_readings": after.execute("SELECT COUNT(*) FROM cc_news_readings WHERE recipe=?", (news["recipe_sha256"],)).fetchone()[0],
    "news_bytes_acquired": news["bytes_acquired"],
    "news_failures": news["failures"],
    "news_deferred": news["deferred"],
    "limits": "Source capture is distinct from fact review, economic event verification, and predictive validation. Existing four historical news readings remain in the database under their original recipe.",
}
(RUN / "database-verification.json").write_text(json.dumps(output, indent=2) + "\n")
print(json.dumps(output, indent=2))
