"""Crank 25. Measure the text available at the update, before any later result."""
import argparse
import re
import subprocess

from support import ROOT

PAUSE = "76f321d2700a342c7b66c9a50ef2c4b46c2ecf29"
UPDATE = "974c55591772dbcfbf1a2a01c22040cc842c7a72"
DESIGN = "docs/iterations/14-meaning.md"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def changed_lines(patch, context):
    """Select only the new side. Exclude file headers, hunk labels and deleted lines."""
    active = False
    for line in patch.splitlines(keepends=True):
        if line.startswith(b"@@ "):
            active = True
        elif active and (line.startswith(b"+") or (context and line.startswith(b" "))):
            yield line[1:]


def read_inputs():
    if git("rev-parse", UPDATE + "^").decode().strip() != PAUSE:
        raise ValueError("The update must directly follow the saved proposal")
    files = git("diff", "--name-only", PAUSE, UPDATE).decode().splitlines()
    for path in files:
        patch = git("diff", "--no-ext-diff", "--no-textconv", "--unified=3",
                    "--diff-algorithm=myers", "--no-indent-heuristic", PAUSE, UPDATE, "--", path)
        yield path, (b"".join(changed_lines(patch, False)),
                     b"".join(changed_lines(patch, True)), git("show", UPDATE + ":" + path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", choices=["added", "nearby", "linked", "full"])
    args = parser.parse_args()
    inputs = dict(read_inputs())
    print("File | new lines | with nearby lines | full current document (UTF-8 bytes)")
    for path, columns in inputs.items():
        print(path, *map(len, columns))
    additions, nearby, full = [b"".join(texts) for texts in zip(*inputs.values())]
    print("Total", len(additions), len(nearby), len(full))
    # Follow the prior-test link that actually appears in the update.
    if b"14-meaning.md#what-the-tools-returned" not in additions:
        raise ValueError("No prior-test link in the update")
    match = re.search(rb"(?ms)^## What the tools returned\n.*?(?=^## )", inputs[DESIGN][2])
    if not match:
        raise ValueError("The linked section could not be located")
    section = match.group()
    print("Linked section", len(section), "bytes. Nearby plus section", len(nearby + section))
    for label, data in (("added", additions), ("nearby", nearby),
                        ("linked", nearby + section), ("full", full)):
        if args.show == label:
            print(data.decode("utf-8"))
        print(label, "contains these exact historical phrases:")
        for phrase in (b"8-to-8 pass", b"finding and checking the claimed result",
                       b"unrelated edit", b"No incremental prevention",
                       b"three location warnings", b"Conditional rewrite",
                       b"external pilot or new default"):
            print(" ", phrase.decode(), phrase in data)


if __name__ == "__main__":
    main()
