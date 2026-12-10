"""Retain primary coffee competitor documents for a bounded economic challenge."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen

PACKET = Path(__file__).resolve().parent
ORIGINALS = PACKET.parents[2] / 'work/india-capacity-value/originals/competition'
SOURCES = [
    dict(id='COMP-TATA-2023', name='tata-vietnam-expansion-20231130.pdf',
         url='https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2023-12/capacity-expansion-by-tata-coffee-vietnam-company-limited.pdf',
         source_date='2023-11-30', source_scope='Issuer capacity approval, not commissioning or current project cost.'),
    dict(id='COMP-TATA-FY26', name='tata-fy26-solubles.html',
         url='https://www.tataconsumer.com/iar-2025-26/delivering-on-strategy/build-new-opportunities/',
         source_date='FY2025-26, exact publication date not established on this webpage',
         source_scope='Issuer annual-report narrative, expected commissioning in following fiscal year.'),
    dict(id='COMP-LDC-2023', name='ldc-instanta-vietnam-20230929.html',
         url='https://www.ldc.com/vn/en/press-releases/louis-dreyfus-company-and-instanta-inaugurate-instant-coffee-joint-venture-in-vietnam/',
         source_date='2023-09-29', source_scope='Historical operator release, reported facility size and capabilities, not December2026 utilization.'),
    dict(id='COMP-OFI-2026', name='ofi-plma-2026.html',
         url='https://www.ofi.com/en-us/news-and-events/events/event-plma-2026',
         source_date='Event dated2026-05-19 to2026-05-20, webpage publication date not established',
         source_scope='Supplier marketing capabilities, no audited shares, margins or buyer-retention proof.'),
]


def capture(source):
    row = source.copy()
    row['observed_at_utc'] = datetime.now(timezone.utc).isoformat()
    try:
        request = Request(row['url'], headers={'User-Agent': 'Mozilla/5.0'})
        with urlopen(request, timeout=40) as response:
            raw = response.read()
            row.update(http_status=response.status, final_url=response.url,
                       content_type=response.headers.get('Content-Type'))
        target = ORIGINALS / row['name']
        target.write_bytes(raw)
        row.update(path='competition/' + row['name'], bytes=len(raw),
                   sha256=hashlib.sha256(raw).hexdigest(), capture_status='ORIGINAL_BYTES_RETAINED')
        assert (raw.startswith(b'%PDF') if row['name'].endswith('.pdf') else b'<html' in raw[:10000].lower()), 'Unexpected payload signature'
    except Exception as exc:
        row.update(capture_status='CAPTURE_OR_FORMAT_FAILED', error=repr(exc))
    return row


if __name__ == '__main__':
    ORIGINALS.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(capture, SOURCES))
    (PACKET / 'competition-sources.json').write_text(json.dumps(records, indent=2) + '\n')
    print(json.dumps(records, indent=2))
