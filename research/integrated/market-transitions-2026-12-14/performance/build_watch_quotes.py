"""Extract dated quote context for existing question-linked watches."""

import csv
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
prior = ROOT.parent / "tega/prior-event-routing.json"
target = ROOT / "prior-watch-identities.json"
shutil.copy2(prior, target)
identities = json.loads(target.read_text())["symbol_coverage"]
rows = list(csv.DictReader(io.StringIO((ROOT / "BhavCopy_NSE_CM_0_0_0_20261214_F_0000.csv").read_text(encoding="utf-8-sig"), newline="")))
receipt = json.loads((ROOT / "BhavCopy_NSE_CM_0_0_0_20261214_F_0000.csv.zip.acquisition.json").read_text())
order = ["TEGA", "SHARDAMOTR", "CMSINFO", "PRICOLLTD", "VINCOFE", "RATEGAIN", "GULFOILLUB", "SWARAJENG", "VESUVIUS", "FOSECOIND"]
records = []
for symbol in order:
    identity = next(row for row in identities if row["symbol"] == symbol)
    matched = [(line, row) for line, row in enumerate(rows, 2) if row["TckrSymb"] == symbol and row["SctySrs"] == "EQ"]
    assert len(matched) == 1
    line, row = matched[0]
    assert row["ISIN"] == identity["isin"]
    assert row["TradDt"] == row["BizDt"] == "2026-12-14"
    assert row["FinInstrmTp"] == "STK" and row["Sgmt"] == "CM" and row["Src"] == "NSE" and row["SsnId"] == "F1"
    assert Decimal(row["ClsPric"]) > 0
    records.append({"symbol": symbol, "isin": row["ISIN"], "series": "EQ", "question_id": identity["question_id"],
                    "issuer_name": row["FinInstrmNm"], "date": "2026-12-14", "close_inr": float(row["ClsPric"]),
                    "close_original_string": row["ClsPric"], "price_field": "ClsPric", "csv_row": line,
                    "source_row_fields": row, "historical_return": None,
                    "identity_match": "EXACT_SYMBOL_ISIN_AND_EQ_MATCH_TO_RETAINED_WATCH_IDENTITY",
                    "new_recommendation": False, "new_valuation_execution": False})
report = {"schema_version": 1, "classification": "DATED_WATCHLIST_QUOTE_CONTEXT_ONLY", "quote_date": "2026-12-14",
          "observed_at_utc": datetime.now(timezone.utc).isoformat(), "quote_count": len(records),
          "selection": "The ten existing question-linked watch symbols. This is not a new screen or ranking.",
          "source_url": receipt["requested_url"], "captured_at_utc": receipt["captured_at_utc"],
          "source_zip": "BhavCopy_NSE_CM_0_0_0_20261214_F_0000.csv.zip", "source_zip_sha256": receipt["sha256"],
          "source_csv": "BhavCopy_NSE_CM_0_0_0_20261214_F_0000.csv",
          "source_csv_sha256": hashlib.sha256((ROOT / "BhavCopy_NSE_CM_0_0_0_20261214_F_0000.csv").read_bytes()).hexdigest(),
          "prior_identity_record": "prior-watch-identities.json", "prior_identity_record_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
          "records": records, "historical_returns_calculated": False, "new_recommendations": False,
          "valuation_reruns": False, "fills_claimed": False,
          "limits": ["These are final dated closes, not intraday or last-trade observations.",
                     "A quote does not establish that an unresolved company evidence question has cleared.",
                     "Matching current and retained identity does not certify a complete corporate-action chain."]}
(ROOT / "watchlist-quotes-2026-12-14.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
lines = ["# Existing-watch quote context: 14 December 2026", "", "Official final NSE CM EQ closes, acquired at 18:49 IST. Each symbol and ISIN matches the retained watch identity. No valuation, recommendation or historical return is updated.", "", "| Symbol | ISIN | 14 Dec close, ₹ | Original CSV row |", "|---|---|---:|---:|"]
lines.extend(f"| {row['symbol']} | {row['isin']} | {row['close_inr']:,.2f} | {row['csv_row']} |" for row in records)
lines.extend(["", f"Source: [{receipt['requested_url']}]({receipt['requested_url']}). Exact ZIP SHA-256: `{receipt['sha256']}`.", "", "The JSON preserves the entire selected source rows, question IDs, archive identity and actual acquisition time."])
(ROOT / "watchlist-quotes-2026-12-14.md").write_text("\n".join(lines) + "\n")
print(json.dumps({"status": "PASS", "quotes": [{key: row[key] for key in ("symbol", "isin", "close_inr", "csv_row")} for row in records]}, indent=2))
