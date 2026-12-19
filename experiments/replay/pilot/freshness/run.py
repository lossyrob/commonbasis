#!/usr/bin/env python3
"""Replay the Kafka DELETE runner up to its plans.properties handoff. No JVM."""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import shlex
import shutil
import statistics
import sys
import subprocess
from time import perf_counter

HERE = Path(__file__).resolve().parent
SOURCE = Path("product/topic-delete-shadow/plan.rs")
RUNNER = SOURCE.with_name("run.sh")
BUILD = Path("build/topic-delete-shadow")
BINARY = BUILD / "topic-delete-plan"
BASE = "923f940abc5191117a42706a152da4b1fd95b1a2"
TIMING_REPEATS = 9
MODES = ("fresh", "note", "source", "source-and-binary")


def run(*args, cwd=HERE, env=None):
    return subprocess.check_output(args, cwd=cwd, env=env, text=True).strip()


def rewrite(text, before, after):
    if text.count(before) != 1:
        raise ValueError(f"Expected exactly one copy of {before!r}")
    return text.replace(before, after)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked_build(mode):
    root = Path.cwd()
    source = root / SOURCE
    binary = root / BINARY
    stamp = binary.with_suffix(".stamp")
    candidate = binary.with_suffix(".next")
    # The experiment keeps the compiler, flags, path and environment constant.
    source_id = digest(source)
    observed = source_id
    executable = binary.is_file() and os.access(binary, os.X_OK)
    if executable and mode == "source-and-binary":
        observed += " " + digest(binary)
    if executable and stamp.exists() and stamp.read_text() == observed:
        return
    subprocess.run(["rustc", "--edition=2021", source, "-o", candidate], check=True)
    candidate.replace(binary)
    if mode == "source-and-binary":
        source_id += " " + digest(binary)
    stamp.write_text(source_id)


def lab(work, kafka, fork):
    source = kafka.resolve()
    recon = fork / "histories/reconstruct.py"
    run("python3", "-B", recon, source, work, "ua")
    # The archived runner feeds this wrapper a real plans.properties. Snapshot at
    # that boundary and terminate; never simulate Gradle/JVM results.
    wrapper = work / "build"
    wrapper.write_text(
        '#!/bin/sh\n'
        'cp build/topic-delete-shadow/plans.properties ../observed.properties\n'
        'exit 42\n'
    )
    wrapper.chmod(0o755)
    return work / "product"


def write_runner(root, original_runner, mode):
    keyed = mode.startswith("source")
    script = original_runner
    if mode != "fresh":
        script = script.replace("$scratch/topic-delete-plan", "$output/topic-delete-plan")
        compile_line = next(line for line in script.splitlines() if line.startswith("rustc "))
        choice = (
            f"python3 -B {shlex.quote(str(Path(__file__).resolve()))} build {mode}"
            if keyed else
            f'if [[ ! -x "$output/topic-delete-plan" ]]; then\n    {compile_line}\nfi'
        )
        script = rewrite(script, compile_line, choice)
    (root / RUNNER).write_text(script)


def probe(root, env, mode, name, goal, should_build):
    capture = root.parent / "observed.properties"
    if capture.exists():
        capture.unlink()
    before = (root / BINARY).stat().st_mtime_ns if (root / BINARY).exists() else None
    start = perf_counter()
    command = subprocess.run([root / RUNNER], cwd=root, env=env, capture_output=True, text=True)
    elapsed = perf_counter() - start
    if command.returncode != 42 or not capture.is_file():
        raise RuntimeError(f"{mode}/{name} failed before capture: {command.stderr}")
    result = capture.read_text().strip().replace("\n", " ")
    after = (root / BINARY).stat().st_mtime_ns if (root / BINARY).exists() else None
    built = mode == "fresh" or before != after
    if (result, built) != (f"absent={goal} present=remove", should_build):
        raise ValueError(f"{mode}/{name}: unexpectedly got {result!r}, built={built}")
    return mode, name, result, built, f"{elapsed:.6f}"


def evaluate(root, env):
    original_source = (root / SOURCE).read_text()
    original_runner = (root / RUNNER).read_text()
    normal = '[] => println!("keep")'
    stale = rewrite(original_source, normal, '[] => println!("remove")')
    harmless = rewrite(original_source, "Usage: topic-delete-plan [stored-override]",
                       "Usage: topic-delete-plan [stored-override] (optional)")
    # Independent executable from the exact changed source simulates an
    # accidental overwrite of the warm executable after source inspection.
    alternate_source = root.parent / "changed.rs"
    alternate_binary = alternate_source.with_suffix("")
    alternate_source.write_text(stale)
    run("rustc", "--edition=2021", alternate_source, "-o", alternate_binary, cwd=root, env=env)
    if run(alternate_binary) != "remove" or run(alternate_binary, "compact") != "remove":
        raise ValueError("Unexpected independent mutation output")
    writer = csv.writer(sys.stdout)
    writer.writerow(("strategy", "case", "plans", "compiled", "elapsed_seconds"))
    rows = []
    for mode in MODES:
        shared = mode != "fresh"
        keyed = mode.startswith("source")
        pair = mode == "source-and-binary"
        if (root / BUILD).exists():
            shutil.rmtree(root / BUILD)
        write_runner(root, original_runner, mode)
        (root / SOURCE).write_text(original_source)
        cases = [("base", "keep", True), ("warm", "keep", not shared)]
        for name, goal, built in cases:
            rows.append(probe(root, env, mode, name, goal, built))
        readme = root / "product/handoff.md"
        readme_original = readme.read_bytes()
        readme.write_bytes(readme_original + b"\nThe two plans can be checked offline.\n")
        rows.append(probe(root, env, mode, "presentation", "keep", not shared))
        readme.write_bytes(readme_original)
        (root / SOURCE).write_text(harmless)
        rows.append(probe(root, env, mode, "harmless Rust edit", "keep", mode != "note"))
        if shared:
            observed = subprocess.run([root / BINARY, "a", "b"], capture_output=True, text=True)
            if observed.returncode != 1 or ("(optional)" in observed.stderr) != keyed:
                raise ValueError("Unexpected out-of-demo diagnostic")
        (root / SOURCE).write_text(stale)
        rows.append(probe(root, env, mode, "exact mutation", "keep" if mode == "note" else "remove",
                          mode != "note"))
        # Reviewer reads correct contents, then a different build overwrites the
        # fixed helper. The alternate contains the exact absent-case mutation.
        (root / SOURCE).write_text(original_source)
        rows.append(probe(root, env, mode, "restore", "keep", mode != "note"))
        assert (root / SOURCE).read_text() == original_source
        if shared:
            shutil.copyfile(alternate_binary, root / BINARY)
        rows.append(probe(root, env, mode, "after-source-read replacement",
                          "keep" if pair or not shared else "remove", pair or not shared))
        if shared:
            (root / BINARY).unlink()
        rows.append(probe(root, env, mode, "cold/missing executable", "keep", True))
        for index in range(TIMING_REPEATS):
            rows.append(probe(root, env, mode, f"warm timing {index + 1}", "keep", not shared))
    writer.writerows(rows)
    for mode in MODES:
        times = [float(row[-1]) for row in rows if row[0] == mode and row[1].startswith("warm timing")]
        print(f"# {mode}: median {statistics.median(times):.6f}s, {min(times):.6f}–{max(times):.6f}s")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "build":
        checked_build(sys.argv[2])
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("kafka", type=Path, help="Local Git checkout of upstream Kafka at " + BASE)
        parser.add_argument("fork", type=Path, help="Simplex experiments/replay/kafka/fork directory")
        parser.add_argument("work", type=Path, help="New disposable output directory alongside the script")
        args = parser.parse_args()
        work = args.work.resolve()
        if work.parent != HERE:
            parser.error("work must be a new directory alongside this script")
        env = os.environ.copy()
        if sys.platform == "darwin" and "SDKROOT" not in env:
            env["SDKROOT"] = str(Path(run("xcrun", "--sdk", "macosx26.5", "--show-sdk-path")).resolve())
        evaluate(lab(work, args.kafka, args.fork.resolve()), env)
