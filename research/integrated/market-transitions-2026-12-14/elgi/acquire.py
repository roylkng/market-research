from pathlib import Path
from datetime import datetime,timezone
import urllib.request,ssl,hashlib,json,fitz,concurrent.futures
p=Path(__file__).parent
sources=[('sale-plan-2026-02-12','https://www.elgirubber.com/wp-content/uploads/2026/06/Regulation-FEB_2026.pdf'),('prior-sale-2026-06-25','https://www.elgirubber.com/wp-content/uploads/2026/06/ELGIRUBCO_LAND-SALE_25.06.2026.pdf'),('annual-report-2025-26','https://www.elgirubber.com/wp-content/uploads/2026/07/Annual-Report-2025-26.pdf'),('quarterly-compliance-2026-09-30','https://www.elgirubber.com/wp-content/uploads/2026/11/QC_SEP_2026.pdf')]
def run(x):
 n,u=x;r=dict(source_id=n,requested_url=u,started_at_utc=datetime.now(timezone.utc).isoformat(),tls_verification=True)
 try:
  with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),context=ssl.create_default_context(),timeout=30) as a:
   b=a.read();r.update(status=a.status,final_url=a.url,headers=dict(a.headers),captured_at_utc=datetime.now(timezone.utc).isoformat(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
  assert b.startswith(b'%PDF')
  (p/(n+'.pdf')).write_bytes(b);d=fitz.open(stream=b,filetype='pdf')
  (p/(n+'.txt')).write_text('\n\n'.join('PAGE '+str(i+1)+'\n'+v.get_text() for i,v in enumerate(d)));r['pages']=len(d)
 except Exception as e:r['error']=str(e)
 (p/(n+'.acquisition.json')).write_text(json.dumps(r,indent=2))
 return {k:v for k,v in r.items() if k!='headers'}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 for r in pool.map(run,sources):print(json.dumps(r))
