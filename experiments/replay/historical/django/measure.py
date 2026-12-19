"""Independent check and focused control at historic Django commits."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
from time import perf_counter


def command(folder, test_list, file):
    python = str(Path("venv/bin/python").absolute())
    env = dict(os.environ, PYTHONPATH=str(folder.absolute()), PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1")
    start=perf_counter()
    with file.open("w") as stream:
        status=subprocess.run([python,"-B","tests/runtests.py","--parallel","1","-v","2",*test_list],
                              cwd=folder,env=env,stdout=stream,stderr=subprocess.STDOUT,timeout=300)
    print(file.name,status.returncode,round(perf_counter()-start,2),flush=True)


def grade(folder,tag,logs):
    target=folder/"tests/queries/test_historical_canary.py"
    if target.exists():
        raise ValueError("Clean checkout required")
    shutil.copyfile("probe.py",target)
    command(folder, ["queries.test_historical_canary","composite_pk.test_filter","queries.test_bulk_update"], logs/(tag+".log"))


if __name__=="__main__":
    out=Path(sys.argv[1])
    out.mkdir()
    for name,ref in json.loads(Path("pins.json").read_text()).items():
        tree=out/name
        tree.mkdir()
        data=subprocess.check_output(["git","--git-dir=evidence.git","archive",ref])
        subprocess.run(["tar","-xf","-","-C",tree],input=data,check=True)
        grade(tree,name,out)
