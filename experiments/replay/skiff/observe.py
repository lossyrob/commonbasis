"""Run from an isolated scratch directory. The Kubernetes source stays read-only."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


QUEUE = Path("pkg/scheduler/backend/queue")
TEST = QUEUE / "scheduling_queue_test.go"
PROBE = "TestPriorityQueue_PreQueueingHint"
GATE = "SchedulerPreQueueingHints"
MODES = {
    "stock": "",
    "on": GATE + "=true",
    "off": GATE + "=false",
    "beta": "AllBeta=true",
    "alpha": "AllAlpha=true",
    "job": "AllAlpha=true,AllBeta=true,EventedPLEG=false",
    "job_no_cpg": "AllAlpha=true,AllBeta=true,EventedPLEG=false,CompositePodGroup=false",
    "pair": GATE + "=true,GenericWorkload=true,CompositePodGroup=true,TopologyAwareWorkloadScheduling=true",
    "specific": "AllAlpha=true,AllBeta=true," + GATE + "=false",
}


def once(text, key, replacement):
    if text.count(key) != 1:
        raise ValueError(f"Expected one {key!r}")
    return text.replace(key, replacement)


def instrument(text):
    """Preserve the real queue, the first input and its pod movement observation."""
    text = once(text, 'import (', 'import (\n\t"os"')
    start = text.index("func " + PROBE + "(")
    end = text.index("\n}", start)
    unit = text[start:end]
    first = unit.split("name:", 1)[1].strip()
    if not first.startswith('"gate enabled, hint narrows to one pod"'):
        raise ValueError("Missing first case")
    unit = once(unit, "range tests {", "range tests[:1] {")
    unit = once(unit, "featuregatetesting.SetFeatureGateDuringTest(t, utilfeature.DefaultFeatureGate, features." + GATE + ", tt.featureEnabled)",
                '''if arg := os.Getenv("PROBE_GATES"); arg != "" {
                if err := utilfeature.DefaultMutableFeatureGate.Set(arg); err != nil { t.Logf("REJECT %v", err); return }
            }''')
    # Print what happened instead of comparing against the forced-on expectation.
    unit = re.sub(r'(?s)wantMoved := sets.New\(tt.wantMoved\.\.\.\).*?\n\t\t\t}',
                  't.Logf("PROBE enabled=%t moved=%v", utilfeature.DefaultFeatureGate.Enabled(features.SchedulerPreQueueingHints), sets.List(moved))',
                  unit)
    if unit.count("PROBE enabled=") != 1:
        raise ValueError("Unexpected comparison")
    return text[:start] + unit + text[end:]


def command(args, cwd, **env):
    result = subprocess.run(args, cwd=cwd, encoding="utf-8", stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, env={**os.environ, **env}, timeout=900)
    if result.returncode:
        raise RuntimeError(result.stdout[-2000:])
    return result.stdout


def run(tree, go):
    result = {}
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d).resolve()
        new = tmp / TEST.name
        original = tree / TEST
        source = original.read_text(encoding="utf-8")
        if hashlib.sha256(source.encode()).hexdigest() != (
                "ec284d0a2b224651e6f22d462b7d8532efa139b5f0c2009e019c3ac1812fd203"):
            raise ValueError("queue test changed, inspect its contract first")
        new.write_text(instrument(source), encoding="utf-8")
        overlay = tmp / "overlay.json"
        overlay.write_text(json.dumps({"Replace": {str(original): str(new)}}), encoding="utf-8")
        binary = tmp / ("sample.exe" if os.name == "nt" else "sample")
        command([go, "test", "-c", "-mod=vendor", "-overlay", overlay, "-o", binary, "./" + QUEUE.as_posix()], tree)
        for name, flags in MODES.items():
            # Each execution has a new process-global gate registry.
            output = command([binary, "-test.v", "-test.run", "^" + PROBE + "$"], tree/QUEUE, PROBE_GATES=flags)
            failures = re.findall(r'REJECT (.*)', output)
            if len(failures) == 1:
                result[name] = {"rejected": failures[0]}
                continue
            readings = re.findall(r'PROBE enabled=(true|false) moved=\[([^\]]*)\]', output)
            if len(readings) != 1:
                raise RuntimeError(output[-1000:])
            enabled, pods = readings[0]
            result[name] = [enabled == "true", pods.split()]
    return result


def summary(result):
    """Ignore only the order of the individual Go dependency errors."""
    if set(result) != set(MODES):
        raise ValueError("missing or unexpected observation")
    table = {}
    for mode, value in result.items():
        if isinstance(value, dict):
            if mode != "alpha" or "GenericWorkload" not in value.get("rejected", ""):
                raise ValueError(f"unexpected configuration failure {mode}: {value}")
            table[mode] = "rejected"
            continue
        enabled, pods = value
        if pods not in (["pod1_ns1"], ["pod1_ns1", "pod2_ns1", "pod3_ns1"]):
            raise ValueError(f"unexpected moved set: {pods}")
        table[mode] = [enabled, len(pods)]
    return table


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", type=Path)
    parser.add_argument("--go", default="go")
    parser.add_argument("--compare", choices=["before", "proposal", "merged"])
    args = parser.parse_args()
    result = run(args.tree.resolve(), args.go)
    print(json.dumps(result, indent=2))
    if args.compare:
        saved = Path(__file__).with_name("observed.json").read_text(encoding="utf-8")
        if summary(result) != json.loads(saved)[args.compare]:
            raise SystemExit("new result differs from recorded observation")
