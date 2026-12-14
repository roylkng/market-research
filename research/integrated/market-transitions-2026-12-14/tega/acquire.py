from pathlib import Path
from datetime import datetime,timezone
import urllib.request,ssl,hashlib,json,concurrent.futures
ROOT=Path(__file__).parent
sources=[
('subsidiary-update-2026-12-08','https://nsearchives.nseindia.in/corporate/TEGA_08122026153008_Intimation_update_on_material_subsidiary_sd.pdf'),
('earnings-transcript-2026-11-05','https://nsearchives.nseindia.in/corporate/TEGA_12112026115602_Intimation_of_Transcript_of_Earnings_Call_sd.pdf'),
('postal-ballot-2026-08-19','https://nsearchives.nseindia.in/corporate/TEGA_19082026174221_Intimation_of_Postal_Ballot_Notice_sd.pdf'),
('transaction-close-2026-06-01','https://nsearchives.nseindia.in/corporate/TEGA_01062026225456_Press_Release_Closing_sd.pdf')]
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
