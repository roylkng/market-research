from pathlib import Path
import concurrent.futures,urllib.request,ssl,hashlib,json,datetime,fitz
p=Path(__file__).parent
items=[('related-parties-2026-09-30','https://www.elgirubber.com/wp-content/uploads/2026/11/SEP_2026_RPT.pdf'),('sale-agreement-2026-05','https://www.elgirubber.com/wp-content/uploads/2026/06/Regulation-MAY_2026.pdf'),('sale-agreement-2026-07','https://www.elgirubber.com/wp-content/uploads/2026/07/Regulation-JULY_2026.pdf'),('hyderabad-completion-2026-09-09','https://www.elgirubber.com/wp-content/uploads/2026/09/ELGIRUBCO_Hyd_Land_sale_completion_09.09.2026.pdf'),('integrated-filing-2026-09-30','https://www.elgirubber.com/wp-content/uploads/2026/11/IF_SEP_2026.pdf')]
def get(x):
 n,u=x
 r={'source_id':n,'requested_url':u,'started_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'tls_verified':True}
 try:
  with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),context=ssl.create_default_context(),timeout=30) as h:
   b=h.read();r.update(status=h.status,final_url=h.url,headers=dict(h.headers))
  assert b[:4]==b'%PDF',b[:80]
  r.update(captured_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b))
  p.joinpath(n+'.pdf').write_bytes(b)
  d=fitz.open(stream=b,filetype='pdf');r['pdf_pages']=len(d)
  p.joinpath(n+'.txt').write_text('\n'.join('=== PDF PAGE '+str(i+1)+' ===\n'+pg.get_text() for i,pg in enumerate(d)))
 except Exception as e:r['error']=repr(e)
 p.joinpath(n+'.acquisition.json').write_text(json.dumps(r,indent=2))
 return {k:v for k,v in r.items() if k!='headers'}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
 for r in ex.map(get,items):print(json.dumps(r))
