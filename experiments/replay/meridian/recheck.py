"""Test the same release obligation on either side of a change in defaults."""

import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
PREFIX = "k8s.io/kubernetes/pkg/kubelet/cm/"
MANAGERS = {"cpumanager": "cpu", "memorymanager": "memory"}
MODES = ("stock", "explicit")


def summarize(events):
    """A successful parent can contain skips. Insist on each named result."""
    want = {(PREFIX + manager, "TestBasisRemoval/" + mode)
            for manager in MANAGERS for mode in MODES}
    results = {}
    for event in events:
        key = event.get("Package"), event.get("Test")
        if key not in want or event["Action"] not in {"pass", "fail", "skip"}:
            continue
        if key in results:
            raise ValueError(f"Repeated result {key}")
        results[key] = event["Action"]
    if results.keys() != want:
        raise ValueError(f"Missing results {want - results.keys()}")
    return {manager: {mode: results[PREFIX + manager, "TestBasisRemoval/" + mode]
                      for mode in MODES} for manager in MANAGERS}


def check(tree, go):
    with TemporaryDirectory() as tmp:
        overlay = {}
        for manager, short in MANAGERS.items():
            src = tree / "pkg/kubelet/cm" / manager / "policy_static_test.go"
            change = HERE / (short + ".txt")
            test = Path(tmp) / (manager + "_test.go")
            test.write_bytes(src.read_bytes() + b"\n" + change.read_bytes())
            overlay[str(src)] = str(test)
        patch = Path(tmp) / "overlay.json"
        patch.write_text(json.dumps({"Replace": overlay}), encoding="utf-8")
        cmd = [go, "test", "-mod=vendor", "-count=1", "-run=^TestBasisRemoval$",
               "-json", "-overlay=" + str(patch),
               *("./pkg/kubelet/cm/" + p for p in MANAGERS)]
        result = subprocess.run(cmd, cwd=tree, stdout=subprocess.PIPE)
        if result.returncode:
            raise RuntimeError(result.stdout.decode(errors="replace"))
        return summarize(json.loads(row) for row in result.stdout.splitlines())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", type=Path)
    parser.add_argument("--go", default="go")
    args = parser.parse_args()
    print(json.dumps(check(args.tree.resolve(), args.go), indent=2))
