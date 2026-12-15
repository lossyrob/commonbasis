"""Crank 17. Rebuild the three disposable cases and compare review inputs."""
import argparse
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

from links import plan

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
from passages import CITATION, vary


def git(*args):
    return subprocess.check_output(["git", "-c", "core.autocrlf=false", *args], cwd=ROOT)


def pinned(revision, path):
    return git("show", f"{revision}:{path}").decode("utf-8")


def search(root, text):
    data = subprocess.check_output(
        ["git", "-c", "color.grep=false", "grep", "--no-index", "-n", "-F",
         "-e", text, "--", "*.md"], cwd=root)
    return data.decode("utf-8").replace("\r\n", "\n")


def locations(uses):
    return {u.location for u in uses}


def hits(lines):
    return {":".join(line.split(":", 2)[:2]) for line in lines.splitlines()}


def verify(condition, detail):
    if not condition:
        raise ValueError(detail)


def compare(root, case, target, section, key, show):
    vary(root, case)
    notice = section if case == "withdrawn" else None
    uses, repairs, inspect, exact = plan(root, target, pinned, notice)
    full = search(root, target)
    ordinary = search(root, Path(target).name)
    found = locations(uses)
    verify(len(found) == len(uses), "More than one use on a line. Refine the unit.")
    verify(found == hits(ordinary) == set(key), "Recheck filename matches and scope")
    verify({u.location for u in uses if u.revision} ==
           {k for k, v in key.items() if v[0] == "pinned"}, "Wrong revision")
    contexts = "".join(u.context() for u in inspect)
    short = "".join(u.context() for u in exact)
    verify(sorted(u.context() for u in uses) == sorted(ordinary.splitlines(keepends=True)),
           "Review text differs from the ordinary search")
    text = (root / target).read_text(encoding="utf-8") if (root / target).is_file() else ""
    if case == "withdrawn":
        verify("account below is withdrawn" in text, "Withdrawal missing")
    if case == "unrelated":
        verify("## Proposed handoff trial" in text, "Unrelated change missing")

    broken = set().union(*repairs.values())
    expected = {k for k, v in key.items() if case == "missing" and v[0] == "local"}
    review = {k for k, v in key.items() if notice and v[1] == "reassess"}
    verify(broken == expected, "Wrong repairs")
    verify(review <= locations(inspect), "A needed review was omitted")
    verify(len(repairs) == int(bool(expected)), "Unexpected number of repairs")
    repeated = plan(root, target, pinned, notice)
    verify(repeated == (uses, repairs, inspect, exact), "Unstable plan")
    extra = (len(set(repeated[1]) - set(repairs)) +
             len(locations(repeated[2]) - locations(inspect)))
    print(case, "uses", len(uses), "pages", len({k.rsplit(':', 1)[0] for k in found}),
          "full-path hits", len(hits(full)), "filename hits", len(hits(ordinary)),
          "filename bytes", len(ordinary.encode()))
    print("  repair groups", len(repairs), "broken links", len(broken),
          "contexts", len(inspect), "bytes", len(contexts.encode()),
          "reassess in key", len(review), "new on repeat", extra)
    if notice:
        print("  exact only", len(exact), "bytes", len(short.encode()),
              "missed", sorted(review - locations(exact)),
              "needless if held", sorted(locations(exact) - review))
    if show:
        for use in uses:
            reason = "repair" if use.location in broken else "read" if notice else "keep"
            label = "reviewer's choice: " + key[use.location][1] if notice else ""
            print(" ", reason, use.location, use.revision[:7] or "local", use.fragment or "-", label)
    if case == "missing":
        # Recover from the actual pinned reference, not the answer key.
        versions = {u.revision for u in uses if u.revision}
        verify(len(versions) == 1, "Recovery source ambiguous")
        recovered = pinned(versions.pop(), target)
        (root / target).write_bytes(recovered.encode("utf-8"))
        restored, remaining, _, _ = plan(root, target, pinned)
        verify(not remaining and restored == uses, "Restore did not repair every target")
        return recovered


def main(show):
    fixture = json.loads((HERE / "review.json").read_bytes())
    target = fixture["source"]
    verify(target == CITATION.as_posix(), "Different cited account")
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "base"
        archive = git("archive", "--format=zip", fixture["revision"])
        with zipfile.ZipFile(io.BytesIO(archive)) as files:
            files.extractall(base)
        for case in ("missing", "withdrawn", "unrelated"):
            root = Path(tmp) / case
            shutil.copytree(base, root)
            restored = compare(root, case, target, fixture["withdrawn_section"], fixture["uses"], show)
            if case == "missing":
                verify(restored.encode() == (base / target).read_bytes(), "Recovered version differed")
                print("  recovered bytes match the starting copy. All links resolve.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", action="store_true", help="show each use and its navigation status")
    main(parser.parse_args().show)
