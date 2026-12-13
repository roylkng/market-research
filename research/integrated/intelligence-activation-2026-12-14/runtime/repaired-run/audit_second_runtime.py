from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import collections
import gzip
import hashlib
import json
import sqlite3
import zipfile

BASE=Path("/workspace/scratch/4d4aa62f3af6/publication_20261214/runtime_after")
RUN=BASE/"run-49161868021"
PREVIOUS=BASE/"run-49160187783"
STATE=RUN/"checkpointed"
read=lambda p: json.loads(p.read_text())

remote={r["path"]:r["sha"] for r in read(RUN/"persisted-state-tree.json")["tree"] if r["type"]=="blob"}
file_count=0
for p in STATE.rglob("*"):
    if p.is_file():
        raw=p.read_bytes()
        sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        assert remote[p.relative_to(STATE).as_posix()]==sha,p
        file_count+=1
assert file_count==784
for name in ["latest","checkpoint","intelligence-status"]:
    assert read(STATE/(name+".json"))==read(RUN/(name+"-api-readback.json"))
checkpoint=read(STATE/"checkpoint.json")
assert hashlib.sha256((STATE/"workspace.zip").read_bytes()).hexdigest()==checkpoint["sha256"]
with zipfile.ZipFile(STATE/"workspace.zip") as archive:
    (RUN/"after-evidence.sqlite3").write_bytes(archive.read("evidence.sqlite3"))

def connect(path):
    db=sqlite3.connect("file:"+str(path)+"?mode=ro",uri=True)
    db.row_factory=sqlite3.Row
    return db

before=connect(PREVIOUS/"after-evidence.sqlite3")
after=connect(RUN/"after-evidence.sqlite3")
def rows(db,table):
    return {r["id"]:dict(r) for r in db.execute('SELECT * FROM "'+table+'"')}
def summary(db):
    return {
      "capture_count":db.execute("SELECT COUNT(*) FROM captures").fetchone()[0],
      "distinct_capture_hashes":db.execute("SELECT COUNT(DISTINCT raw_sha256) FROM captures").fetchone()[0],
      "last_capture_at":db.execute("SELECT MAX(captured_at) FROM captures").fetchone()[0],
      "last_financial_source_capture_at":db.execute("SELECT MAX(c.captured_at) FROM captures c JOIN extractions e ON e.capture_id=c.id").fetchone()[0],
      "last_financial_extraction_at":db.execute("SELECT MAX(known_at) FROM extractions").fetchone()[0],
      "extraction_versions":db.execute("SELECT COUNT(*) FROM extractions").fetchone()[0],
      "active_period_event_keys":db.execute("SELECT COUNT(DISTINCT event_key) FROM extractions").fetchone()[0],
      "discovered_rows":db.execute("SELECT COUNT(*) FROM cc_discovery_queue").fetchone()[0],
      "discovery_states":{r[0]:r[1] for r in db.execute("SELECT state,COUNT(*) FROM cc_discovery_queue GROUP BY state")},
      "all_recipe_news_readings":db.execute("SELECT COUNT(*) FROM cc_news_readings").fetchone()[0],
      "all_recipe_news_attempts":db.execute("SELECT COUNT(*) FROM cc_news_attempts").fetchone()[0]}
bs,as_=summary(before),summary(after)
preserved={}
for table in ["captures","extractions","cc_discovery_batches","cc_news_readings","cc_news_attempts","reviews","decisions"]:
    b,a=rows(before,table),rows(after,table)
    missing=set(b)-set(a)
    changed=[key for key in set(b)&set(a) if b[key]!=a[key]]
    assert not missing and not changed,(table,missing,changed)
    preserved[table]={"before":len(b),"after":len(a),"missing":0,"changed":0}

latest=read(STATE/"latest.json")
for key in ["capture_count","last_capture_at","last_financial_source_capture_at","last_financial_extraction_at","extraction_versions"]:
    assert as_[key]==latest[key],key
assert as_["active_period_event_keys"]==latest["active_period_records"]==979
assert as_["discovery_states"]==latest["coverage"]["counts"]
new_caps={k:v for k,v in rows(after,"captures").items() if k not in rows(before,"captures")}
financial_ids={r[0] for r in after.execute("SELECT DISTINCT capture_id FROM extractions")}
new_financial=[r for k,r in new_caps.items() if k in financial_ids]
processed=[dict(r) for r in after.execute("SELECT * FROM cc_discovery_queue WHERE updated_at>=? AND state IN ('EXTRACTED','FAILED')",("2026-12-13T20:47:50+00:00",))]
assert len(processed)==40
new_news_rows={k:v for k,v in rows(after,"cc_news_readings").items() if k not in rows(before,"cc_news_readings")}
news=[]
for n in new_news_rows.values():
    payload=json.loads(n["payload"])
    capture=rows(after,"captures")[payload["capture_id"]]
    sha=payload["raw_sha256"]
    raw=gzip.decompress((STATE/"source-objects"/sha[:2]/(sha+".gz")).read_bytes())
    assert hashlib.sha256(raw).hexdigest()==sha
    meta=json.loads(capture["metadata"])
    news.append({
      "symbol":payload["symbol"],"isin":payload["isin"],"issuer_name":payload["issuer_name"],
      "candidate_id":payload["candidate_id"],"reading_id":n["id"],
      "subject":payload["subject"],"routing_family":payload["routing_family"],
      "source_url":payload["url"],"raw_sha256":sha,"raw_bytes":len(raw),
      "published_at":payload["published_at"],"published_at_ist":datetime.fromisoformat(payload["published_at"]).astimezone(ZoneInfo("Asia/Kolkata")).isoformat(),
      "first_seen_at":payload["first_seen_at"],"captured_at":capture["captured_at"],"known_at":payload["known_at"],
      "source_origin":meta.get("origin"),"exchange_row_sha256":meta.get("exchange_row_sha256"),
      "reading_status":payload["reading_status"],"review_status":payload["review_status"],
      "economic_event_verified":payload["economic_event_verified"],
      "forecast_earnings_effect":payload["forecast_earnings_effect"],"forecast_cash_effect":payload["forecast_cash_effect"],
      "live_capital_allowed":payload["live_capital_allowed"]})
news=sorted(news,key=lambda r:r["captured_at"])
news_report=read(STATE/"news-inbox.json")
assert len(news)==4 and sum(n["raw_bytes"] for n in news)==news_report["bytes_acquired"]==2249055
assert not news_report["failures"] and not news_report["deferred"]
assert latest["news_reader_status"]=="SUCCESS"
result={
 "before_state":"a624b15a7eb681dcdc975dc3f7d15cef895f0ee0","after_state":"f01a0cc3a7337a7d6095f1fbafeea433a3f04bfe",
 "before":bs,"after":as_,"deltas":{key:as_[key]-bs[key] for key in ["capture_count","distinct_capture_hashes","extraction_versions","active_period_event_keys","discovered_rows","all_recipe_news_readings","all_recipe_news_attempts"]},
 "preserved_immutable_tables":preserved,
 "artifact_files_matching_persisted_git_tree":file_count,
 "latest_checkpoint_status_api_and_artifact_agree":True,
 "persisted_latest_fields_match_database":True,
 "new_financial_capture_records":len(new_financial),
 "new_financial_distinct_document_hashes":len({r["raw_sha256"] for r in new_financial}),
 "new_total_capture_records":len(new_caps),
 "processed_financial_queue_rows":len(processed),
 "processed_financial_statuses":dict(collections.Counter(r["state"] for r in processed)),
 "processed_financial_publication_range":[min(r["published_at"] for r in processed),max(r["published_at"] for r in processed)],
 "processed_financial_first_seen_range":[min(r["first_seen"] for r in processed),max(r["first_seen"] for r in processed)],
 "new_news_readings":news,
 "news_bytes_acquired":sum(r["raw_bytes"] for r in news),
 "limits":"Fresh capture, original publication, and export clocks are separate. Financial originals are backlog processing. News readings remain unreviewed and establish zero verified economic events."
}
(RUN/"database-and-persistence-verification.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
