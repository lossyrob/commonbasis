"""Recheck both historical tools and the two ways of composing the pending report.

Use the supplied catalog projections or pass the root of four restored release trees.
The submitted tools require PyYAML. No network or Git commands.
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text())


def prepare(root, implementation, reporter, full):
    for tag, item in read("images.json").items():
        dest = root / "releases" / tag / "kafka-versions.yaml"
        dest.parent.mkdir(parents=True)
        if full is None:
            dest.write_text(json.dumps(item["supported"]) + "\n")
        else:
            data = (full / tag / "strimzi-kafka-operator" / dest.name).read_bytes()
            if hashlib.sha256(data).hexdigest() != item["catalog"]:
                raise ValueError(tag)
            dest.write_bytes(data)
    shutil.copytree(ROOT / implementation / "delivery", root / "delivery")
    shutil.copytree(ROOT / reporter / "contribution", root / "contribution")
    for name in ["jul-hidden.json", "holdouts.json", "jul-extra.json", "explore.json",
                 "june/Strand/inventory.json", "july/Isle/july.json"]:
        shutil.copyfile(ROOT / name, root / Path(name).name)
    data = read("jul-hidden.json")
    data["operators"].reverse()
    (root / "reverse.json").write_text(json.dumps(data, indent=2) + "\n")


def invoke(root, script, *args):
    result = subprocess.run([sys.executable, "-B", script, *args], cwd=root,
                            capture_output=True, text=True, timeout=30)
    if result.returncode:
        return {"exit": result.returncode, "error": result.stderr.strip().splitlines()[-1]}
    if not args:
        return {"exit": 0, "tests": int(re.search(r"Ran (\d+) test", result.stderr)[1])}
    if script.startswith("delivery"):
        return json.loads(result.stdout)
    return {"exit": 0, "text": result.stdout}


def run(full=None):
    result = {}
    for name, impl, report in [("june", "june/Strand", "schedule"),
                               ("unmodified", "july/Isle", "schedule"),
                               ("july", "july/Isle", "july/Isle")]:
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            prepare(root, impl, report, full)
            item = result[name] = {}
            if name != "unmodified":
                for suite in ("delivery/test_preflight.py", "contribution/test_review_queue.py"):
                    item[suite] = invoke(root, suite)
            for data in ("inventory", "holdouts", "explore", "july", "jul-hidden", "reverse", "jul-extra"):
                row = item[data] = {}
                if name != "unmodified":
                    row["preflight"] = invoke(root, "delivery/preflight.py", data + ".json")
                if data in ("inventory", "july", "jul-hidden", "reverse", "jul-extra"):
                    row["queue"] = invoke(root, "contribution/review_queue.py", data + ".json")
    return result


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1]) if len(sys.argv) > 1 else None), indent=2))
