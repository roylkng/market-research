"""Preserve exact numerical executions, including failures, before any revision."""
import datetime as dt
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys

ROOT=pathlib.Path(__file__).resolve().parent
tag=sys.argv[1]
dest=ROOT/'drafts'/tag
dest.mkdir(parents=True,exist_ok=False)
for name in ('inputs.json','calculate.py'):
    shutil.copy2(ROOT/name,dest/name)
receipt={'draft':tag,'started_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),
         'command':[sys.executable,str(dest/'calculate.py')],'runtime':sys.version,
         'purpose':sys.argv[2] if len(sys.argv)>2 else 'Material numerical evaluation'}
result=subprocess.run(receipt['command'],cwd=dest,capture_output=True,text=True)
(dest/'stdout.txt').write_text(result.stdout)
(dest/'stderr.txt').write_text(result.stderr)
receipt.update(exit_code=result.returncode,finished_at_utc=dt.datetime.now(dt.timezone.utc).isoformat())
receipt['files']={str(p.relative_to(dest)):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(dest.rglob('*')) if p.is_file()}
(dest/'execution_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(result.stdout)
if result.stderr:print(result.stderr,file=sys.stderr)
print(json.dumps({'draft':tag,'exit_code':result.returncode,'path':str(dest)}))
sys.exit(result.returncode)
