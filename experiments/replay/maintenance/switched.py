"""Replay the local consequence of adding a Windows profile reference to a shared CLI home.

Supply trusted standalone executables for c98da52 and 2d94c19 in that order. Never contact
a server or credential provider. This is a configuration-format fixture.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

PROFILE = """
[profiles.unselected]
windows_credential = "00000000-0000-4000-8000-000000000105"
"""


def stage(source, home, label):
    # The installation root follows the running executable. SIMPLEX_HOME alone
    # cannot isolate an installed launcher, even when its selector is missing.
    if any(part.casefold() == "simplex-install" for part in source.parts):
        raise ValueError("use a standalone build outside simplex-install")
    copy = home / (label + (".exe" if os.name == "nt" else ""))
    shutil.copy(source, copy)
    return copy


def run(older, newer, home, additional):
    older = stage(older, home, "old-client")
    newer = stage(newer, home, "new-client")
    env = {k: v for k, v in os.environ.items() if not k.startswith("SIMPLEX_")}
    env["SIMPLEX_HOME"] = str(home)

    def execute(binary, *args, invalid=False):
        result = subprocess.run([binary, *args], cwd=home, env=env,
                                capture_output=True, text=True, timeout=60)
        if invalid:
            if (result.returncode == 0 or result.stdout or
                    "invalid Simplex config.toml" not in result.stderr):
                raise RuntimeError("expected a profile parsing error", args, result)
            return "invalid Simplex config.toml"
        result.check_returncode()
        if args[0] == "skill":
            if not result.stdout.strip():
                raise RuntimeError("missing guide")
            return "ok"
        return json.loads(result.stdout)

    def confirm(build):
        version = cli("version")
        if (version["build"] != build or version["install"]["current"] != build
                or version["schema"] != 4):
            raise RuntimeError("wrong selection", version)

    old = execute(older, "version")
    new = execute(newer, "version")
    for info, rev in ((old, "c98da52e50570c6cde7a553cb32849d478b489ef"),
                      (new, "2d94c1935fb6f2ed5f121d1ba4e4f8505f99feef")):
        if info["commit"] != rev or info["tree"] != "clean" or info["install"] is not None:
            raise ValueError("use the two clean revisions in the documented order", rev)
    bindir = Path(execute(older, "install")["bin"])
    if bindir.resolve() != home / "simplex-install" / "bin":
        raise RuntimeError("launcher outside disposable installation")
    launcher = bindir / ("simplex.exe" if os.name == "nt" else "simplex")

    def cli(*args, **kwargs):
        return execute(launcher, *args, **kwargs)

    confirm(old["build"])
    project = cli("--backend", "local", "project", "create", "period")["id"]
    cli("backend", "add", "ci", "--postgres", "postgresql://probe@db.example.invalid/test")
    read = ["--backend", "local", "--project", project, "view"]
    cli("--backend", "local", "--project", project, "note", "Local handoff")
    before = cli(*read)
    cli("upgrade", "--from", str(newer))
    confirm(new["build"])
    if additional:
        with (home / "config.toml").open("a", encoding="utf8") as fp:
            fp.write(PROFILE)
    if cli(*read) != before:
        raise RuntimeError("new client lost original reading")
    cli("rollback")
    confirm(old["build"])
    cli("skill")
    outcome = cli(*read, invalid=additional)
    if not additional and outcome != before:
        raise RuntimeError("unexpected change to environment-only home")
    cli("upgrade", "--from", str(newer))
    confirm(new["build"])
    if cli(*read) != before:
        raise RuntimeError("could not recover the same reading")
    print(json.dumps(dict(old=old["commit"], new=new["commit"],
                          unselected_reference=additional, rollback="ok",
                          version="ok", skill="ok", local_after_rollback=(
                              outcome if additional else "same view"),
                          after_reselect="same view")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("older", type=Path, help="trusted standalone c98da52 build")
    parser.add_argument("newer", type=Path, help="trusted standalone 2d94c19 build")
    args = parser.parse_args()
    for extra in (False, True):
        with tempfile.TemporaryDirectory() as directory:
            run(args.older.resolve(), args.newer.resolve(), Path(directory).resolve(), extra)
