"""Capture the public originals used by the dated global outlook.

Run explicitly. This script is not part of CI and never updates older packets.
Blocked responses remain excluded. A retained page is not proof of every claim.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.request import Request, urlopen

from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
WORK = Path('/workspace/scratch/7b209a17c4b0/work/global-outlook-and-discovery-2026-12-02/outlook')


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skipped = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'noscript'):
            self.skipped += 1

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'noscript'):
            self.skipped = max(0, self.skipped - 1)

    def handle_data(self, data):
        if not self.skipped and data.strip():
            self.parts.append(data.strip())


def capture(item):
    target = WORK / (item['id'] + ('.pdf' if item.get('format') == 'pdf' else '.html'))
    result = dict(item)
    result['observed_at_utc'] = datetime.now(timezone.utc).isoformat()
    try:
        request = Request(item['url'], headers={'User-Agent': 'Mozilla/5.0 (compatible; public research)'})
        with urlopen(request, timeout=45) as response:
            result.update(http_status=response.status, resolved_url=response.url)
            raw = response.read()
        if item.get('format') == 'pdf':
            if not raw.startswith(b'%PDF'):
                raise ValueError('Response is not an original PDF')
            target.write_bytes(raw)
            reader = PdfReader(target)
            result['pages'] = len(reader.pages)
            sample = '\n'.join(p.extract_text() or '' for p in reader.pages)
        else:
            html = raw.decode('utf-8', errors='replace')
            parser = VisibleText()
            parser.feed(html)
            sample = re.sub(r'\s+', ' ', ' '.join(parser.parts))
            if len(sample) < 500 or re.search(r'^(Access Denied|Just a moment)', sample, re.I):
                raise ValueError('Short or blocked response, excluded from source custody')
            if item.get('required_text') and item['required_text'].casefold() not in sample.casefold():
                raise ValueError('Required source text absent, capture excluded')
            target.write_bytes(raw)
            title = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
            result['title'] = unescape(title.group(1)).strip() if title else None
        (WORK / (item['id'] + '.txt')).write_text(sample)
        result.update(capture_status='ORIGINAL_BYTES_CAPTURED', local_path=str(target), bytes=len(raw), sha256=sha256(raw).hexdigest())
    except Exception as exc:
        result.update(capture_status='CAPTURE_FAILED_OR_UNVERIFIED', error=str(exc), local_path=None, bytes=None, sha256=None)
    print(json.dumps({'id': item['id'], 'status': result['capture_status'], 'bytes': result.get('bytes')}), flush=True)
    return result


if __name__ == '__main__':
    WORK.mkdir(parents=True, exist_ok=True)
    items = json.loads((HERE / 'source-plan.json').read_text())
    manifest_path = HERE / 'source-manifest.json'
    prior = json.loads(manifest_path.read_text())['records'] if manifest_path.exists() else []
    by_id = {record['id']: record for record in prior}
    pending = [item for item in items if item['id'] not in by_id]
    with ThreadPoolExecutor(max_workers=5) as pool:
        for record in pool.map(capture, pending):
            by_id[record['id']] = record
    records = [by_id[item['id']] for item in items]
    manifest_path.write_text(json.dumps({'assessment_date_ist': '2026-12-02', 'records': records}, indent=2) + '\n')
