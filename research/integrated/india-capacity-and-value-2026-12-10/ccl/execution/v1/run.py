"""Preserve this result-producing invocation, including unsuccessful attempts."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

folder=Path(__file__).resolve().parent
receipt=folder/"execution-receipt.json"
if receipt.exists():
    raise RuntimeError("Invocation already retained. Use a new revision for another run.")
command=[sys.executable,str(folder/"calculate.py")]
started=datetime.now(timezone.utc).isoformat()
run=subprocess.run(command,capture_output=True,text=True)
(folder/"stdout.txt").write_text(run.stdout)
(folder/"stderr.txt").write_text(run.stderr)
files={}
for name in ("input.json","calculate.py","run.py","stdout.txt","stderr.txt","results.json","annual-paths.csv"):
    path=folder/name
    if path.exists():
        payload=path.read_bytes()
        files[name]={"bytes":len(payload),"sha256":hashlib.sha256(payload).hexdigest()}
receipt.write_text(json.dumps({"started_utc":started,"finished_utc":datetime.now(timezone.utc).isoformat(),
                              "command":command,"runtime":sys.version,"returncode":run.returncode,
                              "files":files,"independent_market_trials":0,
                              "classification":"Dependent analyst capacity-choice arithmetic, not market validation."},indent=2)+"\n")
print(run.stdout,end="")
print(run.stderr,end="",file=sys.stderr)
raise SystemExit(run.returncode)
