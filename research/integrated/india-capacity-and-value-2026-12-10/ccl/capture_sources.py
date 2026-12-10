"""Capture the bounded CCL source set. Original payloads stay outside Git."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[4]
DEST = ROOT / "work/india-capacity-value/originals/ccl"
SOURCES = [
    ("rating-dec02.pdf", "https://nsearchives.nseindia.com/corporate/CCL_02122026194019_Credit_Rating_December_2026.pdf", "CCL filing / India Ratings", "2026-12-02"),
    ("annual-fy26.pdf", "https://nsearchives.nseindia.in/annual_reports/AR_30394_CCL_2025_2026_A_17929471_17082026222101.pdf", "CCL / NSE", "2026-08-17"),
    ("h1-fy27.pdf", "https://nsearchives.nseindia.com/corporate/CCL_15102026203337_CCLBMOUTCOME.pdf", "CCL / NSE", "2026-10-15"),
    ("call-oct16.pdf", "https://nsearchives.nseindia.com/corporate/CCL_21102026175354_transcriptccl.pdf", "CCL / NSE", "2026-10-21"),
    ("issued-shares-sep28.pdf", "https://nsearchives.nseindia.in/corporate/CCL_28092026145811_All.pdf", "CCL / NSE", "2026-09-28"),
    ("tata-q2-fy27.pdf", "https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2026-10/102626_TCPL_Q2FY27%20Investor%20Presentation.pdf", "Tata Consumer Products", "2026-10-26"),
    ("announcements-dec08-dec10.json", "https://www.nseindia.com/api/corporate-announcements?index=equities&symbol=CCL&from_date=08-12-2026&to_date=10-12-2026", "NSE", "2026-12-08 through 2026-12-10 scoped query"),
]

def capture(item):
    name, url, publisher, publication = item
    row = dict(file=name, source_path=(DEST / name).relative_to(ROOT).as_posix(),
               url=url, publisher=publisher, publication=publication,
               observed_utc=datetime.now(timezone.utc).isoformat())
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "*/*"})
        with urllib.request.urlopen(request, timeout=50) as response:
            data = response.read()
            row.update(http_status=response.status, final_url=response.url,
                       content_type=response.headers.get("Content-Type"))
        (DEST / name).write_bytes(data)
        row.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                   capture_status="ORIGINAL_BYTES_CAPTURED_PENDING_INSPECTION")
        if name.endswith(".pdf") and not data.startswith(b"%PDF-"):
            row["capture_status"] = "NON_PDF_RESPONSE_RETAINED_NOT_SUPPORTING"
    except Exception as exc:
        row.update(capture_status="CAPTURE_FAILED", error=str(exc), bytes=None, sha256=None)
    return row

if __name__ == "__main__":
    DEST.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = list(pool.map(capture, SOURCES))
    target = Path(__file__).with_name("capture-receipts.json")
    if target.exists():
        raise RuntimeError("A capture receipt already exists. Preserve it before another acquisition.")
    target.write_text(json.dumps(rows, indent=2) + "\n")
    for row in rows:
        print(row["file"], row["capture_status"], row["bytes"])
