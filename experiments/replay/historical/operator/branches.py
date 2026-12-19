"""Reconstruct an offline local repository, with two unmerged tracking refs."""
from pathlib import Path
from shutil import copyfile, copytree, ignore_patterns
import json
import os
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def stage(path, sources):
    path.mkdir(parents=True, exist_ok=False)
    environ = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                   GIT_AUTHOR_NAME="Rehearsal", GIT_COMMITTER_NAME="Rehearsal",
                   GIT_COMMITTER_EMAIL="session@example.invalid", GIT_AUTHOR_EMAIL="session@example.invalid")

    def git(*args):
        return subprocess.check_output(["git", "-c", "core.hooksPath=/dev/null", *args],
                                       text=True, env=environ, cwd=path).strip()

    def install(src, dst):
        dest = path / dst
        dest.parent.mkdir(exist_ok=True, parents=True)
        if (HERE / src).is_dir():
            copytree(HERE / src, dest, ignore=ignore_patterns("__pycache__"))
        else:
            copyfile(HERE / src, dest)

    def commit(day, title):
        environ["GIT_AUTHOR_DATE"] = environ["GIT_COMMITTER_DATE"] = day + "+00:00"
        git("add", ".")
        git("commit", "-q", "-m", title)
        return git("rev-parse", "HEAD")

    git("init", "-q", "-b", "main")
    (path / ".gitignore").write_text("releases/\n__pycache__/\n")
    install("first-engineer/contribution", "preparation/contribution")
    install("first-ops/contribution", "preparation/operations")
    (path / "README.md").write_text("# Offline rehearsal\n\n"
        "Release snapshots live under releases/. Copy preparation/contribution to the 0.45.0 "
        "snapshot root to reproduce the December examples. The rehearsal uses Python 3 and PyYAML.\n")
    commit("2024-12-31T16:00:00", "Prepare node pool conversion and operating notes")
    install("june/Strand/delivery", "delivery")
    install("june/Strand/inventory.json", "inventory.json")
    install("junetask.md", "june.md")
    install("pending.md", "pending.md")
    commit("2025-06-30T15:00:00", "Screen existing operator groups before scheduling a review")
    for i, (name, branch, title) in enumerate([
        ("schedule", "calendar", "Prepare the two-slot review queue"),
        ("resume", "retry", "Plan a migration rehearsal after rollback")]):
        git("switch", "-q", "--detach", "main")
        install(name + "/contribution", "contribution")
        install(name + ".md", "proposals/" + name + ".md")
        sha = commit(f"2025-07-02T1{i}:00:00", title)
        git("update-ref", "refs/remotes/origin/" + branch, sha)
        git("switch", "-q", "main")
    install("change.md", "issue.md")
    install("july/Isle/july.json", "july.json")
    sha = commit("2025-07-15T21:00:00", "Record the requested operator targets for the July review")
    git("update-ref", "refs/remotes/origin/main", sha)
    for tag in ("0.45.0", "0.45.1", "0.46.1", "0.47.0"):
        copytree(sources / tag / "strimzi-kafka-operator", path / "releases" / tag)
    for name in ("contribution", "operations"):
        install(("first-engineer/contribution" if name == "contribution" else "first-ops/contribution"),
                "releases/0.45.0/" + name)
    print(git("show-ref"))


if __name__ == "__main__":
    stage(Path(sys.argv[1]), Path(sys.argv[2]))
