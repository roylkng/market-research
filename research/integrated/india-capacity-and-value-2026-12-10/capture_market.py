"""Capture dated official NSE originals and selected rows, without changing models."""
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
from urllib.request import Request, urlopen
import zipfile

PACKET = Path(__file__).resolve().parent
REPO = PACKET.parents[2]
ORIGINALS = REPO / 'work/india-capacity-value/originals/market'
REQUESTS = [
    ('nse-equities-20261210.zip', 'https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261210_F_0000.csv.zip'),
    ('nse-indices-20261210.csv', 'https://archives.nseindia.com/content/indices/ind_close_all_10122026.csv'),
]
SYMBOLS = {'CCL', 'PRICOLLTD', 'CMSINFO', 'RATEGAIN', 'AJANTPHARM', 'KIRLPNU', 'HDFCBANK', 'ICICIBANK', 'TCS'}


def main():
    ORIGINALS.mkdir(parents=True, exist_ok=True)
    records, rows, indices = [], [], []
    for filename, url in REQUESTS:
        observed = datetime.now(timezone.utc).isoformat()
        request = Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': '*/*'})
        try:
            if (ORIGINALS / filename).exists():
                raw = (ORIGINALS / filename).read_bytes()
                prior = json.loads((PACKET / 'reviews/market-capture-initial.json').read_text())
                record = next(r.copy() for r in prior if r['path'] == 'market/' + filename)
                assert record['sha256'] == hashlib.sha256(raw).hexdigest()
                record['parsed_at_utc'] = observed
                record['prior_parser_error'] = record.pop('error', None)
                record['limitation'] = 'Reparsed the exact original bytes after correcting symbol and index-name selectors. Current prices are completed closes, not fills.'
            else:
                with urlopen(request, timeout=45) as response:
                    raw = response.read()
                    content_type = response.headers.get('Content-Type')
                    final_url = response.url
                    status = response.status
                (ORIGINALS / filename).write_bytes(raw)
                record = dict(path='market/' + filename, url=url, final_url=final_url,
                              observed_at_utc=observed, status=status, content_type=content_type,
                              bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
            if filename.endswith('.zip'):
                with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                    members = archive.namelist()
                    assert len(members) == 1, members
                    contents = archive.read(members[0]).decode('utf-8-sig')
                all_rows = list(csv.DictReader(io.StringIO(contents)))
                rows = [r for r in all_rows if r['TckrSymb'] in SYMBOLS and r['SctySrs'] == 'EQ']
                assert {r['TckrSymb'] for r in rows} == SYMBOLS
                assert {r['TradDt'] for r in rows} == {'2026-12-10'}
                record.update(status_scope='OFFICIAL_COMPLETED_EQ_CLOSE', archive_member=members[0], row_count=len(all_rows))
            else:
                contents = raw.decode('utf-8-sig')
                all_rows = list(csv.DictReader(io.StringIO(contents)))
                indices = [r for r in all_rows if r.get('Index Name', '').upper() in {'NIFTY 50', 'NIFTY 500', 'NIFTY MIDCAP 150', 'NIFTY SMALLCAP 250', 'NIFTY BANK'}]
                assert len(indices) >= 2
                assert {r['Index Date'] for r in indices} == {'10-12-2026'}
                record.update(status_scope='OFFICIAL_INDEX_DATED_ROWS', row_count=len(all_rows))
            records.append(record)
        except Exception as exc:
            records.append(dict(url=url, observed_at_utc=observed, status_scope='CAPTURE_FAILED', error=repr(exc)))
    (PACKET / 'market-sources.json').write_text(json.dumps(records, indent=2) + '\n')
    observation = dict(reference_date='2026-12-10', timezone='Asia/Calcutta',
                       scope='Selected EQ closing prices and index observations, not executions or an operating-model refresh.',
                       equities=rows, indices=indices)
    (PACKET / 'market-reference.json').write_text(json.dumps(observation, indent=2) + '\n')
    print(json.dumps(dict(sources=records, closes=[{k:r[k] for k in ('TckrSymb','ISIN','TradDt','ClsPric','LastPric','PrvsClsgPric')} for r in rows], indices=indices), indent=2))


if __name__ == '__main__':
    main()
