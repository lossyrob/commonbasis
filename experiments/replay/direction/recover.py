"""Small replay of original link contexts from the repository root. Use only the five dated sets of work below."""
import json
import os
import posixpath
import re
import subprocess
from functools import lru_cache
from pathlib import PurePosixPath
from urllib.parse import quote, unquote

REPO = "lossyrob/simplex"
BASE = "experiments/replay/"
SETS = {
    "direction/catalog": "07dfbd94220b2e4a71b11d4654ce81347a1c7177",
    "direction/planners": "07dfbd94220b2e4a71b11d4654ce81347a1c7177",
    "historical/cargo": "3baa8bb2d75edacd4c3d4bba68e736476db72e32",
    "historical/django": "9aad24117f48484f82839d276461da0a36eefed8",
    "historical/operator": "c48bbcb9dd9e89c818b53aa4933295c122ebb966"
}
SHARED = {
    "inventory.json": "june/Strand/inventory.json", "july.json": "july/Isle/july.json",
    "june.md": "junetask.md", "pending.md": "pending.md",
    "incoming/resume/task.md": "resume.md",
    "incoming/resume/contribution/handoff.md": "resume/contribution/handoff.md",
    "incoming/schedule/contribution/README.md": "schedule/contribution/README.md",
    "preparation/operations/handoff.md": "first-ops/contribution/handoff.md",
    "releases/0.45.0/operations/handoff.md": "first-ops/contribution/handoff.md",
    "releases/0.45.0/contribution/plan.py": "first-engineer/contribution/plan.py",
    "releases/0.45.0/contribution/handoff.md": "first-engineer/contribution/handoff.md",
    "review.md": "ordinary/May/review.md",
    "proposals/retry/handoff.md": "resume/contribution/handoff.md",
}


@lru_cache(None)
def git(*args):
    environment = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="")
    try:
        return subprocess.check_output(["git", *args], env=environment)
    except subprocess.CalledProcessError as exc:
        raise SystemExit("The dated study needs its original research commits. See references.md.") from exc


def snapshot(folder, relative):
    return git("show", SETS[folder] + ":" + BASE + folder + "/" + relative)


def resolve(folder, response, target):
    # The four fields describe the repository, pin, path and any special handling.
    top = response.split("/")[0]
    key = unquote(target.split("#", 1)[0])
    while key.startswith("../"):
        key = key[3:]
    if not key or ".." in PurePosixPath(key).parts or key.startswith("/"):
        raise ValueError(target)

    def stored(location, note="archive"):
        return REPO, SETS[folder], BASE + folder + "/" + location, note

    if folder == "direction/planners":
        name = key.removeprefix("repo/")
        if name == "NEXT.md":
            return stored("README.md", "recreate preview")
        prefix = name.removeprefix(BASE)
        if prefix.startswith("pilot/"):
            rev = "b5498dd2f5ec740493a10caad3227af15f06a2ad"
        elif prefix.startswith("historical/django/"):
            rev = "1d33953d65d23fd111adb06070294aa5882a0a90"
        elif prefix.startswith("historical/operator/"):
            rev = "f5ac5829904069192fc986c20d6c7bd7bd144425"
        elif prefix.startswith("historical/cargo/"):
            rev = SETS["historical/cargo"]
        else:
            raise ValueError(target)
        return REPO, rev, name, "earlier proposal"
    if folder == "direction/catalog":
        if key == "latest.txt":
            return stored("revised/latest.txt")
        group, path = key.split("/", 1)
        if group == "handoff":
            return stored("later/Mica/" + key)
        if group == "source":
            pin = ("0d95029eaeeac3c4a24fb4a11df4e1f04fa7a1f5" if top == "first" else
                   "9969c819040c55d5bd2581e1bef4ad967b171827")
            return "cloudnative-pg/charts", pin, path, "upstream"
        if group == "operators":
            group, path = path.split("/", 1)
        tag = "v1.29.0" if group == "operator" else group
        (repo, values), = json.loads(snapshot(folder, tag + ".json")).items()
        return repo, values[0], path, "upstream"
    if folder == "historical/django":
        return "django/django", "a76035e925ff4e6d8676c65cb135c74b993b1039", key, "upstream"
    if folder == "historical/cargo":
        pin = "92d8826ed4b7dfd5dd60c75bcc86da4032b00899"
        if response.startswith("jobs/Teal/"):
            if key.endswith("/unit_dependencies.rs"):
                return stored("REPLAY.md", "recreate backport")
            if key.endswith("/features.rs"):
                return ("rust-lang/cargo", "cc0a320879c17207bbfb96b5d778e28a2c62030d", key,
                        "same bytes in later fix")
        return "rust-lang/cargo", pin, key, "upstream"
    if folder != "historical/operator":
        raise ValueError(folder)
    if key in SHARED:
        return stored(SHARED[key])
    if key.startswith("delivery/"):
        source = "ordinary/May/" if top == "repair" else "june/Strand/"
        return stored(source + key)
    if key.startswith("releases/"):
        _, tag, key = key.split("/", 2)
    elif top in ("first-engineer", "first-ops"):
        tag = "0.45.0"
    else:
        raise ValueError(target)
    repository = "strimzi/strimzi-kafka-operator"
    release = json.loads(snapshot(folder, tag + ".json"))
    return repository, release[repository][0], key, "upstream"


def url(repo, sha, path, anchor=""):
    kind = "tree" if path.endswith("/") else "blob"
    plain = "?plain=1" if path.endswith(".md") and re.fullmatch(r"L[0-9]+", anchor) else ""
    return f"https://github.com/{repo}/{kind}/{sha}/{quote(path)}{plain}" + ("#" + anchor if anchor else "")


def links():
    for folder, pin in SETS.items():
        prefix = BASE + folder + "/"
        files = set(git("ls-tree", "-r", "--name-only", pin, prefix).decode().splitlines())
        for path in sorted(files):
            item = path[len(prefix):]
            if not (item.endswith(".md") and "/" in item):
                continue
            for row, value in enumerate(snapshot(folder, item).decode().splitlines(), 1):
                for found in re.finditer(r"\]\(([^)\n ]+)\)", value):
                    ref = found[1]
                    name, _, anchor = ref.partition("#")
                    if not name or name.startswith(("https:", "http:")):
                        continue
                    normal = posixpath.normpath(posixpath.join(posixpath.dirname(path), unquote(name)))
                    if normal in files:
                        continue
                    repo, sha, target, kind = resolve(folder, item, ref)
                    if repo == REPO:
                        git("cat-file", "-e", sha + ":" + target)
                    fragment = "" if kind.startswith("recreate") else anchor
                    yield dict(
                        note=path, line=row, original=ref, type=kind,
                        author=url(REPO, pin, path, "L" + str(row)),
                        destination=url(repo, sha, target, fragment),
                    )


if __name__ == "__main__":
    records = list(links())
    if len(records) != 418:
        raise SystemExit(f"Expected the original 418 reference occurrences, found {len(records)}.")
    for evidence in records:
        print(json.dumps(evidence))
