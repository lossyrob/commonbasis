"""Do unchanged maintenance additions distinguish the immediate historical repair?"""
import csv
from difflib import unified_diff
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from time import perf_counter
from keep import archive,command
from judge import apply

def read(name):
    return json.loads(Path(name).read_text())

def measurement():
    pins=read("pins.json")
    with TemporaryDirectory(dir=".") as folder:
        root=Path(folder)
        base=root/"delivery"
        base.mkdir()
        archive(base,pins["before"])
        original={}
        for stage in ("reported","repair"):
            tree=root/stage
            tree.mkdir()
            archive(tree,pins[stage])
            original[stage]=tree
        for job in csv.DictReader(Path("carry.tsv").read_text().splitlines(),delimiter="\t"):
            worker=job["id"]
            record=read(f"kept/{worker}/record.json")
            old=read("graded/"+job["from"]+"/result.json")
            content=[]
            for name in record["files"]:
                if not name.startswith("tests/") or len(record["files"])!=1:
                    raise ValueError(name)
                parent=(base/name).read_bytes()
                if name in old["files"]:
                    apply(base,{name:old["files"][name]})
                before=(base/name).read_text().splitlines(keepends=True)
                apply(base,record["files"])
                after=(base/name).read_text().splitlines(keepends=True)
                patch="".join(unified_diff(before,after,fromfile="a/"+name,tofile="b/"+name))
                (base/name).write_bytes(parent)
                for stage,tree in original.items():
                    raw=(tree/name).read_bytes()
                    result=subprocess.run(["git","apply","-"],input=patch,text=True,cwd=tree,capture_output=True)
                    row=dict(worker=worker,cut=stage,patch_bytes=len(patch.encode()),applied=result.returncode==0)
                    if result.returncode:
                        row["error"]=result.stderr.strip()
                    else:
                        log=Path("compare-output",f"{worker}-{stage}.log")
                        start=perf_counter()
                        command(tree,record["labels"],log)
                        row["seconds"]=round(perf_counter()-start,3)
                        row["results"]=[s for s in log.read_text().splitlines() if s.startswith(("FAIL:","ERROR:","Ran ","OK","FAILED","AssertionError:"))]
                        row["matched"]=all((tree/name).read_text().count(label.split(".")[-1]+"(")==1 for label in record["labels"])
                    (tree/name).write_bytes(raw)
                    content.append(row)
            yield content

if __name__=="__main__":
    Path("compare-output").mkdir()
    with open("compare-output/observations.jsonl","x") as out:
        for batch in measurement():
            print(json.dumps(batch),file=out,flush=True)
