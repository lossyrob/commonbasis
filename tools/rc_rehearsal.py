"""Rehearse a managed upgrade and rollback with two trusted standalone executables."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
import uuid


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checked_path(path, commit, digest):
    require(path.is_absolute(), "expected an absolute executable path")
    require(re.fullmatch("[0-9a-f]{40}", commit), "expected a full commit")
    require(re.fullmatch("[0-9a-f]{64}", digest), "expected a full SHA-256")
    path = path.resolve(strict=True)
    # A launcher or even an unselected payload can use its own installation
    # directory instead of SIMPLEX_HOME. Reject those paths before any probe.
    require(all(part.lower() != "simplex-install" for part in path.parts),
            "use a standalone file outside simplex-install")
    require(path.is_file() and (os.name != "nt" or path.suffix.lower() == ".exe"),
            "expected an executable file")
    require(hashlib.sha256(path.read_bytes()).hexdigest() == digest,
            f"SHA-256 mismatch for {path.name}")
    return path


def environment(home):
    env = {key: str(home) for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA",
                                      "TMPDIR", "TMP", "TEMP", "SIMPLEX_HOME")}
    if os.name == "nt":
        env["SystemRoot"] = os.environ["SystemRoot"]
    env["SIMPLEX_BACKEND"] = "local"
    return env


def identity(info, commit, digest):
    require("channel" not in info and info["install"] is None,
            "expected a standalone managed-channel build")
    require(info["commit"] == commit and info["tree"] == "clean" and info["build"] == digest
            and info["version"], "unexpected commit, tree, digest or version")
    require(info["schema"] == 4, "expected schema 4")
    machine = platform.machine().lower()
    arch = {"arm64": "aarch64", "amd64": "x86_64"}.get(machine, machine)
    system = {"darwin": "apple-darwin", "win32": "pc-windows-", "linux": "unknown-linux-"}
    require(sys.platform in system and info["target"].startswith(f"{arch}-{system[sys.platform]}"),
            "expected a native target")
    return {k: info[k] for k in ("version", "commit", "tree", "target", "schema", "build")}


def check_selection(info, expected, selection, name):
    require(info["install"] == selection and selection["current"] == expected["build"]
            and "channel" not in info and all(info[k] == value for k, value in expected.items()),
            f"unexpected selection or build for {name}")


def rehearse(home, args):
    previous = checked_path(args.previous, args.previous_commit, args.previous_sha256)
    candidate = checked_path(args.candidate, args.candidate_commit, args.candidate_sha256)
    require(args.previous_sha256 != args.candidate_sha256, "expected distinct builds")
    env = environment(home)

    def run(exe, *command):
        result = subprocess.run([exe, *command], env=env, cwd=home, timeout=60,
                                stdin=subprocess.DEVNULL, capture_output=True)
        require(result.returncode == 0, f"{exe.name} {command[0]} failed ({result.returncode}): "
                + result.stderr.decode("utf-8", "replace").strip())
        data = json.loads(result.stdout)
        require(data["format"] == 1, "unexpected response format")
        return data

    old = identity(run(previous, "version"), args.previous_commit, args.previous_sha256)
    new = identity(run(candidate, "version"), args.candidate_commit, args.candidate_sha256)
    require(old["target"] == new["target"], "different targets")
    folder = home / "simplex-install" / "bin"
    suffix = ".exe" if os.name == "nt" else ""
    primary, legacy = [folder / (name + suffix) for name in ("commonbasis", "simplex")]

    def switch(exe, current, prior, *command):
        result = run(exe, *command)
        selection = dict(launcher=old["build"], current=current["build"], previous=prior)
        require(result["changed"] and result["selection"] == selection
                and folder.samefile(result["bin"]), f"unexpected {command[0]} result")
        for launcher in (primary, legacy):
            check_selection(run(launcher, "version"), current, selection, launcher.name)

    switch(previous, old, None, "install")
    project = run(primary, "project", "create", f"rehearsal-{uuid.uuid4()}")["id"]
    dest = run(legacy, "--project", project, "destination")["destination"]

    def call(exe, *command):
        return run(exe, "--project", project, "--expect-destination", dest, *command)

    log = home / "result.txt"
    content = b"Original run passed.\r\n"
    log.write_bytes(content)
    report = call(primary, "note", "Original result", "--source", log.name,
                  "--revision", old["commit"], "--retain", log)
    log.unlink()
    view = call(legacy, "view")
    pin = view["pin"]
    require(report["client_build"] == old["build"] and pin == f"at:{project}:0:1"
            and view["threads"][0]["original"]["receipt"] == report["receipt"],
            "missing original report at the predecessor pin")

    def replay():
        for launcher in (primary, legacy):
            require(call(launcher, "view", "--at", pin) == view, "changed pinned view")
            evidence = call(launcher, "evidence", report["receipt"], "--at", pin)
            require(evidence["content"].encode("utf-8") == content
                    and evidence["receipt"] == report["receipt"], "changed retained evidence")

    replay()
    switch(primary, new, old["build"], "upgrade", "--from", candidate)
    topic = "subject-rehearsal"
    link = call(legacy, "relate", report["receipt"], "Read the original", "--topic", topic)
    require(link["client_build"] == new["build"] and link["event"] == 2, "wrong suggestion")
    replay()
    earlier = call(primary, "discover", "--topic", topic, "--at", pin)
    require(earlier["pin"] == pin and earlier["total"] == 0 and not earlier["items"],
            "later suggestion appeared at the original pin")
    page = call(primary, "discover", "--topic", topic)
    require(page["pin"] == f"at:{project}:0:2" and page["total"] == 2 and page["next_after"] is None
            and call(legacy, "discover", "--topic", topic, "--at", page["pin"]) == page,
            "different discovery results")
    items = {item["receipt"]: item for item in page["items"]}
    require(items[link["receipt"]]["exact"] == ["topic"]
            and items[link["receipt"]]["target_event"] == report["event"]
            and any(r["route"] == "suggested_here" and r["from_event"] == link["event"]
                    for r in items[report["receipt"]]["via"]), "missing discovery route")

    switch(legacy, old, new["build"], "rollback")
    replay()
    for launcher in (primary, legacy):
        require(call(launcher, "receipt", link["receipt"]) == link,
                "predecessor could not recover candidate receipt")
    return dict(previous=old, candidate=new, launchers=[primary.name, legacy.name],
                original_pin=pin, report=report["receipt"], discovery_pin=page["pin"],
                route="suggested_here", suggestion=link["receipt"],
                rollback=dict(current=old["build"], previous=new["build"],
                              pinned_view=True, retained_bytes=True, candidate_receipt=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for role in ("previous", "candidate"):
        parser.add_argument(f"--{role}", type=Path, required=True)
        parser.add_argument(f"--{role}-commit", type=str.lower, required=True)
        parser.add_argument(f"--{role}-sha256", type=str.lower, required=True)
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory() as directory:
            evidence = rehearse(Path(directory).resolve(), args)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError, TypeError) as exc:
        parser.exit(1, f"rehearsal failed: {exc}\n")
    print(json.dumps(evidence))


if __name__ == "__main__":
    main()
