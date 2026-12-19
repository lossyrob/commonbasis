"""Adjudicate submitted Cargo cases. Inspect contributors' code before execution."""
import json
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def run(exe, task):
    with tempfile.TemporaryDirectory(dir=".") as tmp:
        tmp = Path(tmp).resolve()
        env = {k: os.environ[k] for k in ("RUSTC", "PATH", "SDKROOT", "TMPDIR") if k in os.environ}
        env.update(CARGO_TARGET_DIR=str(tmp/"target"), CARGO_HOME=str(tmp/"home"),
                   CARGO_NET_OFFLINE="true", CARGO_PROFILE_DEV_DEBUG="0")
        if task=="smoke":
            shutil.copytree("jobs/Atlas/sample", tmp/"sample")
            calls=[("run","--quiet","--","red blue"),("test","--test","counts_fixture"),
                   ("run","--quiet","--","red blue"),
                   ("run","--quiet","--features","atlas-word-tools/test-fixtures","--","red blue")]
        elif task=="nested":
            shutil.copytree("jobs/Teal/scratch/artifact-probe/nested_optional", tmp/"sample",
                            ignore=shutil.ignore_patterns("Cargo.lock","target"))
            calls=[("build","-Z","bindeps")]
        else:
            shutil.copytree(Path("jobs/Rose/scratch")/task, tmp/"sample")
            calls={"host-edge":[("build","-Z","unstable-options","--unit-graph"),("run", "-v")],
                   "targeted":[("run","-Z","bindeps"),("run","-Z","bindeps","-F","tool"),("tree","-Z","bindeps","-F","tool")],
                   "optional-macro":[("build",),("build","-F","macro-impl")]}[task]
        for command,*flags in calls:
            args=[exe,command,"--offline","--manifest-path","sample/Cargo.toml"]
            if task=="smoke":
                args.extend(["-p","atlas-word-count"])
            p=subprocess.run(args+flags,cwd=tmp,env=env,capture_output=True,text=True,timeout=60)
            rec=dict(name=exe.name,case=task,command=command,flags=flags,status=p.returncode,
                     sha256=hashlib.sha256(exe.read_bytes()).hexdigest())
            if "--unit-graph" in flags and not p.returncode:
                units=json.loads(p.stdout)["units"]
                rec["bridge"]=[dict(features=u["features"],deps=[units[d["index"]]["target"]["name"] for d in u["dependencies"]])
                               for u in units if u["target"]["name"]=="bridge"]
            if command in ("tree","run"):
                rec["lines"]=p.stdout.replace(str(tmp),".").splitlines()
            if task=="host-edge" and command=="run":
                rec["flags"]=[dict(feature="feature=" in line,leaf="--extern leaf" in line)
                              for line in p.stderr.splitlines() if "--crate-name bridge " in line]
            if p.returncode:
                rec["errors"]=[s.replace(str(tmp),".") for s in p.stderr.splitlines() if
                    s.startswith("error") or "features did not find" in s or "panicked at" in s][:5]
            yield rec


if __name__=="__main__":
    for variant in sys.argv[1:]:
        for task in ("nested","optional-macro","targeted","host-edge","smoke"):
            for rec in run(Path(variant).resolve(),task):
                print(json.dumps(rec),flush=True)
