"""Append a dated raw-price observation with exact original-source custody."""

from collections import Counter
import csv
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import io
import json
import math
from pathlib import Path
from statistics import fmean
import zipfile

ROOT = Path(__file__).resolve().parent
PINNED_COMMIT = "39dce8f7aca568a7c86d36427e7eabcc45a66666"
ENTRY = "2026-11-30"
PRIOR_END = "2026-12-11"
END = "2026-12-14"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((ROOT / name).read_text())


def write(name, value):
    (ROOT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def pct(end, start):
    return float((Decimal(str(end)) / Decimal(str(start)) - 1) * 100)


def csv_rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")))


def stock_rows(path, date):
    with zipfile.ZipFile(path) as archive:
        member = f"BhavCopy_NSE_CM_0_0_0_{date.replace('-', '')}_F_0000.csv"
        assert archive.namelist() == [member]
        data = archive.read(member)
    rows = csv_rows(data)
    assert {row["TradDt"] for row in rows} == {date}
    assert {row["BizDt"] for row in rows} == {date}
    assert all(row["Sgmt"] == "CM" and row["Src"] == "NSE" for row in rows)
    return rows, {"csv_member": member, "csv_bytes": len(data), "csv_sha256": hashlib.sha256(data).hexdigest(),
                  "raw_file": str(path.relative_to(ROOT)), "raw_bytes": path.stat().st_size,
                  "raw_sha256": digest(path), "data_rows": len(rows)}


def select(rows, symbol, isin, date):
    found = [(number, row) for number, row in enumerate(rows, 2) if row["TckrSymb"] == symbol and row["SctySrs"] == "EQ"]
    assert len(found) == 1, (symbol, len(found))
    number, row = found[0]
    assert row["ISIN"] == isin and row["TradDt"] == row["BizDt"] == date
    assert row["FinInstrmTp"] == "STK" and row["SsnId"] == "F1"
    assert Decimal(row["ClsPric"]) > 0
    assert Decimal(row["LwPric"]) <= Decimal(row["ClsPric"]) <= Decimal(row["HghPric"])
    assert all("\n" not in value and "\r" not in value for value in row.values())
    return number, row


prior = read("prior-followthrough.json")
entry = read("prior-entry-recovery.json")
plan = read("original-comparison.json")
old_quotes = read("prior-conditional-quotes.json")
calendar = read("retained-calendar.json")
assert digest(ROOT / "original-comparison.json") == entry["original_comparison"]["sha256"]
assert plan["future_comparison"]["entry_marks"] is None and plan["future_comparison"]["outcomes"] is None
assert prior["entry_session"] == entry["entry_session"] == ENTRY
assert prior["end_session"] == PRIOR_END
assert Counter(row["group"] for row in prior["rows"]) == {"candidate": 4, "other_reviewed": 3}
assert [row["symbol"] for row in prior["rows"] if row["group"] == "candidate"] == plan["future_comparison"]["candidate_names"]
assert [row["symbol"] for row in prior["rows"] if row["group"] == "other_reviewed"] == plan["future_comparison"]["other_reviewed_names"]
horizons = plan["future_comparison"]["horizons_sessions"]
assert horizons == [63, 126, 252, 756]
assert plan["future_comparison"]["primary_descriptive_horizon_sessions"] == 252

retained_receipts = {key: read(f"prior-originals/{key}.receipt.json") for key in (
    "entry_stock_source", "end_stock_source", "entry_price_index_source", "end_price_index_source")}
for key, receipt in retained_receipts.items():
    assert receipt["status"] == 200 and receipt["matches_original"] is True
    assert digest(ROOT / receipt["local_file"]) == prior[key]["sha256"] == receipt["sha256"]

entry_rows, entry_meta = stock_rows(ROOT / retained_receipts["entry_stock_source"]["local_file"], ENTRY)
old_rows, old_meta = stock_rows(ROOT / retained_receipts["end_stock_source"]["local_file"], PRIOR_END)
current_rows, current_meta = stock_rows(ROOT / "BhavCopy_NSE_CM_0_0_0_20261214_F_0000.csv.zip", END)
stock_receipt = read("BhavCopy_NSE_CM_0_0_0_20261214_F_0000.csv.zip.acquisition.json")
index_receipt = read("ind_close_all_14122026.csv.acquisition.json")
assert stock_receipt["status"] == index_receipt["status"] == 200
assert stock_receipt["sha256"] == current_meta["raw_sha256"]
assert index_receipt["sha256"] == digest(ROOT / "ind_close_all_14122026.csv")
captured = datetime.fromisoformat(stock_receipt["captured_at_utc"])
session = next(row for row in calendar["sessions"] if row["session_date"] == END)
assert captured > datetime.fromisoformat(session["close_timestamp_utc"].replace("Z", "+00:00"))
session_dates = [row["session_date"] for row in calendar["sessions"] if ENTRY < row["session_date"] <= END]
assert session_dates == prior["elapsed_session_dates"] + [END]
assert len(session_dates) == 10
assert not any(ENTRY <= date <= END for date in calendar["unresolved_special_dates"])

entry_indices = csv_rows((ROOT / retained_receipts["entry_price_index_source"]["local_file"]).read_bytes())
old_indices = csv_rows((ROOT / retained_receipts["end_price_index_source"]["local_file"]).read_bytes())
indices = csv_rows((ROOT / "ind_close_all_14122026.csv").read_bytes())
benchmarks = []
for prior_benchmark in prior["price_benchmarks"]:
    name = prior_benchmark["index_name"]
    matches = [[(i, row) for i, row in enumerate(rows, 2) if row["Index Name"] == name] for rows in (entry_indices, old_indices, indices)]
    assert all(len(match) == 1 for match in matches)
    (entry_line, start), (old_line, old), (new_line, current) = [match[0] for match in matches]
    assert start["Index Date"] == "30-11-2026" and old["Index Date"] == "11-12-2026" and current["Index Date"] == "14-12-2026"
    assert float(start["Closing Index Value"]) == prior_benchmark["entry_level"]
    assert float(old["Closing Index Value"]) == prior_benchmark["end_level"]
    benchmarks.append({"index_name": name, "series_kind": "PRICE_INDEX", "entry_level": float(start["Closing Index Value"]),
                       "prior_level": float(old["Closing Index Value"]), "end_level": float(current["Closing Index Value"]),
                       "raw_price_change_pct": pct(current["Closing Index Value"], start["Closing Index Value"]),
                       "one_session_price_change_pct": pct(current["Closing Index Value"], old["Closing Index Value"]),
                       "entry_csv_row": entry_line, "prior_csv_row": old_line, "end_csv_row": new_line,
                       "entry_raw_row": start, "prior_raw_row": old, "end_raw_row": current})
benchmark = next(row for row in benchmarks if row["index_name"] == "Nifty 500")

records = []
for retained in prior["rows"]:
    symbol, isin = retained["symbol"], retained["isin"]
    entry_line, first = select(entry_rows, symbol, isin, ENTRY)
    old_line, previous = select(old_rows, symbol, isin, PRIOR_END)
    new_line, latest = select(current_rows, symbol, isin, END)
    assert float(first["ClsPric"]) == retained["entry_close_inr"]
    assert float(previous["ClsPric"]) == retained["end_close_inr"]
    assert Decimal(latest["PrvsClsgPric"]) == Decimal(previous["ClsPric"])
    change = pct(latest["ClsPric"], first["ClsPric"])
    records.append({"symbol": symbol, "isin": isin, "series": "EQ", "group": retained["group"],
                    "entry_close_inr": float(first["ClsPric"]), "prior_close_inr": float(previous["ClsPric"]),
                    "end_close_inr": float(latest["ClsPric"]), "price_field": "ClsPric",
                    "raw_price_change_pct": change,
                    "one_session_raw_price_change_pct": pct(latest["ClsPric"], previous["ClsPric"]),
                    "raw_price_difference_vs_nifty500_price_pp": change - benchmark["raw_price_change_pct"],
                    "entry_csv_row": entry_line, "prior_csv_row": old_line, "end_csv_row": new_line,
                    "entry_raw_row": first, "prior_raw_row": previous, "end_raw_row": latest,
                    "economic_return": None, "execution_return": None})

groups = []
for label in ("candidate", "other_reviewed", "all_seven"):
    members = records if label == "all_seven" else [row for row in records if row["group"] == label]
    mean = fmean(row["raw_price_change_pct"] for row in members)
    groups.append({"group": label, "members": [row["symbol"] for row in members], "denominator": len(members), "observed": len(members),
                   "equal_notional_mean_price_change_pct": mean,
                   "difference_vs_nifty500_price_pp": mean - benchmark["raw_price_change_pct"]})
without_rs = [row for row in records if row["group"] == "candidate" and row["symbol"] != "RSYSTEMS"]
rs = next(row for row in records if row["symbol"] == "RSYSTEMS")
concentration = {"candidate_mean_without_rsystems_pct": fmean(row["raw_price_change_pct"] for row in without_rs),
                 "r_s_research_weight_in_original_candidate_group": 0.25,
                 "r_s_contribution_to_candidate_group_price_change_pp": rs["raw_price_change_pct"] / 4,
                 "other_three_combined_contribution_pp": sum(row["raw_price_change_pct"] for row in without_rs) / 4,
                 "interpretation": "One name dominates the original four-name group mean. This is descriptive arithmetic, not an independent validation trial or portfolio result."}

correction = {
    "classification": "DATED_HORIZON_LABEL_CORRECTION_WITHOUT_PROTOCOL_CHANGE",
    "original_plan": "original-comparison.json", "original_plan_sha256": digest(ROOT / "original-comparison.json"),
    "json_pointer": "/future_comparison/horizons_sessions", "registered_horizons_sessions": horizons,
    "primary_descriptive_horizon_sessions": 252,
    "prior_displayed_horizons_sessions": [20, 60, 120],
    "prior_display_scope": "14 December activation report and chat used 20/60/120 for the seven-name comparison. Those labels do not match its original 27 November plan.",
    "correction": "Use 63/126/252/756 sessions for this exact seven-name cohort, with 252 primary. Neither the original plan nor prior entry/outcome nulls are modified. Other experiments may use different horizons.",
    "effect_on_current_maturity": "None. Only 10 completed regular sessions have elapsed, so all registered outcomes remain immature and null.",
    "frozen_experiments_modified": False,
}
write("horizon-label-correction-2026-12-14.json", correction)

report = {
    "schema_version": 1, "classification": "DATED_APPEND_ONLY_RAW_PRICE_DIAGNOSTIC",
    "assessment_date_ist": END, "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "entry_session": ENTRY, "prior_observation_session": PRIOR_END, "end_session": END,
    "latest_completed_session_basis": "Registered retained NSE calendar and actual date-matched final CM/indices originals captured after the scheduled close.",
    "currency": "INR", "price_field": "ClsPric", "return_units": "PERCENT", "relative_difference_units": "PERCENTAGE_POINTS",
    "prior_observation": {"path": "prior-followthrough.json", "sha256": digest(ROOT / "prior-followthrough.json"), "pinned_repository_commit": PINNED_COMMIT},
    "original_plan": {"path": "original-comparison.json", "sha256": digest(ROOT / "original-comparison.json"), "entry_marks": None, "outcomes": None},
    "entry_recovery": {"path": "prior-entry-recovery.json", "sha256": digest(ROOT / "prior-entry-recovery.json"), "actual_recovery_at_utc": entry["recovered_at_utc"], "original_entry_rule": plan["future_comparison"]["entry"]},
    "source_custody": {"entry_stock": {**entry_meta, "receipt": "prior-originals/entry_stock_source.receipt.json"},
                       "prior_stock": {**old_meta, "receipt": "prior-originals/end_stock_source.receipt.json"},
                       "current_stock": {**current_meta, "url": stock_receipt["requested_url"], "captured_at_utc": stock_receipt["captured_at_utc"], "receipt": "BhavCopy_NSE_CM_0_0_0_20261214_F_0000.csv.zip.acquisition.json"},
                       "current_indices": {"path": "ind_close_all_14122026.csv", "sha256": index_receipt["sha256"], "bytes": index_receipt["bytes"], "url": index_receipt["requested_url"], "captured_at_utc": index_receipt["captured_at_utc"], "receipt": "ind_close_all_14122026.csv.acquisition.json"},
                       "retained_index_receipts": ["prior-originals/entry_price_index_source.receipt.json", "prior-originals/end_price_index_source.receipt.json"]},
    "rows": records, "group_summaries": groups, "price_benchmarks": benchmarks, "concentration_diagnostic": concentration,
    "elapsed_completed_regular_sessions_after_entry": len(session_dates), "elapsed_session_dates": session_dates,
    "sessions_including_entry": len(session_dates) + 1,
    "calendar": {"path": "retained-calendar.json", "sha256": digest(ROOT / "retained-calendar.json"), "version": calendar["version"], "original_capture_clock": calendar["captured_at_utc"], "current_session": session, "unresolved_special_dates": calendar["unresolved_special_dates"], "unresolved_dates_affect_this_entry_or_window": False},
    "registered_horizons_sessions": horizons, "primary_descriptive_horizon_sessions": 252,
    "prespecified_horizon_mature": False,
    "prespecified_horizon_outcomes": [{"sessions": horizon, "status": "NOT_MATURE", "outcome": None} for horizon in horizons],
    "horizon_correction": {"path": "horizon-label-correction-2026-12-14.json", "original_plan_preserved": True},
    "corporate_action_status": "NOT_EXHAUSTIVELY_CERTIFIED. Prior bounded query ended 13 Dec. No new full corporate-action, dividend or settlement reconciliation is claimed.",
    "stock_dividends_included": False, "stock_corporate_actions_exhaustively_resolved": False,
    "benchmark_comparison_kind": "PRICE_ONLY_NOT_TRI", "tri_relative_stock_return": False,
    "cost_adjusted_return": False, "assumed_or_executed_fills": False, "strategy_or_alpha_claim": False,
    "current_recommendations_inferred_from_original_groups": False, "original_plan_modified": False, "frozen_experiments_modified": False,
    "limitations": [
        "The candidate grouping is the original selected comparison cohort, not a current holdings list. Later company status changes do not rewrite cohort membership.",
        "Historical 30 Nov marks were recovered on 13 Dec. Today's observation does not backdate that recovery or fill the original plan's nulls.",
        "Final close is used, not LastPric, settlement price, intraday or assumed fill.",
        "The prior 20/60/120 horizon wording was wrong for this cohort. The registered horizons are 63/126/252/756, with 252 primary.",
        "The current date is a descriptive interim observation, not a newly registered test horizon.",
        "ISIN and EQ identity match for these endpoints, but that does not certify the complete corporate-action chain.",
        "Group means are small-sample raw-price diagnostics with uncontrolled sector exposure and concentration. They do not establish a portfolio return, selection skill or alpha.",
    ],
}
write("seven-name-price-followthrough-2026-12-14.json", report)

quote_records = []
for old_quote in old_quotes["records"]:
    symbol, isin = old_quote["symbol"], old_quote["quote"]["isin"]
    old_line, old = select(old_rows, symbol, isin, PRIOR_END)
    line, current = select(current_rows, symbol, isin, END)
    assert float(old["ClsPric"]) == old_quote["quote"]["close_inr"]
    assert Decimal(current["PrvsClsgPric"]) == Decimal(old["ClsPric"])
    quote_records.append({**{key: value for key, value in old_quote.items() if key not in {"quote", "observation_note", "identity_match"}},
                          "identity_match": "EXACT_SYMBOL_ISIN_AND_EQ_MATCH_ACROSS_THE11DEC_AND14DEC_OBSERVATIONS",
                          "quote": {"exchange": "NSE", "segment": "CM", "series": "EQ", "isin": isin, "symbol": symbol,
                                    "trade_date": END, "business_date": END, "price_field": "ClsPric", "close_inr": float(current["ClsPric"]),
                                    "close_original_string": current["ClsPric"], "csv_row": line, "csv_member": current_meta["csv_member"],
                                    "raw_sha256": current_meta["raw_sha256"], "csv_sha256": current_meta["csv_sha256"], "source_row_fields": current},
                          "prior_quote": {"trade_date": PRIOR_END, "close_inr": float(old["ClsPric"]), "csv_row": old_line,
                                          "raw_sha256": old_meta["raw_sha256"], "source_row_fields": old},
                          "one_session_raw_price_change_pct": pct(current["ClsPric"], old["ClsPric"]),
                          "observation_note": "14 Dec quote only. The retained scorecard status remains dated 10 Dec. This neither refreshes the judgment nor reconstructs a post-recommendation trade return."})
assert len(quote_records) == 11 and len({row["symbol"] for row in quote_records}) == 11
write("conditional-quotes-2026-12-14.json", {
    "schema_version": 1, "artifact_kind": "APPENDED_DATED_OFFICIAL_QUOTE_OBSERVATIONS",
    "assessment_date_ist": END, "quote_date": END, "prior_quote_date": PRIOR_END, "quote_count": 11,
    "selection_rule": "Retain exactly the eleven first-positive symbols already identified by the broader historical scorecard audit. No new selection.",
    "prior_quote_record": {"path": "prior-conditional-quotes.json", "sha256": digest(ROOT / "prior-conditional-quotes.json")},
    "source": report["source_custody"]["current_stock"], "records": quote_records,
    "fresh_network_fetch_performed": True, "one_session_raw_price_change_calculated": True,
    "post_recommendation_returns_reconstructed": False, "new_recommendations": False,
    "historical_missing_outcomes_filled": False, "historical_statuses_refreshed": False,
    "identity_limits": "Exact ISIN, symbol and EQ series match for 11 Dec and 14 Dec. The older scorecard lacks historical ISIN and exchange fields, so historical identity and action continuity remain uncertified.",
    "interpretation_limits": ["CONTROLPR's withdrawal and CAMS/HDFC later status changes remain visible.",
                              "Pricol's original 10 Dec missing outcome remains unchanged. 11 Dec and 14 Dec are later dated quote observations.",
                              "11 Dec to 14 Dec change is one-session price context, not performance from the original recommendation or a realized trade.",
                              "Price changes omit distributions, full action reconciliation, dealing costs and fills."],
})

validation = {"status": "PASS", "validated_at_utc": datetime.now(timezone.utc).isoformat(),
              "official_http_200_new_sources": 2, "historical_originals_retrieved_with_exact_hash_match": 4,
              "bhavcopy_all_trade_and_business_dates_match": END, "bhavcopy_data_rows": len(current_rows),
              "stock_endpoint_identities_verified": len({row["symbol"] for row in records} | {row["symbol"] for row in quote_records}),
              "same_isin_and_eq_for_all_selected_endpoints": True, "ClsPric_not_LastPric": True,
              "previous_close_field_matches_retained11Dec_original_for_all_selected": True,
              "original_plan_sha256": digest(ROOT / "original-comparison.json"), "original_entry_and_outcome_nulls_preserved": True,
              "registered_horizons_sessions": horizons, "primary_descriptive_horizon_sessions": 252,
              "completed_regular_sessions_after_entry": len(session_dates), "all_registered_horizons_immature": True,
              "seven_name_group_counts": dict(Counter(row["group"] for row in records)),
              "new_filename": "seven-name-price-followthrough-2026-12-14.json", "new_sha256": digest(ROOT / "seven-name-price-followthrough-2026-12-14.json"),
              "quote_filename": "conditional-quotes-2026-12-14.json", "quote_sha256": digest(ROOT / "conditional-quotes-2026-12-14.json"),
              "new_recommendations": False, "economic_return_certified": False, "frozen_experiments_modified": False}
for row in records:
    assert math.isclose(row["raw_price_change_pct"], (row["end_close_inr"] / row["entry_close_inr"] - 1) * 100, abs_tol=1e-10)
write("price-update-validation.json", validation)
print(json.dumps({"status": "PASS", "rows": [{"symbol": row["symbol"], "close": row["end_close_inr"], "raw_price_change_pct": row["raw_price_change_pct"]} for row in records],
                  "groups": groups, "concentration": concentration, "nifty500_price_change_pct": benchmark["raw_price_change_pct"],
                  "session_count": len(session_dates), "horizons": horizons}, indent=2))
