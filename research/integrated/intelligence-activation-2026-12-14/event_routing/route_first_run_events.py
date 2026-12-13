"""Offline, read-only join of the first run's new discovery rows to existing questions."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import collections,csv,hashlib,io,json,sqlite3
from marketlab.company_change import canonical_hash
from marketlab.company_change_news import route
ROOT=Path("/workspace/scratch/4d4aa62f3af6/publication_20261214")
RUN=ROOT/"runtime_after/run-49160187783"
OUT=ROOT/"event_routing"
QUEUE=ROOT/"next-evidence-queue.json"
DB=RUN/"after-evidence.sqlite3"
BEFORE=ROOT/"runtime_after/before/evidence.sqlite3"
TARGETS=["SHARDAMOTR","CMSINFO","PRICOLLTD","VINCOFE","RATEGAIN","GULFOILLUB","TEGA","SWARAJENG","VESUVIUS","FOSECOIND"]
BATCH="370c8f13e9a7962ff61b3acff02d48dedaeb5c946ba5c9233cb6671835210359"
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs={str(p):digest(p) for p in [QUEUE,DB,BEFORE]}
q=json.loads(QUEUE.read_text())
db=sqlite3.connect("file:"+str(DB)+"?mode=ro",uri=True);db.row_factory=sqlite3.Row
old=sqlite3.connect("file:"+str(BEFORE)+"?mode=ro",uri=True)
old_ids={r[0] for r in old.execute("SELECT id FROM cc_discovery_queue")}
batch=json.loads(db.execute("SELECT receipt FROM cc_discovery_batches WHERE id=?",(BATCH,)).fetchone()[0])
assert canonical_hash({k:v for k,v in batch.items() if k!="receipt_sha256"})==BATCH
def blob(sha):
    raw=(RUN/"restored-workspace/blobs"/sha[:2]/sha).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==sha
    return raw
master={}
for line,row in enumerate(csv.DictReader(io.StringIO(blob(batch["security_master_sha256"]).decode("utf-8-sig"))),2):
    row={k.strip():v.strip() for k,v in row.items()}
    if row["SYMBOL"] in TARGETS and row["SERIES"]=="EQ":
        assert row["SYMBOL"] not in master
        master[row["SYMBOL"]]={"symbol":row["SYMBOL"],"isin":row["ISIN NUMBER"],"issuer_name":row["NAME OF COMPANY"],"series":"EQ","master_csv_line":line}
assert set(master)==set(TARGETS)
questions={}
for i,r in enumerate(q["rows"]):
    questions[r["symbol"]]={"id":r["queue_id"],"question":r["material_economic_unknown"],"isin":r["isin"],"mechanisms":r["shared_mechanisms"],"locator":"/rows/"+str(i)}
for i,r in enumerate(q["related_watch_routes"]):
    for symbol in r.get("symbols",[]):
        if symbol in TARGETS:questions[symbol]={"id":r["route_id"],"question":r["next_observable_evidence"],"isin":None,"mechanisms":r["shared_mechanisms"],"locator":"/related_watch_routes/"+str(i)}
for symbol in TARGETS[:5]:
    assert questions[symbol]["isin"]==master[symbol]["isin"]
origins={}
for response in batch["source_responses"]:
    values=json.loads(blob(response["raw_sha256"]))
    if isinstance(values,dict):values=values["data"]
    for index,row in enumerate(values):
        origins[(response["lane"],canonical_hash(row))]={"response_sha256":response["raw_sha256"],"response_observed_at":response["observed_at"],"row_index_zero_based":index,"raw_row":row}
new=[dict(r) for r in db.execute("SELECT * FROM cc_discovery_queue ORDER BY published_at,id") if r["id"] not in old_ids]
assert len(new)==1681
selected=[r for r in new if json.loads(r["payload"])["symbol"] in TARGETS]
assert len(selected)==7
def rule(item,row):
    if item["lane"]=="financials":
        assert item["symbol"]=="CMSINFO" and row["type_Sub"]=="Revision"
        return ("POTENTIAL_QUESTION_EVIDENCE","FINANCIAL_REVISION",["lane=financials","type_Sub=Revision","scope="+item["scope"],"period_end="+item["period_end"]],"Compare the revised filing with the retained filing for this same scope and period, then identify any changed cash-settlement, capital-creditor, advance, or collection input. No revised amount is asserted.")
    if item["symbol"]=="TEGA" and "subsidiary" in row.get("attchmntText","").lower():
        return ("POTENTIAL_QUESTION_EVIDENCE","SUBSIDIARY_UPDATE",["subject=General Updates","attchmntText contains material subsidiary"],"Read the original for a possible legal-entity claim, restriction, or cash-obligation change. The discovery text does not establish such a change.")
    if item["symbol"]=="TEGA" and "patent" in item["url"].lower():
        return ("LOW_RELEVANCE_CONTEXT_ONLY","PATENT_FILENAME_CUE",["subject=General Updates","source filename contains Grant_of_Patents"],"Retain as operating context. A patent filename supplies no evidence of operating cash, claim allocation, or deleveraging.")
    if item["symbol"]=="GULFOILLUB":
        assert item["subject"]=="Appointment"
        return ("LOW_RELEVANCE_GOVERNANCE","GOVERNANCE_APPOINTMENT",["subject=Appointment","attchmntText contains Company Secretary and Compliance Officer"],"Keep visible in the governance lane. This cue does not resolve cash recovery, working-capital release, or investment returns.")
    if item["symbol"]=="FOSECOIND":
        assert "Newspaper" in item["subject"]
        return ("LOW_RELEVANCE_ROUTINE","SHARE_ADMINISTRATION",["subject=Copy of Newspaper Publication","attchmntText contains transfer and dematerialisation of physical shares"],"Keep visible as share administration. It supplies no common-parent transaction milestone, offer acceptance, or settlement evidence.")
    assert item["symbol"]=="RATEGAIN" and item["subject"]=="General Updates"
    return ("LOW_RELEVANCE_UNRESOLVED_SUBJECT","UNSPECIFIED_UPDATE",["subject=General Updates","source filename contains Reg_31"],"A bounded original review may identify the filing type. The broad subject and filename do not establish cash delivery or shareholder-claims progress.")
events=[]
for i,r in enumerate(selected,1):
    item=json.loads(r["payload"]);symbol=item["symbol"];question=questions[symbol]
    origin=origins[(item["lane"],item["discovery_row_sha256"])];row=origin["raw_row"]
    assert item["id"]==r["id"] and item["published_at"]==r["published_at"]
    assert r["first_seen"]==batch["observed_at"] and item["isin"]==master[symbol]["isin"] and row["symbol"]==symbol
    assert item["url"]==row["xbrl" if item["lane"]=="financials" else "attchmntFile"]
    if item["lane"]=="announcements":assert row["sm_isin"]==item["isin"]
    if question["isin"]:assert question["isin"]==item["isin"]
    relevance,family,cues,next_review=rule(item,row)
    events.append({"event_id":"E"+str(i).zfill(2),"label":"unreviewed discovery cue","identity":master[symbol],
      "identity_match":"EXACT_SYMBOL_ISIN_AND_RETAINED_CURRENT_EQ_MASTER" if question["isin"] else "WATCH_SYMBOL_WITH_RETAINED_MASTER_AND_EXCHANGE_ISIN",
      "candidate_id":r["id"],"published_at_utc":r["published_at"],"published_at_ist":datetime.fromisoformat(r["published_at"]).astimezone(ZoneInfo("Asia/Kolkata")).isoformat(),
      "first_seen_at_utc":r["first_seen"],"first_seen_at_ist":datetime.fromisoformat(r["first_seen"]).astimezone(ZoneInfo("Asia/Kolkata")).isoformat(),
      "candidate_state":r["state"],"attempts":r["attempts"],"lane":item["lane"],"scope":item["scope"],"period_end":item["period_end"],"subject":item["subject"],
      "existing_subject_family":route(item["subject"]) if item["lane"]=="announcements" else "FINANCIALS","source_url":item["url"],
      "raw_row_sha256":item["discovery_row_sha256"],"source_response_sha256":origin["response_sha256"],"source_response_observed_at":origin["response_observed_at"],"source_row_index_zero_based":origin["row_index_zero_based"],
      "source_row_cue_fields":{k:row[k] for k in ["desc","attchmntText","type","type_Sub","consolidated","qe_Date","creation_Date","revised_Date","revision_Remark"] if k in row},
      "question":question,"routing":{"relevance":relevance,"cue_family":family,"explicit_cues":cues,"next_bounded_review":next_review,"question_resolved":False},
      "original_attachment_reviewed_in_join":False,"issuer_fact_accepted":False,"decision_promoted":False,"forecast_link_created":False})
counts=collections.Counter(e["identity"]["symbol"] for e in events)
coverage=[{"symbol":s,"isin":master[s]["isin"],"question_id":questions[s]["id"],"new_discovery_cues":counts[s],"outcome":"MATCHED_ROWS" if counts[s] else "NO_NEW_MATCH_IN_THIS_RECEIVED_BATCH"} for s in TARGETS]
result={"schema":"CC001-QUESTION-ROUTING-AUDIT-v1","assessment_date_ist":"2026-12-14","run_id":49160187783,"source_state":"a624b15a7eb681dcdc975dc3f7d15cef895f0ee0","question_queue_revision":q["revision"],"input_files_sha256":inputs,
 "batch_id":BATCH,"observed_at":batch["observed_at"],"requested_window":{"start":batch["requested_start"],"end":batch["requested_end"]},"security_master_sha256":batch["security_master_sha256"],"source_responses":batch["source_responses"],
 "new_distinct_rows_in_run":1681,"target_symbols":TARGETS,"matched_new_rows":7,"potential_question_evidence_rows":3,"low_relevance_rows":4,
 "questions_resolved":0,"issuer_facts_accepted":0,"decisions_promoted":0,"network_calls":0,"database_modified":False,"voice_summaries_used_for_routing":False,
 "limits":["Received responses are not a certified market census.","No matched row does not mean no issuer event.","Routing cues are not authenticated attachment content.","The two CMS revisions retain distinct scopes. No changed amount is asserted.","Related-watch ISINs were resolved through the exact retained current EQ master because the prior watch routes contain only symbols."],
 "symbol_coverage":coverage,"events":events}
assert inputs=={str(p):digest(p) for p in [QUEUE,DB,BEFORE]}
assert sum(e["routing"]["relevance"]=="POTENTIAL_QUESTION_EVIDENCE" for e in events)==3
OUT.mkdir(exist_ok=True)
(OUT/"first-run-question-routing.json").write_text(json.dumps(result,indent=2)+"\n")
md=["# First-run discovery cues routed to existing questions","","**Seven matched cues. Three bounded review targets. Four low-relevance items. Zero questions resolved, facts accepted, or decisions promoted.**","","Every row is an **unreviewed discovery cue**. No original attachment was fetched or reviewed in this offline join.","","## Ten-symbol coverage","","| Symbol | ISIN | New cues | Existing question |","|---|---|---:|---|"]
for c in coverage:md.append("| "+c["symbol"]+" | "+c["isin"]+" | "+str(c["new_discovery_cues"])+" | "+c["question_id"]+" |")
md+=["","## Routing","","All seven rows were first seen at **2026-12-13T20:32:45.242500+00:00**, or **2026-12-14T02:02:45.242500+05:30**. Publication times remain separate.","","| ID | Symbol / scope | Published IST | Cue | Routing consequence |","|---|---|---|---|---|"]
for e in events:
    label=e["identity"]["symbol"]+(" / "+e["scope"] if e["scope"] else "")
    md.append("| "+e["event_id"]+" | "+label+" | "+e["published_at_ist"]+" | ["+e["subject"]+"]("+e["source_url"]+") | "+e["routing"]["relevance"]+". "+e["routing"]["next_bounded_review"]+" |")
md+=["","## Accountability","","The JSON preserves every full candidate ID, exact source URL, raw row hash, response hash and row index, symbol/ISIN, clocks, question locator, and routing cue. Source bytes and canonical row hashes were verified. Both database hashes and the question-queue hash remained unchanged.","","CMS standalone and consolidated revisions route to its settlement-and-replacement question as separate review targets. Tega's subsidiary cue routes to its claims and operating-deleveraging question. Neither establishes a financial change before original review.","","The RateGain subject remains unresolved. The Tega patent filename remains context only. Gulf's appointment and Foseco's physical-share administration remain visible without counting as thesis progress. Exchange voice summaries were excluded from routing.","","The five zero-match symbols have no new matching row in this received batch. This does not establish absence of issuer events.","","Reproduce with route_first_run_events.py using the repository src directory and existing dependencies on PYTHONPATH. Inputs are local, hash-checked files. Databases open in read-only mode.",""]
(OUT/"first-run-question-routing.md").write_text("\n".join(md))
print(json.dumps({"json":str(OUT/"first-run-question-routing.json"),"markdown":str(OUT/"first-run-question-routing.md"),"matched_rows":7,"potential_question_evidence":3,"low_relevance":4,"input_hashes_unchanged":True},indent=2))
