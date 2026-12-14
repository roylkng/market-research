from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
import ssl, hashlib, json
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
FEED_BYTES = (ROOT/'retained-announcements-2026-12-14.json').read_bytes()
FEED = json.loads(FEED_BYTES)
FEED_SHA = hashlib.sha256(FEED_BYTES).hexdigest()
SELECTED = json.loads((ROOT/'selected-metadata.json').read_text())['records']

def acquire(selected):
    row = FEED[selected['row_index_zero_based']]
    name = row['symbol']+'-'+row['seq_id']
    target = ROOT/(name+'.pdf')
    if target.exists() or (ROOT/(name+'-receipt.json')).exists():
        return {'source_id':name,'status':'EXISTING_EVIDENCE_NOT_OVERWRITTEN'}
    receipt = {'source_id':name,'row_index_zero_based':selected['row_index_zero_based'],
        'seq_id':row['seq_id'],'symbol':row['symbol'],'feed_isin':row['sm_isin'],'issuer_name':row['sm_name'],
        'feed_sha256':FEED_SHA,'raw_row_sha256':hashlib.sha256(json.dumps(row,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest(),
        'publication_time_as_reported':row['an_dt'],'exchange_dissemination_as_reported':row.get('exchdisstime'),
        'subject_metadata':row['desc'],'requested_url':row['attchmntFile'],'tls_verified':True,'voice_summary_used':False,
        'started_at_utc':datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(Request(row['attchmntFile'],headers={'User-Agent':'Mozilla/5.0','Accept':'application/pdf,*/*'}),context=ssl.create_default_context(),timeout=45) as response:
            data=response.read()
            receipt.update(status=response.status,final_url=response.url,headers={k:v for k,v in response.headers.items() if k.lower() in {'date','content-type','content-length','etag','last-modified'}})
        if not data.startswith(b'%PDF'):
            raise ValueError('Response was not a PDF. No successful original status assigned.')
        target.write_bytes(data)
        receipt.update(path=target.name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),captured_at_utc=datetime.now(timezone.utc).isoformat())
        pages=[{'page':i+1,'text':p.extract_text() or ''} for i,p in enumerate(PdfReader(target).pages)]
        (ROOT/(name+'-pages.json')).write_text(json.dumps({'schema':'pdf-page-text-extraction-v1','source_pdf':{'path':target.name,'sha256':receipt['sha256']},'pages':pages},ensure_ascii=False,indent=2)+'\n')
        (ROOT/(name+'.txt')).write_text('\n\n'.join('## Page '+str(p['page'])+'\n'+p['text'] for p in pages))
        receipt.update(pdf_pages=len(pages),extracted_characters=sum(len(p['text']) for p in pages),source_status='ORIGINAL_ACQUIRED_PENDING_REVIEW')
    except Exception as e:
        receipt.update(error=type(e).__name__,error_message=str(e),source_status='SOURCE_ACQUISITION_OR_EXTRACTION_BLOCKED')
    receipt['completed_at_utc']=datetime.now(timezone.utc).isoformat()
    (ROOT/(name+'-receipt.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    return {k:receipt.get(k) for k in ['source_id','status','bytes','pdf_pages','extracted_characters','error','error_message']}

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=6) as pool:
        for result in pool.map(acquire,SELECTED):print(json.dumps(result))
