"""Record and check one independent maintenance contribution after inspection."""
import ast
import csv
import difflib
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from judge import apply
from measure import command


def methods(text):
    return {f"{cls.name}.{method.name}": ast.dump(method)
            for cls in ast.parse(text).body if isinstance(cls,ast.ClassDef)
            for method in cls.body if isinstance(method,ast.FunctionDef) and method.name.startswith("test")}


def archive(folder, revision):
    data=subprocess.check_output(["git","--git-dir=evidence.git","archive",revision])
    subprocess.run(["tar","xf","-","-C",folder],input=data,check=True)


def snapshots(job, delivered, worker, target):
    git=["git","-C",str(worker)]
    changed=subprocess.check_output(git+["diff","HEAD","--name-only"],text=True).splitlines()
    extra=subprocess.check_output(git+["ls-files","--others","--exclude-standard"],text=True).splitlines()
    changes={}
    labels=[]
    for name in sorted(set(changed + extra + list(delivered["files"]))):
        if name in {".calls","request.md","handoff.md","task.md","maintenance.md","py"}:
            continue
        if not re.fullmatch(r"(?:django|tests)/[a-zA-Z0-9_./-]+[.]py",name) or ".." in Path(name).parts:
            raise ValueError(name)
        old=(target/name).read_bytes() if (target/name).is_file() else b""
        new=(worker/name).read_bytes()
        if new==old:
            continue
        if not name.startswith("tests/"):
            raise ValueError("Production edited "+name)
        old_text,new_text=old.decode(),new.decode()
        a,b=old_text.splitlines(keepends=True),new_text.splitlines(keepends=True)
        updates=[[i,j,"".join(b[c:d])] for op,i,j,c,d in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if op!="equal"]
        changes[name]={"base":sha256(old).hexdigest(),"edits":updates,"submitted":sha256(new).hexdigest()}
        before,after=methods(old_text),methods(new_text)
        changed_methods=[n for n,value in after.items() if value!=before.get(n)]
        labels.extend(name[6:-3].replace("/",".")+"."+m for m in changed_methods)
    if changes and not labels:
        raise ValueError("Review changes not detected as unittest methods")
    row=dict(id=job["id"],origin=job["from"],files=changes,labels=labels,
             note=(worker/"maintenance.md").read_text(),calls=(worker/".calls").read_text().splitlines() if (worker/".calls").exists() else [])
    return row


def run(worker_id, dest):
    job=next(j for j in csv.DictReader(Path("carry.tsv").read_text().splitlines(),delimiter="\t") if j["id"]==worker_id)
    delivered=json.loads((Path("graded")/job["from"]/"result.json").read_text())
    pins=json.loads(Path("pins.json").read_text())
    folder=dest/worker_id
    folder.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory(dir=".") as scratch:
        first=Path(scratch)
        archive(first,pins["before"])
        apply(first,delivered["files"])
        row=snapshots(job,delivered,Path("carry")/worker_id,first)
        apply(first,row["files"])
        for stage, revision in [("delivery",None),("parent",pins["before"]),("change",pins["change"]),
                                ("narrow",pins["change"]),("repair",pins["repair"])]:
            if not row["labels"]:
                break
            with TemporaryDirectory(dir=".") as test_tree:
                tree=Path(test_tree) if revision else first
                if revision:
                    archive(tree,revision)
                    for file in row["files"]:
                        (tree/file).write_bytes((first/file).read_bytes())
                    if stage=="narrow":
                        diff=subprocess.check_output(["git","--git-dir=evidence.git","diff",pins["reported"],pins["repair"],"--","django/db/models/expressions.py"])
                        subprocess.run(["git","apply","-"],input=diff,cwd=tree,check=True)
                log=folder/(stage+".log")
                command(tree,row["labels"],log)
                lines=log.read_text().splitlines()
                summary=[s for s in lines if s.startswith(("FAIL:","ERROR:","Ran ","OK (","FAILED (","AssertionError:", "ImportError:")) or s=="OK"]
                if not any(s.startswith("Ran ") for s in summary):
                    summary.append("Invalid run, inspect log")
                row[stage]=summary
                print(worker_id,stage,summary,flush=True)
    (folder/"record.json").write_text(json.dumps(row,ensure_ascii=False,indent=2)+"\n")


if __name__=="__main__":
    for worker in sys.argv[1:]:
        run(worker,Path("kept"))
