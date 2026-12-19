from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
from keep import archive
from measure import command
import shutil
import subprocess

out=Path(sys.argv[1])
out.mkdir()
pins=json.loads(Path("pins.json").read_text())
for name, rev in {"previous":"before^", **pins, "narrow":pins["change"]}.items():
    with TemporaryDirectory(dir=".") as dest:
        tree=Path(dest)
        archive(tree,rev)
        if name=="narrow":
            patch=subprocess.check_output(["git","--git-dir=evidence.git","diff",pins["reported"],pins["repair"],"--","django/db/models/expressions.py"])
            subprocess.run(["git","apply","-"],input=patch,cwd=tree,check=True)
        shutil.copyfile("condition.py", tree/"tests/queries/test_read_write.py")
        log=out/(name+".log")
        command(tree,["queries.test_read_write"],log)
        for line in log.read_text().splitlines():
            if line.startswith(("ERROR","FAIL","predicate=", "Ran ", "OK","AssertionError")):
                print(line,flush=True)
