from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
import ssl, json, hashlib
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
SOURCES = [
    ('PETRONET-2026-03-03-force-majeure', 'https://www.petronetlng.in/documents/d/pertonetlng/cdfmqatargas33-pdf'),
    ('PETRONET-2026-09-30-results', 'https://www.petronetlng.in/documents/d/pertonetlng/ufr30092026-pdf'),
    ('LANCER-2026-11-06-results', 'https://lancerline.com/uploads/investor/2f45b10a68691415cd50f8ff4c66fc5c.pdf'),
]

WRAPPED_RESULT_SOURCES = {'PETRONET-2026-09-30-results', 'LANCER-2026-11-06-results'}

def page_extraction_document(name, pages, original_pdf_bytes):
    if name not in WRAPPED_RESULT_SOURCES:
        return pages
    prior_array_bytes = (json.dumps(pages, ensure_ascii=False, indent=2)+'\n').encode('utf-8')
    return {
        'schema': 'pdf-page-text-extraction-v1',
        'source_pdf': {'path': name+'.pdf', 'sha256': hashlib.sha256(original_pdf_bytes).hexdigest()},
        'pages': pages,
        'extraction_provenance': {
            'page_text_changed': False,
            'original_array_sha256': hashlib.sha256(prior_array_bytes).hexdigest(),
            'original_array_bytes': len(prior_array_bytes),
            'original_array_encoding': 'UTF-8',
            'original_array_serialization': 'json.dumps(pages, ensure_ascii=False, indent=2) plus one trailing newline',
            'reversible': True,
            'reason': 'Wrap only the two historical results extractions in an object for source-artifact accounting. The original pages array is preserved without changes.'
        }
    }

def acquire(item):
    name, url = item
    receipt = dict(source_id=name, requested_url=url,
        source_role='prior_primary_disclosure_for_bounded_comparison',
        started_at_utc=datetime.now(timezone.utc).isoformat(), tls_verified=True)
    try:
        with urlopen(Request(url, headers={'User-Agent':'Mozilla/5.0','Accept':'application/pdf,*/*'}), context=ssl.create_default_context(), timeout=45) as response:
            data=response.read()
            receipt.update(status=response.status, final_url=response.url, headers={k:v for k,v in response.headers.items() if k.lower() in {'date','last-modified','etag','content-type','content-length'}})
        path=ROOT/(name+'.pdf')
        path.write_bytes(data)
        receipt.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), path=path.name, captured_at_utc=datetime.now(timezone.utc).isoformat())
        pdf=PdfReader(path)
        pages=[dict(page=i+1,text=p.extract_text() or '') for i,p in enumerate(pdf.pages)]
        (ROOT/(name+'-pages.json')).write_text(json.dumps(page_extraction_document(name,pages,data),ensure_ascii=False,indent=2)+'\n')
        (ROOT/(name+'.txt')).write_text('\n\n'.join('## Page '+str(p['page'])+'\n'+p['text'] for p in pages))
        receipt.update(pdf_pages=len(pages), source_status='ORIGINAL_ACQUIRED_TEXT_EXTRACTED_PENDING_REVIEW')
    except Exception as e:
        receipt.update(error=type(e).__name__, error_message=str(e))
    receipt['completed_at_utc']=datetime.now(timezone.utc).isoformat()
    (ROOT/(name+'-receipt.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    return {k:receipt.get(k) for k in ['source_id','status','bytes','pdf_pages','error','error_message']}

if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:
        for result in pool.map(acquire,SOURCES): print(json.dumps(result))
