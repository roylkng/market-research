"""Fetch exact source bytes. Appends receipts and never overwrites captures."""
import concurrent.futures
import datetime as dt
import hashlib
import json
import pathlib
import sys
import urllib.request
import urllib.error

ROOT = pathlib.Path(__file__).resolve().parent

def capture(row):
    stamp = dt.datetime.now(dt.timezone.utc).isoformat()
    dest = ROOT / "originals" / row["filename"]
    if dest.exists():
        return {"source_id": row["id"], "result": "skipped_existing_no_overwrite", "path": str(dest.relative_to(ROOT))}
    receipt = dict(source_id=row["id"], requested_url=row["url"], retrieved_at_utc=stamp,
                   publication_date=row.get("publication_date"), period_scope=row.get("scope"),
                   path=str(dest.relative_to(ROOT)))
    try:
        req = urllib.request.Request(row["url"], headers={"User-Agent": "Mozilla/5.0 research source verification"})
        with urllib.request.urlopen(req, timeout=40) as response:
            blob = response.read()
            receipt.update(http_status=response.status, final_url=response.url,
                           content_type=response.headers.get("Content-Type"))
        dest.write_bytes(blob)
        receipt.update(result="captured", bytes=len(blob), sha256=hashlib.sha256(blob).hexdigest())
    except urllib.error.HTTPError as err:
        blob = err.read()
        failed = dest.with_name(dest.name + ".http-error")
        failed.write_bytes(blob)
        receipt.update(result="http_error", http_status=err.code, error=str(err),
                       path=str(failed.relative_to(ROOT)), bytes=len(blob), sha256=hashlib.sha256(blob).hexdigest())
    except Exception as err:
        receipt.update(result="failed", error=f"{type(err).__name__}: {err}")
    return receipt

if __name__ == "__main__":
    source_file = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "source_requests.json")
    rows = json.loads(source_file.read_text())
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(capture, rows))
    with (ROOT / "capture_receipts.jsonl").open("a") as stream:
        for result in results:
            stream.write(json.dumps(result, sort_keys=True) + "\n")
            print(json.dumps(result, sort_keys=True))
