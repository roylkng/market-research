"""Bounded primary-source acquisition. Never run on replay or silently overwrite."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / 'work/india-capacity-value/originals/cms'
LANE = Path(__file__).parent
SOURCES = {
    'annual_fy26.pdf': 'https://nsearchives.nseindia.com/annual_reports/AR_30753_CMSINFO_2025_2026_A_8261846_27082026202233.pdf',
    'h1fy27.pdf': 'https://nsearchives.nseindia.com/corporate/CMSINFO_13112026211617_OutcomeofBoardMeetingfinal.pdf',
    'call_h1fy27.pdf': 'https://nsearchives.nseindia.com/corporate/CMSINFO_18112026164906_TranscriptSEIntimationsd.pdf',
    'presentation_h1fy27.pdf': 'https://nsearchives.nseindia.com/corporate/CMSINFO_13112026205917_InvestorCallPresentation.pdf',
    'agm_voting.pdf': 'https://nsearchives.nseindia.com/corporate/Voting_543441_21092026231123.pdf',
    'announcements_20261128_20261210.json': 'https://www.nseindia.com/api/corporate-announcements?index=equities&symbol=CMSINFO&from_date=28-11-2026&to_date=10-12-2026',
    'sast_20261128_20261210.json': 'https://www.nseindia.com/api/corporate-sast-reg29?index=equities&symbol=CMSINFO&from_date=28-11-2026&to_date=10-12-2026',
    'rbi_oct2026.html': 'https://www.rbi.org.in/scripts/ATMView.aspx?atmid=188',
    'rbi_oct2025.html': 'https://www.rbi.org.in/scripts/ATMView.aspx?atmid=176',
    'rbi_psi_oct2026.html': 'https://www.rbi.org.in/scriptS/PSIUserView.aspx?Id=65',
    'cms_ir_index.html': 'https://www.cms.com/investor-relations',
}

def acquire(item):
    name, url = item
    dest = OUT / name
    if dest.exists():
        raise FileExistsError(dest)
    start = datetime.now(timezone.utc).isoformat()
    row = {'id': name, 'requested_url': url, 'observed_at_utc': start}
    try:
        request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': '*/*'})
        with urllib.request.urlopen(request, timeout=45) as response:
            payload = response.read()
            row.update(final_url=response.url, http_status=response.status, content_type=response.headers.get('content-type'))
        dest.write_bytes(payload)
        row.update(relative_original_path=dest.relative_to(ROOT).as_posix(), bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())
        if name.endswith('.pdf'):
            row['status'] = 'ORIGINAL_PDF_BYTES_CAPTURED' if payload.startswith(b'%PDF') else 'RESPONSE_CAPTURED_NOT_PDF'
        elif name.endswith('.json'):
            try:
                data=json.loads(payload)
                row['status']='ORIGINAL_JSON_RESPONSE_CAPTURED'
                row['response_rows']=len(data) if isinstance(data,list) else None
            except ValueError:
                row['status']='RESPONSE_CAPTURED_NOT_JSON'
        else:
            row['status']='ORIGINAL_HTML_RESPONSE_CAPTURED_PENDING_CONTENT_INSPECTION'
    except Exception as exc:
        row.update(status='RETRIEVAL_FAILED',error=repr(exc))
    return row

if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    manifest=LANE/'capture-01.json'
    if manifest.exists():
        raise FileExistsError(manifest)
    with ThreadPoolExecutor(max_workers=5) as pool:
        rows=list(pool.map(acquire,SOURCES.items()))
    manifest.write_text(json.dumps(rows,indent=2)+'\n')
    print(json.dumps([{k:r.get(k) for k in ('id','status','bytes','response_rows','error')} for r in rows],indent=2))
