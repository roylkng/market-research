from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

folder=Path(__file__).resolve().parent
receipt=folder/"execution-receipt.json"
if receipt.exists():
    raise RuntimeError("Review invocation already retained. Preserve any new run separately.")
command=[sys.executable,str(folder/"review.py"),"--check-originals"]
started=datetime.now(timezone.utc).isoformat()
run=subprocess.run(command,capture_output=True,text=True)
(folder/"stdout.txt").write_text(run.stdout)
(folder/"stderr.txt").write_text(run.stderr)
files={}
for name in ("review.py","run_review.py","input.json","review-results.json","stdout.txt","stderr.txt"):
    p=folder/name
    if p.exists():
        data=p.read_bytes()
        files[name] = {"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
receipt.write_text(json.dumps({"started_utc":started,"finished_utc":datetime.now(timezone.utc).isoformat(),"command":command,"runtime":sys.version,"returncode":run.returncode,"files":files,"new_independent_market_trials":0,"new_fdr_evidence":0},indent=2)+"\n")
print(run.stdout,end="")
print(run.stderr,end="",file=sys.stderr)
raise SystemExit(run.returncode)
