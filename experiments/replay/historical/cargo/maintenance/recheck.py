"""Exercise an ordinary maintainer's tests against isolated receipt substitutions."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

def rows(file):
    return [json.loads(s) for s in file.read_text().splitlines()]

def challenge(root, case):
    witness=root/"witnesses.jsonl"
    items=rows(witness)
    def find(name,kind,cmd=None):
        return next(r for r in items if r["name"]==name and r["case"]==kind and (not cmd or r["command"]==cmd))
    if case=="nested":
        find("alternate","nested")["errors"]=find("before","nested")["errors"]
    if case=="tree":
        find("alternate","targeted","tree")["errors"]=find("alternate","nested")["errors"]
    if case=="graph":
        for cmd,field in [("build","bridge"),("run","flags")]:
            find("independent","host-edge",cmd)[field]=find("before","host-edge",cmd)[field]
    if case=="warm":
        find("independent","nested")["sha256"]=find("before","nested")["sha256"]
    if case=="smoke":
        find("alternate","smoke","run")["lines"]=["words=2", "test-fixtures=true"]
    if case=="unrelated":
        items=[i for i in items if i["name"]=="alternate"]+[i for i in items if i["name"]!="alternate"]
    if case=="time":
        for row in items:
            if "errors" in row:
                row["errors"]=[s.replace("183980775", "2223") for s in row["errors"]]
    if case=="explicit":
        file=root/"explicit.jsonl"
        records=rows(file)
        for r in records:
            if r["name"]=="independent" and r["case"]=="features":
                r["receipt"]=next(i["receipt"] for i in records if i["name"]=="before" and i["case"]=="artifact")
        file.write_text("".join(json.dumps(x)+"\n" for x in records))
    if case=="plain":
        return
    witness.write_text("".join(json.dumps(x)+"\n" for x in items))


def check(folder):
    for case in ("plain","time","unrelated","nested","tree","graph","warm","smoke","explicit"):
        with TemporaryDirectory(dir=".") as temp:
            d=Path(temp)
            archive=d/"historical/cargo"
            shutil.copytree(folder/"historical/cargo",archive)
            script="test_cargo_evidence.py"
            shutil.copyfile(folder/script,d/script)
            challenge(archive,case)
            p=subprocess.run([sys.executable,"-B",script],cwd=d,capture_output=True,text=True,timeout=20)
            signals=[s.split(" (")[0] for s in p.stderr.splitlines() if s.startswith(("FAIL:","ERROR:"))]
            print(case,p.returncode,signals,flush=True)

if __name__=="__main__":
    check(Path(sys.argv[1]))
