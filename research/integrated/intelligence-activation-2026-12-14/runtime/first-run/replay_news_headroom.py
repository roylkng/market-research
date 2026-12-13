"""Offline audit using only retained bytes from daily run 49160187783."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess

from marketlab.company_change_checkpoint import checkpoint, storage_headroom
from marketlab.company_change_report_archive import archive_reports, restore_reports

ROOT = Path("/workspace/scratch/4d4aa62f3af6/publication_20261214")
RUN = ROOT / "runtime_after/run-49160187783"
SCENE = RUN / "headroom-replay"
WORKSPACE = SCENE / "workspace"
OBJECTS = SCENE / "objects"
REPORT_RECEIPT = RUN / "checkpointed/report-history/92043f8c7ae771e8f05dd0e50b8f82b23c3f7161e2dd8782962575b5618bae1b.json"
PLAN = json.loads((ROOT / "recovery-publication-plan.json").read_text())
if SCENE.exists():
    shutil.rmtree(SCENE)
SCENE.mkdir()
restore_receipt = restore_reports(REPORT_RECEIPT, WORKSPACE)
shutil.copy2(RUN / "uncheckpointed/evidence.sqlite3", WORKSPACE / "evidence.sqlite3")
for p in (RUN / "restored-workspace/blobs").rglob("*"):
    if p.is_file():
        target = WORKSPACE / "blobs" / p.relative_to(RUN / "restored-workspace/blobs")
        target.parent.mkdir(parents=True, exist_ok=True)
        os.link(p, target)
source_entries = []
tree_lines = subprocess.check_output(["git", "-C", "/workspace/scratch/4d4aa62f3af6/work/market-research", "ls-tree", "-r", "--full-tree", PLAN["head"], "--", "source-objects"], text=True).splitlines()
for line in tree_lines:
    metadata, path = line.split("\t", 1)
    mode, kind, sha = metadata.split()
    assert kind == "blob" and mode == "100644"
    source_entries.append({"path": path, "sha": sha})
assert len(source_entries) == 638
for entry in source_entries:
    relative = Path(entry["path"]).relative_to("source-objects")
    source = RUN / "checkpointed" / entry["path"]
    raw = source.read_bytes()
    assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == entry["sha"]
    target = OBJECTS / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    os.link(source, target)

def db_logical(path):
    db = sqlite3.connect("file:" + str(path) + "?mode=ro", uri=True)
    result = {}
    for name, sql in db.execute("SELECT name,sql FROM sqlite_master WHERE type='table' ORDER BY name"):
        rows = sorted(db.execute('SELECT * FROM "' + name.replace('"', '""') + '"').fetchall(), key=repr)
        result[name] = {"sql": sql, "rows": rows}
    db.close()
    return result

def admission():
    return storage_headroom(WORKSPACE, OBJECTS, additional_source_bytes=4 * 1024 * 1024, reserve_bytes=8 * 1024 * 1024)

logical_before = db_logical(WORKSPACE / "evidence.sqlite3")
sources_before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (WORKSPACE / "blobs").rglob("*") if p.is_file()}
before = admission()
archive_receipt = archive_reports(WORKSPACE, SCENE / "report-history")
after_archive = admission()
save_receipt = checkpoint(WORKSPACE, SCENE / "workspace.zip", OBJECTS)
after_save = admission()
logical_after = db_logical(WORKSPACE / "evidence.sqlite3")
sources_after = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (WORKSPACE / "blobs").rglob("*") if p.is_file()}
assert before["reason"] == "DURABLE_STORAGE_HEADROOM_REQUIRED"
assert after_archive["allowed"] and after_save["allowed"]
assert sources_before == sources_after
assert logical_before == logical_after
assert save_receipt["source_object_count"] == 644
receipt = {
    "audit": "OFFLINE_RETAINED_RUN_INPUT_NEWS_HEADROOM_REPLAY",
    "run_id": 49160187783,
    "source_commit": "6973c831fc80d168ed55470ddeea528819330f82",
    "state_before": "fa66970396fb06bcade1444a05eaed8d62047c24",
    "state_after": "a624b15a7eb681dcdc975dc3f7d15cef895f0ee0",
    "basis": "Retained working SQLite database and all 644 original source byte files, the exact four generated reports restored from verified report history, and the exact 638 object files present before intake in the pinned recovery tree. Of those 638 retained objects, 599 were referenced by the baseline workspace manifest.",
    "limit": "The pre-news replay uses the closed retained working database and excludes transient SQLite WAL allocation. It is a conservative lower-bound reconstruction, not a claim to have captured the original in-process filesystem.",
    "network_called": False,
    "budgets_changed": False,
    "document_budget_bytes": 4 * 1024 * 1024,
    "reserve_bytes": 8 * 1024 * 1024,
    "before_news": before,
    "after_existing_lossless_report_archive": after_archive,
    "after_existing_checkpoint_persist": after_save,
    "report_restore_receipt": restore_receipt,
    "report_archive_receipt": archive_receipt,
    "checkpoint_receipt": save_receipt,
    "source_bytes_preserved": sources_before == sources_after,
    "database_logical_values_preserved": logical_before == logical_after,
    "news_fetch_or_extraction_attempted": False,
}
out = RUN / "news-headroom-replay.json"
out.write_text(json.dumps(receipt, indent=2) + "\n")
print(json.dumps({k: receipt[k] for k in ["before_news", "after_existing_lossless_report_archive", "after_existing_checkpoint_persist", "source_bytes_preserved", "database_logical_values_preserved"]}, indent=2))
