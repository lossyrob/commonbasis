import json
from pathlib import Path
import subprocess
import re

repo="strimzi/strimzi-kafka-operator"
with open("releases.json") as f:
    entries=json.load(f)
selected={}
for limit in ["2025-01-01","2025-07-01"]:
    possible=[r for r in entries if r["published_at"]<limit and re.fullmatch(r"[0-9]+[.][0-9]+[.][0-9]+",r["tag_name"])]
    by_latest=max(possible,key=lambda r:r["published_at"])
    by_highest=max(possible,key=lambda r:tuple(map(int,r["tag_name"].split("."))))
    for r in (by_latest,by_highest):
        version=r["tag_name"]
        if version not in selected:
            commit=subprocess.check_output(["gh","api",f"repos/{repo}/commits/{version}","--jq",".sha"],text=True).strip()
            assert re.fullmatch("[0-9a-f]{40}",commit)
            selected[version]={k:r[k] for k in ["published_at","html_url"]}
            selected[version]["sha"]=commit
            Path(version+".json").write_text(json.dumps({repo:[commit]})+"\n")
print(json.dumps(selected,indent=2))
