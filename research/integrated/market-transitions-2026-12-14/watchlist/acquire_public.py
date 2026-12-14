from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, build_opener, HTTPCookieProcessor, HTTPSHandler
from urllib.error import HTTPError
from http.cookiejar import CookieJar
from urllib.parse import urlencode
import ssl, json, hashlib

ROOT=Path(__file__).resolve().parent
CTX=ssl.create_default_context()
OPENER=build_opener(HTTPCookieProcessor(CookieJar()),HTTPSHandler(context=CTX))
HEADERS={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/151.0 Safari/537.36','Accept':'application/json,text/plain,*/*','Accept-Language':'en-US,en;q=0.9'}

def acquire(name,url):
    info={'name':name,'requested_url':url,'started_at_utc':datetime.now(timezone.utc).isoformat(),'tls_certificate_verification':True}
    try:
        with OPENER.open(Request(url,headers=HEADERS),timeout=25) as response:
            raw=response.read()
            info.update(status=response.status,final_url=response.url,headers={k:v for k,v in response.headers.items() if k.lower() in {'content-type','content-length','last-modified','etag','date'}},redirects_observed=response.url!=url)
        (ROOT/name).write_bytes(raw)
        info.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),captured_at_utc=datetime.now(timezone.utc).isoformat(),body_path=name)
    except HTTPError as error:
        raw=error.read()
        failure_name=name+'.errorbody'
        (ROOT/failure_name).write_bytes(raw)
        info.update(status=error.code,error=type(error).__name__,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),body_path=failure_name,final_url=error.url)
    except Exception as error:
        info.update(error=type(error).__name__,message=str(error))
    info['completed_at_utc']=datetime.now(timezone.utc).isoformat()
    (ROOT/(name+'.acquisition.json')).write_text(json.dumps(info,indent=2)+'\n')
    print(json.dumps(info))
    return info

if __name__=='__main__':
    warm=acquire('nse-session.html','https://www.nseindia.com/get-quotes/equity?symbol=LT')
    for name,path,params in [
        ('announcements-2026-12-14.json','corporate-announcements',{'index':'equities','from_date':'14-12-2026','to_date':'14-12-2026'}),
        ('integrated-financials-2026-12-14.json','integrated-filing-results',{'index':'equities','from_date':'14-12-2026','to_date':'14-12-2026'}),
    ]:
        acquire(name,'https://www.nseindia.com/api/'+path+'?'+urlencode(params))
    for name,url in [
        ('rhi-investor-presentation-2026-12-01.pdf','https://ir.rhimagnesita.com/wp-content/uploads/2026/12/rhi-magnesita-nv-analyst-and-investor-presentation-1-december-2026.pdf'),
        ('foseco-announcements-2026.html','https://www.fosecoindia.com/en/investors/announcements/2026.html'),
    ]:
        acquire(name,url)
