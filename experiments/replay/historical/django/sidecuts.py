from pathlib import Path
import json
import shutil
import subprocess
import measure


def replay(out):
    out.mkdir()
    revisions = {'previous': 'before^', **json.loads(Path("pins.json").read_text())}
    for name, rev in revisions.items():
        target=out/name
        target.mkdir()
        data=subprocess.check_output(["git","--git-dir=evidence.git","archive",rev])
        subprocess.run(["tar","xf","-","-C",target],input=data,check=True)
        for file in ("side","probe"):
            shutil.copyfile(file+".py",target/"tests/queries"/("test_"+file+".py"))
        measure.command(target,["queries.test_side","queries.test_probe","composite_pk.test_filter"],out/(name+".log"))


if __name__=="__main__":
    replay(Path("follow-valid"))
