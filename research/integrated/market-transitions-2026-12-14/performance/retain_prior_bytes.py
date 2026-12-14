"""Retain exact already-published market originals without rewriting old clocks."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import ssl
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent
PRIOR = json.loads((ROOT / "prior-followthrough.json").read_text())
BASE = "https://raw.githubusercontent.com/roylkng/market-research/39dce8f7aca568a7c86d36427e7eabcc45a66666/research/integrated/intelligence-implementation-2026-12-13/recovery/"
(ROOT / "prior-originals").mkdir(exist_ok=True)


def retain(key):
    prior = PRIOR[key]
    path = ROOT / "prior-originals" / Path(prior["path"]).name
    url = BASE + prior["path"]
    receipt = {"role": key, "source_origin": "EXACT_RETAINED_REPOSITORY_ORIGINAL",
               "retrieval_url": url, "expected_sha256": prior["sha256"],
               "original_source_url": prior["original_url"],
               "original_capture_clock_from_retained_receipt": prior["retained_captured_at_utc"],
               "started_at_utc": datetime.now(timezone.utc).isoformat(),
               "tls_certificate_and_hostname_verification": True}
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(request, timeout=35, context=ssl.create_default_context()) as response:
            data = response.read()
            digest = hashlib.sha256(data).hexdigest()
            receipt.update({"status": response.status, "final_url": response.geturl(), "bytes": len(data),
                            "headers": {k: v for k, v in response.headers.items() if k.lower() not in {"set-cookie", "authorization", "proxy-authorization"}}, "sha256": digest,
                            "matches_original": digest == prior["sha256"],
                            "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
                            "local_file": str(path.relative_to(ROOT))})
            path.write_bytes(data)
    except Exception as error:
        receipt.update({"status": "RETRIEVAL_FAILED", "error": str(error),
                        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(), "matches_original": False})
    (ROOT / "prior-originals" / (key + ".receipt.json")).write_text(json.dumps(receipt, indent=2) + "\n")
    return receipt


with ThreadPoolExecutor(max_workers=4) as pool:
    receipts = list(pool.map(retain, ["entry_stock_source", "end_stock_source", "entry_price_index_source", "end_price_index_source"]))
print(json.dumps([{k: r.get(k) for k in ("role", "status", "bytes", "sha256", "matches_original", "error")} for r in receipts], indent=2))
