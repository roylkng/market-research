"""Verify custody, economic arithmetic and existing decision-reader compatibility."""
from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]


def read(path):
    return json.loads((ROOT / path).read_text())


def close(left, right):
    assert math.isclose(left, right, rel_tol=0, abs_tol=0.0000001), (left, right)


def main():
    source_checks = []
    for folder in ["tega", "elgi"]:
        manifest = read(f"{folder}/source-manifest.json")
        for source in manifest["original_pdf_sources"]:
            filename = source.get("file", source.get("local_file"))
            body = (ROOT / folder / filename).read_bytes()
            assert len(body) == source["bytes"]
            assert hashlib.sha256(body).hexdigest() == source["sha256"]
            source_checks.append({"path": f"{folder}/{filename}", "sha256": source["sha256"]})
    board = read("market-event-board.json")
    feed_body = (ROOT / board["coverage"]["source_path"]).read_bytes()
    assert hashlib.sha256(feed_body).hexdigest() == board["coverage"]["source_sha256"]
    feed = json.loads(feed_body)
    assert len(feed) == 276
    assert len({r["symbol"] for r in feed}) == 243
    assert len({r["seq_id"] for r in feed}) == 276
    for event in board["events"]:
        body = (ROOT / event["source_path"]).read_bytes()
        assert hashlib.sha256(body).hexdigest() == event["source_sha256"]
        source_checks.append({"path": event["source_path"], "sha256": event["source_sha256"]})
    for source in read("watchlist/source-manifest.json")["raw_acquisitions"]:
        if source["name"].endswith(".pdf"):
            body = (ROOT / "watchlist" / source["name"]).read_bytes()
            assert len(body) == source["bytes"]
            assert hashlib.sha256(body).hexdigest() == source["sha256"]
            source_checks.append({"path": "watchlist/" + source["name"], "sha256": source["sha256"]})
    assert len(source_checks) == 25
    assert len({s["sha256"] for s in source_checks}) == 24
    assert sum(e["after_14_dec_regular_close"] for e in board["events"]) == 6
    assert all(not e["same_session_price_reaction_established"] for e in board["events"])

    prices = read("performance/seven-name-price-followthrough-2026-12-14.json")
    plan_path = ROOT / "performance/original-comparison.json"
    plan = json.loads(plan_path.read_text())
    assert hashlib.sha256(plan_path.read_bytes()).hexdigest() == prices["original_plan"]["sha256"]
    assert prices["registered_horizons_sessions"] == plan["future_comparison"]["horizons_sessions"] == [63,126,252,756]
    assert prices["primary_descriptive_horizon_sessions"] == 252
    assert prices["elapsed_completed_regular_sessions_after_entry"] == 10
    assert prices["prespecified_horizon_mature"] is False
    for row in prices["rows"]:
        close(100 * (row["end_close_inr"] / row["entry_close_inr"] - 1), row["raw_price_change_pct"])
        assert row["end_raw_row"]["ISIN"] == row["isin"]
        assert row["end_raw_row"]["SctySrs"] == "EQ"
        assert row["end_raw_row"]["TradDt"] == "2026-12-14"
    selected = [r for r in prices["rows"] if r["group"] == "candidate"]
    mean = sum(r["raw_price_change_pct"] for r in selected)/len(selected)
    close(mean, prices["group_summaries"][0]["equal_notional_mean_price_change_pct"])

    t = read("tega/cash-bridge.json")
    c = t["cash_items_crore"]
    residual = c["cfo"]-c["cash_capex"]-c["finance_paid"]-c["lease_interest_paid"]-c["lease_principal_paid"]
    close(residual,170.971)
    close(residual-c["net_working_capital_cash"],-57.632)
    e = read("elgi/financial-bridge.json")
    c = e["group_h1_cash_earnings_bridge"]
    close(c["h1_pbt_crore"]-c["land_building_gains_crore"]-c["investment_fair_value_gains_crore"],-8.5417)
    b = e["consolidated_balance_sheet"]
    close(b["march_borrowings_crore"]-b["borrowings_total_crore"],55.4616)
    o = read("elgi/opportunity.json")
    close(o["reference_price"]["close"]*o["reference_price"]["reported_shares"]/10000000,249.5493)

    # Use the existing projection function without changing it or running acquisition.
    spec = importlib.util.spec_from_file_location("existing_intelligence_status",REPO/"scripts/build_intelligence_status.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    projection = []
    for folder in ["tega", "watchlist", "elgi", "broad_market"]:
        path = ROOT / folder / "decision.json"
        body = path.read_bytes()
        rows, errors, adapter = module.adapt_case_document(json.loads(body),str(path.relative_to(REPO)),hashlib.sha256(body).hexdigest(),[],dt.date(2026,12,14))
        assert not errors and len(rows)==1 and adapter=="flat_symbol_decision_v1",(folder,errors)
        assert rows[0]["source_cutoff"] is not None
        assert rows[0]["forecast_link"] is None
        projection.extend(rows)
    (ROOT/"common-decision-projection.json").write_text(json.dumps({"scope":"Only the four new records. Not a full-repository recount or acceptance of forecast links.","records":projection},ensure_ascii=False,indent=2)+"\n")
    result = {
        "verified_at_utc":dt.datetime.now(dt.UTC).isoformat(),
        "original_pdf_paths_checked":len(source_checks),
        "unique_original_pdf_hashes":len({s["sha256"] for s in source_checks}),
        "originals":source_checks,
        "feed_rows":276,"feed_issuers":243,"selected_reviews":7,"other_rows_unreviewed":269,
        "after_close_selected_filings":6,
        "price_arithmetic_checked":True,"original_horizons_preserved":True,
        "cash_and_claim_arithmetic_checked":True,"existing_reader_new_records":len(projection),
        "new_forecast_links":0,"runtime_or_experiments_modified":False,
        "independent_reviews":["audit/tega-review.json","audit/elgi-review.json"],
        "limits":["Custody and arithmetic verification does not certify completeness, legal finality, accounting normalization or investment merit.","No full historical return, corporate-action or total-return reconstruction is asserted."]
    }
    (ROOT/"verification.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in {"originals","limits","independent_reviews"}}))


if __name__=="__main__":
    main()
