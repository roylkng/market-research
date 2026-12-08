from pathlib import Path
import datetime,hashlib,json,platform,shutil,subprocess,sys
assert platform.python_version()=='3.12.14'
root=Path(__file__).resolve().parent;out=root/'drafts'/'supporting-v001';out.mkdir(parents=True,exist_ok=False)
for fn in ['supporting-input.json','supporting-calculator.py','freeze_supporting.py','results.json']:
    shutil.copyfile(root/fn,out/fn)
cmd=[sys.executable,str(out/'supporting-calculator.py'),str(out),str(out)]
start=datetime.datetime.now(datetime.timezone.utc).isoformat();r=subprocess.run(cmd,capture_output=True,text=True)
(out/'stdout.txt').write_text(r.stdout);(out/'stderr.txt').write_text(r.stderr)
receipt={'started_utc':start,'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':sys.executable,'version':platform.python_version(),'command':cmd,'exit_code':r.returncode,'files':{p.name:{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in out.iterdir() if p.is_file()}}
(out/'run-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(r.stdout);print(r.stderr,file=sys.stderr)
if r.returncode==0:shutil.copyfile(out/'supporting-results.json',root/'supporting-results.json')
raise SystemExit(r.returncode)
