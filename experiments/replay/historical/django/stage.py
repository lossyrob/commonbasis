"""Create an offline checkout limited to the ancestors of the pre-change commit."""
from pathlib import Path
import csv
import json
import shlex
import shutil
import subprocess
import sys


def data(file):
    return Path(file).read_text(encoding="utf-8")


def git(folder, *args):
    return subprocess.check_output(["git", *args], cwd=folder, text=True).strip()


def setup(name, role, pin):
    folder=Path("jobs")/name
    folder.mkdir(parents=True)
    git(folder,"init","-q","-b","main")
    git(folder,"fetch","-q","--no-tags",str(Path("before.bundle").absolute()),"refs/heads/before")
    git(folder,"checkout","-q","-B","main","FETCH_HEAD")
    assert git(folder,"rev-parse","HEAD")==pin
    assert git(folder,"rev-list","--count","--all")=="33283"
    assert not git(folder,"remote")
    assert git(folder,"for-each-ref","--format=%(refname)")=="refs/heads/main"
    # Remove the fetch receipt containing the local bundle location.
    (folder/".git/FETCH_HEAD").unlink()
    ticket=data("parent.md" if role=="prior" else "ticket.md")
    if role=="cue":
        ticket+="\n"+data("cue.md")
    if role=="note":
        shutil.copyfile("jobs/Juniper/delivery.md",folder/"review.md")
        ticket+="\nA review of the preceding commit is available in review.md if useful.\n"
    (folder/"task.md").write_text(ticket+"\n"+data("instructions.md"))
    exe=shlex.quote(str(Path("venv/bin/python").absolute()))
    script=f"""#!/bin/sh
start=$(date +%s)
status=0
PYTHONPATH="$PWD" PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 {exe} -B "$@" || status=$?
printf '%s %s %s\\n' "$start" "$(date +%s)" "$status" >> .calls
exit "$status"
"""
    (folder/"py").write_text(script)
    (folder/"py").chmod(0o755)
    print(name,pin,len(ticket.encode()),flush=True)


if __name__=="__main__":
    pin=json.loads(data("pins.json"))["before"]
    for row in csv.DictReader(data("labels.tsv").splitlines(),delimiter="\t"):
        if row["id"] in sys.argv[1:]:
            setup(row["id"],row["role"],pin)
