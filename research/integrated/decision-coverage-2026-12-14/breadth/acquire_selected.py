from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from concurrent.futures import ThreadPoolExecutor
import ssl, json, hashlib
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
ROWS = json.loads((ROOT / 'retained-announcements-2026-12-14.json').read_text())
CTX = ssl.create_default_context()
HEADERS = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/151.0 Safari/537.36', 'Accept': 'application/pdf,*/*'}
SELECTED = [138,196,205,142,183,186,25,23,63,275,252,148]

def acquire(i):
    row=ROWS[i]
    name=row['symbol']+'-'+row['seq_id']
    target=ROOT/(name+'.pdf')
    receipt={'source_id':name,'row_index_zero_based':i,'source_response_sha256':hashlib.sha256((ROOT/'retained-announcements-2026-12-14.json').read_bytes()).hexdigest(),
             'symbol':row['symbol'],'isin':row['sm_isin'],'issuer_name':row['sm_name'],'sequence_id':row['seq_id'],'publication_time_as_reported':row['an_dt'],
             'exchange_dissemination_as_reported':row.get('exchdisstime'),'subject_metadata':row['desc'],'requested_url':row['attchmntFile'],
             'started_at_utc':datetime.now(timezone.utc).isoformat(),'tls_verified':True,'voice_summary_used':False}
    try:
        with urlopen(Request(row['attchmntFile'],headers=HEADERS),context=CTX,timeout=30) as response:
            data=response.read()
            receipt.update(status=response.status,final_url=response.url,headers={k:v for k,v in response.headers.items() if k.lower() in {'date','last-modified','etag','content-type','content-length'}})
        target.write_bytes(data)
        receipt.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),path=target.name,captured_at_utc=datetime.now(timezone.utc).isoformat())
        pdf=PdfReader(target)
        pages=[{'page':j+1,'text':p.extract_text() or ''} for j,p in enumerate(pdf.pages)]
        (ROOT/(name+'-pages.json')).write_text(json.dumps(pages,ensure_ascii=False,indent=2)+'\n')
        (ROOT/(name+'.txt')).write_text('\n\n'.join('## Page '+str(p['page'])+'\n'+p['text'] for p in pages))
        receipt.update(pdf_pages=len(pages),source_status='ORIGINAL_ACQUIRED_TEXT_EXTRACTED_PENDING_REVIEW')
    except HTTPError as e:
        data=e.read()
        (ROOT/(name+'.errorbody')).write_bytes(data)
        receipt.update(status=e.code,error=type(e).__name__,error_message=str(e),error_body_path=name+'.errorbody',error_body_sha256=hashlib.sha256(data).hexdigest())
    except Exception as e:
        receipt.update(error=type(e).__name__,error_message=str(e))
    receipt['completed_at_utc']=datetime.now(timezone.utc).isoformat()
    (ROOT/(name+'-receipt.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    return {k:receipt.get(k) for k in ['source_id','status','bytes','pdf_pages','error','error_message']}

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=6) as pool:
        for result in pool.map(acquire,SELECTED):print(json.dumps(result))
