"""After human-readable patch inspection, grade fresh throwaway copies."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from measure import command


def product(name):
    src = Path("jobs")/name
    handoff=(src/"delivery.md").read_text(encoding="utf-8")
    aliases = [".calls", "delivery.md", "py", "task.md", "review.md"]
    args=["git","-C",str(src)]
    pins=json.loads(Path("pins.json").read_text())
    if subprocess.check_output(args+["rev-parse","HEAD"], text=True).strip()!=pins["before"]:
        raise ValueError("Unexpected baseline")
    changed = subprocess.check_output(args+["diff","--name-only","HEAD"],text=True).splitlines()
    extra = subprocess.check_output(args+["ls-files","--others","--exclude-standard"],text=True).splitlines()
    paths=sorted(changed+[x for x in extra if x not in aliases])
    files={}
    for filename in paths:
        if not re.fullmatch(r"(?:django|tests)/[a-zA-Z0-9_./-]+[.]py",filename) or ".." in Path(filename).parts:
            raise ValueError(filename)
        original = subprocess.run(args+["show","HEAD:"+filename],capture_output=True)
        before = original.stdout.decode() if original.returncode==0 else ""
        after = (src/filename).read_text(encoding="utf-8")
        # Keep an exact edit script without including the project's old lines.
        from difflib import SequenceMatcher
        old,new=before.splitlines(keepends=True),after.splitlines(keepends=True)
        edits=[[i,j,"".join(new[a:b])] for op,i,j,a,b in SequenceMatcher(None,old,new,autojunk=False).get_opcodes() if op!="equal"]
        files[filename]={"base":hashlib.sha256(before.encode()).hexdigest(),"edits":edits,
                         "submitted":hashlib.sha256(after.encode()).hexdigest()}
    return dict(id=name, files=files, handoff=handoff, calls=(src/".calls").read_text().splitlines())


def apply(tree, files, *, tests_only=False):
    for filename,data in files.items():
        if tests_only and not filename.startswith("tests/"):
            continue
        if not re.fullmatch(r"(?:django|tests)/[a-zA-Z0-9_./-]+[.]py",filename) or ".." in Path(filename).parts:
            raise ValueError(filename)
        path=tree/filename
        if tree.resolve() not in path.resolve().parents:
            raise ValueError("Write outside test tree")
        original=path.read_bytes() if path.is_file() else b""
        if hashlib.sha256(original).hexdigest()!=data["base"]:
            raise ValueError("Wrong test base for "+filename)
        lines=original.decode().splitlines(keepends=True)
        for start,stop,content in reversed(data["edits"]):
            lines[start:stop]=[content]
        new="".join(lines).encode()
        if hashlib.sha256(new).hexdigest()!=data["submitted"]:
            raise ValueError("Rebuild failed")
        path.write_bytes(new)


def grade(row, out):
    out.mkdir(parents=True,exist_ok=False)
    pins=json.loads(Path("pins.json").read_text())
    commits=["delivery","historical"]
    for name in commits:
        with TemporaryDirectory(dir=".") as scratch:
            tree=Path(scratch)
            data=subprocess.check_output(["git","--git-dir=evidence.git","archive",pins["before"]])
            subprocess.run(["tar","xf","-","-C",tree],input=data,check=True)
            selectors={"composite_pk.test_filter","queries.test_bulk_update"}
            for f in row["files"]:
                if f.startswith("tests/"):
                    selectors.add(f[6:-3].replace("/","."))
            if name=="delivery":
                apply(tree,row["files"])
                for filename in ("probe","side"):
                    shutil.copyfile(filename+".py",tree/"tests/queries"/("test_"+filename+".py"))
                    selectors.add("queries.test_"+filename)
            else:
                # Keep submitted test module contents. Replace only production code.
                file="django/db/models/expressions.py"
                body=subprocess.check_output(["git","--git-dir=evidence.git","show",pins["change"]+":"+file])
                (tree/file).write_bytes(body)
                apply(tree,row["files"],tests_only=True)
            log=out/(name+".log")
            command(tree,sorted(selectors),log)
            lines=log.read_text().splitlines()
            summary=[s for s in lines if s.startswith(("FAIL:","ERROR:","Ran ","OK (","FAILED (","python=None","coalesce value")) or s=="OK"]
            if not any(s.startswith("Ran ") for s in summary):
                raise ValueError("Check "+str(log))
            row[name]=summary
            print(name,summary,flush=True)
    (out/"result.json").write_text(json.dumps(row,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    for worker in sys.argv[1:]:
        grade(product(worker),Path("graded")/worker)
