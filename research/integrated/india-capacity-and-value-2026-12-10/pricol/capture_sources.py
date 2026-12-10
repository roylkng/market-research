"""Bounded primary-source capture. Does not modify prior research or source state."""
from __future__ import annotations

import concurrent.futures
import datetime as dt
import hashlib
import json
from pathlib import Path
import urllib.error
import urllib.request

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
ORIGINALS = REPO / "work/india-capacity-value/originals/pricol"
SOURCES = [
    ("issuer-investor-index", "investors.html", "https://pricol.com/investors/", "Current issuer index, bounded discovery only"),
    ("nse-20261208-10", "nse-announcements-20261208-10.json", "https://www.nseindia.com/api/corporate-announcements?index=equities&symbol=PRICOLLTD&from_date=08-12-2026&to_date=10-12-2026", "Targeted NSE announcement query, not comprehensive disclosure coverage"),
    ("nse-20261113-1210", "nse-announcements-20261113-1210.json", "https://www.nseindia.com/api/corporate-announcements?index=equities&symbol=PRICOLLTD&from_date=13-11-2026&to_date=10-12-2026", "Bounded transaction-to-observation filing check"),
    ("board-20261113", "board-20261113.pdf", "https://pricol.com/wp-content/uploads/2026/11/Board-meeting-Outcome-%E2%80%93-13th-Nov-2026.pdf", "Conditional secondary sale, not issuer capital"),
    ("call-20261119", "call-20261119.pdf", "https://pricol.com/wp-content/uploads/2026/11/sedisclosuresigned.pdf", "Management capital explanation and scheduled plant milestones"),
    ("h1-financials", "h1-20260930.pdf", "https://nsearchives.nseindia.com/corporate/PRICOLLTD_04112026152908_sedisclosure.pdf", "30 September balances and H1 cash, issued 4 November"),
    ("september-shareholding", "shareholding-20260930.xml", "https://nsearchives.nseindia.com/corporate/xbrl/SHP_1734677_09102026120055_WEB.xml", "Dated outstanding shares and disclosed existing dilutive claims"),
    ("pricol-rating-20261001", "pricol-rating-20261001.html", "https://www.crisilratings.com/mnt/winshare/Ratings/RatingList/RatingDocs/PricolLimited_October%2001_%202026_RR_406293.html", "Rating premises and facility annexures, not loan contracts"),
    ("p3pl-rating-20261001", "p3pl-rating-20261001.html", "https://www.crisilratings.com/mnt/winshare/Ratings/RatingList/RatingDocs/PricolPrecisionProductsPrivateLimited_October%2001_%202026_RR_405637.html", "Rating premises, dated undrawn sanction and maturity"),
]


def capture(source: tuple[str, str, str, str]) -> dict:
    key, filename, url, scope = source
    record = {"id": key, "url": url, "scope": scope, "observed_at_utc": dt.datetime.now(dt.UTC).isoformat()}
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "*/*"})
        with urllib.request.urlopen(request, timeout=45) as response:
            raw = response.read()
            record.update(status_code=response.status, final_url=response.url, content_type=response.headers.get("Content-Type"))
        path = ORIGINALS / filename
        path.write_bytes(raw)
        record.update(original_path=path.relative_to(REPO).as_posix(), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), status="ORIGINAL_BYTES_CAPTURED_CONTENT_REQUIRES_INSPECTION")
    except Exception as error:
        record.update(status="CAPTURE_FAILED", error=str(error))
    return record


if __name__ == "__main__":
    ORIGINALS.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        records = list(pool.map(capture, SOURCES))
    (HERE / "source-manifest.json").write_text(json.dumps({"scope": "Primary documents freshly retrieved. Inspection status recorded separately in source notes.", "sources": records}, indent=2) + "\n")
    for record in records:
        print(record["id"], record["status"], record.get("bytes"), record.get("error", ""))
