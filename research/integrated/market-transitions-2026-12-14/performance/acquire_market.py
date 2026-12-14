"""Capture bounded official end-of-day source bytes with actual acquisition clocks."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import ssl
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent
REQUESTS = [
    ("BhavCopy_NSE_CM_0_0_0_20261214_F_0000.csv.zip", "https://nsearchives.nseindia.in/content/cm/BhavCopy_NSE_CM_0_0_0_20261214_F_0000.csv.zip"),
    ("ind_close_all_14122026.csv", "https://archives.nseindia.com/content/indices/ind_close_all_14122026.csv"),
]


def acquire(item):
    filename, url = item
    context = ssl.create_default_context()
    receipt = {"requested_url": url, "started_at_utc": datetime.now(timezone.utc).isoformat(),
               "tls_certificate_and_hostname_verification": True,
               "source_origin": "HTTP_RESPONSE_BYTES", "expected_session": "2026-12-14"}
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "*/*", "Referer": "https://www.nseindia.in/"})
    try:
        with urllib.request.urlopen(request, timeout=35, context=context) as response:
            data = response.read()
            receipt.update({"status": response.status, "final_url": response.geturl(),
                            "headers": {k: v for k, v in response.headers.items() if k.lower() not in {"set-cookie", "authorization", "proxy-authorization"}}, "captured_at_utc": datetime.now(timezone.utc).isoformat(),
                            "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "local_file": filename})
            (ROOT / filename).write_bytes(data)
    except urllib.error.HTTPError as error:
        data = error.read()
        failure_name = filename + ".http-error"
        (ROOT / failure_name).write_bytes(data)
        receipt.update({"status": error.code, "final_url": error.geturl(), "headers": {k: v for k, v in error.headers.items() if k.lower() not in {"set-cookie", "authorization", "proxy-authorization"}},
                        "captured_at_utc": datetime.now(timezone.utc).isoformat(), "bytes": len(data),
                        "sha256": hashlib.sha256(data).hexdigest(), "local_file": failure_name, "accepted": False})
    except Exception as error:
        receipt.update({"status": "TRANSPORT_ERROR", "error": str(error), "captured_at_utc": datetime.now(timezone.utc).isoformat(), "accepted": False})
    (ROOT / (filename + ".acquisition.json")).write_text(json.dumps(receipt, indent=2) + "\n")
    return receipt


with ThreadPoolExecutor(max_workers=2) as pool:
    receipts = list(pool.map(acquire, REQUESTS))
print(json.dumps([{k: r.get(k) for k in ("local_file", "status", "bytes", "sha256", "captured_at_utc", "error")} for r in receipts], indent=2))
