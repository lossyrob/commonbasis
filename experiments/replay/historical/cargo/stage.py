"""Separate Cargo review checkouts. No networking."""
import csv
import shlex
import shutil
import sys
import subprocess as sp
from pathlib import Path

def stage(name,variant,role):
    dest=Path("jobs")/name
    dest.mkdir(parents=True)
    def git(*args,**opts):
        return sp.check_output(["git",*args],cwd=dest,**opts).strip()
    git("init","-q","-b","main")
    git("fetch","-q","--no-tags",str(Path("before.bundle").resolve()),"refs/heads/before")
    git("checkout","-q","-B","main","FETCH_HEAD")
    (dest/".git/FETCH_HEAD").unlink()
    assert git("rev-parse","HEAD")==b"92d8826ed4b7dfd5dd60c75bcc86da4032b00899"
    assert not git("remote")
    assert git("rev-list","--count","--all")==b"12901"
    (dest/"scratch").mkdir()
    def add(tool,binary):
        p=dest/".bins"
        p.mkdir(exist_ok=True)
        shutil.copy2(Path("built")/binary,p/tool)
        compiler=shlex.quote(sp.check_output(["rustup","which","rustc"],text=True).strip())
        body=f"""#!/bin/sh
set -eu
root=$(cd "$(dirname "$0")" && pwd)
export SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk
export RUSTC={compiler}
export CARGO_HOME="$root/.home"
export CARGO_NET_OFFLINE=true
export CARGO_PROFILE_DEV_DEBUG=0
export CARGO_TARGET_DIR="${{CARGO_TARGET_DIR:-$root/.out-{tool}}}"
first=$(date +%s)
status=0
"$root/.bins/{tool}" "$@" || status=$?
printf '%s %s %s {tool} %s\\n' "$first" "$(date +%s)" "$status" "$*" >> "$root/.calls"
exit "$status"
"""
        (dest/tool).write_text(body)
        (dest/tool).chmod(0o755)
    add("base","before")
    if variant=="before":
        text=Path(role+".md").read_text()
    else:
        add("proposal",variant)
        prod="primary" if variant=="independent" else "alternate"
        for patch in [prod,"requested"]:
            git("apply","-",input=Path(patch+".diff").read_bytes())
        text=Path("candidate.md").read_text()
        if role=="cue":
            text+="\n"+Path("prompt.md").read_text()
        if role=="prior":
            for id,folder in (("Atlas","smoke"),("Elbe","onboard")):
                (dest/"team"/folder).mkdir(parents=True)
                shutil.copyfile(Path("jobs")/id/"handoff.md",dest/"team"/folder/"handoff.md")
            shutil.copytree("jobs/Atlas/sample",dest/"team/smoke/sample",symlinks=True)
            text+="\nEarlier team notes and a smoke example are available in team/ if useful.\n"
    (dest/"task.md").write_text(text+"\n"+Path("environment.md").read_text())
    print(name,role,flush=True)

if __name__=="__main__":
    for job in csv.DictReader(Path("roles.tsv").read_text().splitlines(),delimiter="\t"):
        if job["id"] in sys.argv[1:]:
            stage(**{"name":job["id"],"variant":job["variant"],"role":job["role"]})
