from pathlib import Path
from datetime import datetime,timezone
import urllib.request,ssl,hashlib,json,concurrent.futures
ROOT=Path(__file__).parent
sources=[
('results-2026-11-05','https://nsearchives.nseindia.in/corporate/TEGA_05112026145213_Intimation_Outcome_Board_Meeting_sd.pdf'),
('presentation-2026-11-05','https://nsearchives.nseindia.in/corporate/TEGA_05112026160744_Intimation_of_Investor_ppt_sd.pdf')]

def run(x):
 name,url=x
 receipt={'source_id':name,'requested_url':url,'started_at_utc':datetime.now(timezone.utc).isoformat(),'tls_verification':True}
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0','Accept':'application/pdf,*/*'})
  with urllib.request.urlopen(req,context=ssl.create_default_context(),timeout=35) as res:
   data=res.read()
   receipt.update(status=res.status,final_url=res.url,headers=dict(res.headers),captured_at_utc=datetime.now(timezone.utc).isoformat(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
  assert data.startswith(b'%PDF'),data[:80]
  (ROOT/(name+'.pdf')).write_bytes(data)
  import fitz
  doc=fitz.open(stream=data,filetype='pdf')
  texts=[p.get_text() for p in doc]
  (ROOT/(name+'.txt')).write_text('\n\n'.join('PAGE '+str(i+1)+'\n'+t for i,t in enumerate(texts)))
  receipt['pages']=len(texts)
 except Exception as e: receipt['error']=str(e)
 (ROOT/(name+'.acquisition.json')).write_text(json.dumps(receipt,indent=2)+'\n')
 return {k:v for k,v in receipt.items() if k not in ['headers']}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 for r in pool.map(run,sources): print(json.dumps(r))
