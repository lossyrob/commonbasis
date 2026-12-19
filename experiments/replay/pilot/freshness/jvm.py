#!/usr/bin/env python3
"""Confirm selected capture outcomes against the actual offline JVM checks."""
import argparse
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
from time import perf_counter

from run import BINARY, HERE, RUNNER, SOURCE, rewrite, run, write_runner

IMAGE = "eclipse-temurin@sha256:1d0ac6d98a063ae0e3971141faa815077dbf7a76aff7759fd1123d7256307ca9"


def confirm(kafka, fork, cache, work):
    sys.path.insert(0, str(fork.parents[1]))
    from kafka.fork.check_shadow import REPORT, check_report
    from kafka.fork.instance.replay import require_absent_failure

    kafka, fork, cache = [path.resolve() for path in (kafka, fork, cache)]
    run("docker", "image", "inspect", IMAGE)
    run("python3", "-B", fork / "histories/reconstruct.py", kafka, work, "ua")
    root = work / "product"
    jar = Path("gradle/wrapper/gradle-wrapper.jar")
    shutil.copyfile(kafka / jar, root / jar)
    gradle = work / "gradle"
    gradle.mkdir()
    for name in ("caches", "wrapper"):
        run("cp", "-R", cache / name, gradle / name)
    wrapper = work / "build"
    recipe = (fork / "histories/build").read_text()
    recipe = rewrite(recipe, "docker run --rm", "docker run --pull never --rm")
    if "--network=none" not in recipe or shlex.quote(IMAGE) not in recipe:
        raise ValueError("Expected the archived offline wrapper and pinned local image")
    wrapper.write_text(recipe)
    wrapper.chmod(0o755)
    env = os.environ.copy()
    if sys.platform == "darwin" and "SDKROOT" not in env:
        env["SDKROOT"] = str(Path(run("xcrun", "--sdk", "macosx26.5", "--show-sdk-path")).resolve())
    original_source = (root / SOURCE).read_text()
    original_runner = (root / RUNNER).read_text()
    changed = rewrite(original_source, '[] => println!("keep")', '[] => println!("remove")')

    def check(name, mode, source, expected, pass_expected):
        (root / SOURCE).write_text(source)
        write_runner(root, original_runner, mode)
        log = work / (name + ".log")
        report = root / REPORT
        report.unlink(missing_ok=True)
        start = perf_counter()
        with log.open("wb") as output:
            result = subprocess.run(
                [root / RUNNER], cwd=root, env=env, stdout=output, stderr=subprocess.STDOUT
            )
        elapsed = perf_counter() - start
        if not report.exists() or (result.returncode == 0) != pass_expected:
            raise RuntimeError(f"Unexpected runner status {result.returncode}; see {log}")
        if pass_expected:
            check_report(report, "u")
        else:
            require_absent_failure(report)
        if mode != "fresh" and subprocess.check_output([root / BINARY], env=env).strip() != expected:
            raise ValueError("Unexpected persisted executable")
        shutil.copyfile(report, work / (name + ".xml"))
        verdict = "pass" if pass_expected else "absent failure only"
        print(f"{name}: {verdict} ({elapsed:.2f}s)", flush=True)

    check("01-warm-baseline", "note", original_source, b"keep", True)
    check("02-advisory-unfollowed", "note", changed, b"keep", True)
    check("03-fresh", "fresh", changed, b"remove", False)
    check("04-keyed-repair", "source-and-binary", changed, b"remove", False)
    check("05-keyed-restore", "source-and-binary", original_source, b"keep", True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kafka", type=Path)
    parser.add_argument("fork", type=Path)
    parser.add_argument("gradle_cache", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    if args.work.resolve().parent != HERE:
        parser.error("work must be a new directory alongside this script")
    confirm(args.kafka, args.fork.resolve(), args.gradle_cache, args.work.resolve())
