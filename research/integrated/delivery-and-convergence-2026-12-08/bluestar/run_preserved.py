"""Freeze exact pre-execution numerical input/code, execute, retain success/failure."""
from pathlib import Path
import datetime,hashlib,json,platform,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parent
assert platform.python_version()=='3.12.14'
name=sys.argv[1]
dest=ROOT/'drafts'/name
dest.mkdir(parents=True,exist_ok=False)
for fn in ['input.json','calculator.py','run_preserved.py']:
    shutil.copyfile(ROOT/fn,dest/fn)
start=datetime.datetime.now(datetime.timezone.utc).isoformat()
command=[sys.executable,str(dest/'calculator.py'),str(dest/'input.json'),str(dest)]
r=subprocess.run(command,capture_output=True,text=True)
(dest/'stdout.txt').write_text(r.stdout)
(dest/'stderr.txt').write_text(r.stderr)
receipt={'draft':name,'started_utc':start,'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python_executable':sys.executable,'python_version':platform.python_version(),'command':command,'exit_code':r.returncode,'status':'completed' if r.returncode==0 else 'failed','files':{}}
for f in sorted(dest.iterdir()):
    if f.is_file():receipt['files'][f.name]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size}
(dest/'run-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(r.stdout,end='');print(r.stderr,end='',file=sys.stderr)
print(json.dumps({'draft':name,'exit_code':r.returncode,'receipt':str(dest/'run-receipt.json')}))
if r.returncode==0:
    for fn in ['results.json','annual-cash-paths.csv']:
        shutil.copyfile(dest/fn,ROOT/fn)
raise SystemExit(r.returncode)
