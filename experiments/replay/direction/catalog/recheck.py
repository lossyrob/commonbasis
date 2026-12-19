"""Run reviewed catalog checks in temporary copies against frozen example revisions."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

import yaml

HOME = Path(__file__).resolve().parent
BINARY = "61c2c3db2ce5280b9e2b4ba4539587b6c83d60d81e3c64b0c490a991f41e5286"


def correction(root):
    profile = root / "source/charts/cluster/examples/recovery-pg_basebackup.yaml"
    doc = yaml.safe_load(profile.read_text())
    old = doc["recovery"]["pgBaseBackup"]
    new = dict(host=old["sourceHost"], username=old["sourceUsername"],
               passwordSecret=dict(create=False, name=old["existingPasswordSecret"]))
    doc["recovery"]["pgBaseBackup"] = {"source": new}
    profile.write_text(yaml.safe_dump(doc, sort_keys=False))
    return new


def witness(root, env, expected):
    path = root / "source/charts/cluster"
    result = subprocess.run([str(root / "tools/helm"), "template", "catalog", str(path),
                             "--namespace", "demo", "--kube-version", "1.31.0", "--values",
                             str(path / "examples/recovery-pg_basebackup.yaml")],
                            env=env, check=True, capture_output=True, text=True, timeout=30)
    spec = next(value["spec"] for value in yaml.safe_load_all(result.stdout)
                if value and value["kind"] == "Cluster")
    source = spec["bootstrap"]["pg_basebackup"]["source"]
    server = next(item for item in spec["externalClusters"] if item["name"] == source)
    con = server["connectionParameters"]
    return dict(host=con["host"] == expected["host"], user=con["user"] == expected["username"],
                secret=server["password"]["name"] == expected["passwordSecret"]["name"],
                key=server["password"]["key"] == "password")


def trials(owner, program, src, binary):
    if hashlib.sha256(binary.read_bytes()).hexdigest() != BINARY:
        raise ValueError("Use the checked Helm binary")
    for tag, cut, control in [("0.5.0", "current", False), ("0.5.0", "corrected", True),
                              ("0.4.0", "intermediate", False), ("0.3.1", "earlier", False)]:
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch).resolve()
            (root / "tools/empty").mkdir(parents=True)
            shutil.copy2(binary, root / "tools/helm")
            shutil.copytree(program,root / "handoff")
            shutil.copytree(src[tag], root / "source")
            env = dict(os.environ, HOME=str(root), KUBECONFIG=os.devnull,
                       PYTHONPATH=str(Path(yaml.__file__).resolve().parents[1]),
                       HELM_PLUGINS=str(root / "tools/empty"), GIT_CONFIG_NOSYSTEM="1",
                       GIT_CONFIG_GLOBAL=os.devnull, GIT_OPTIONAL_LOCKS="0")
            row = dict(worker=owner, tag=tag, cut=cut)
            if control:
                row["matches"] = witness(root, env, correction(root))
            start = time.monotonic()
            result = subprocess.run([sys.executable, "-B", "handoff/check_catalog.py"], cwd=root,
                                    text=True, env=env, capture_output=True, timeout=150)
            row.update(seconds=round(time.monotonic()-start,3), exit=result.returncode,
                       output=result.stdout.replace(str(root), "ROOT"),
                       stderr=result.stderr.replace(str(root), "ROOT"))
            yield row


if __name__ == "__main__":
    archive = Path(sys.argv[1]).resolve()
    src = {tag: archive / name / "source" for tag,name in
           [("0.5.0","grade"), ("0.4.0","mid"), ("0.3.1","first")]}
    for owner in sys.argv[2:]:
        for result in trials(owner, HOME / owner / "handoff", src, archive / "darwin-arm64/helm"):
            print(json.dumps(result), flush=True)
