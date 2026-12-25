"""Compare two public pending heads, a later update and repair. Read source only.

Run on a disposable Git copy. merge-tree writes objects in that copy.
This extracts a specific known menu construction. It is not a general parser.
"""
import json
from pathlib import Path
import re
import subprocess
import sys


BASE = "062a2e41d3d2170ee144deff7b8e0fd252de96e2"
COMMAND = "e1bbe7a731e44efe339404c36fa44c055b544c49"
TESTS = "e10b7b6dae5cd28da65cc7643f558157c998fb99"
UPDATE = "404b15206fb92b18c402e03c5abb76e22b2eb50b"
BEFORE = "52c3a03881e7dd639dddbfb79ede6d6a4aad96bd"
REPAIR = "5ab5fcfbd914efd17939a1b40385428a0639aaef"
LAND = "6f2cf2c0ad5f0a18b1db6345a6147f454fd8da62"
TAG = "0807fcd48a64d9ea712fd0db7e8dfbf40239bc66"
MENU = "packages/tree-extension/src/index.ts"
SPEC = "ui-tests/test/terminal.spec.ts"


def extract(menu, spec):
    # In this family the first baseCommands entry supplies New > Terminal.
    entry, = re.findall(r"const baseCommands = \[\s*([^,\n]+),", menu)
    if entry == "CommandIDs.createNewTerminal":
        command, = re.findall(r"export const createNewTerminal = '([^']+)';", menu)
    elif entry == "'terminal:create-new'":
        command = entry[1:-1]
    else:
        raise ValueError(entry)
    if spec is None:
        return dict(menu=command, selector=None, equal=None)
    selector, = re.findall(r'\.lm-Menu \[data-command="([^"]+)"\]', spec)
    return dict(menu=command, selector=selector, equal=selector == command,
                literal_present=("'" + selector + "'") in menu)


def observe(directory):
    def git(*args):
        return subprocess.check_output(["git", "-C", directory, *args]).decode("utf-8").strip()

    base = git("merge-base", COMMAND, TESTS)
    if base != BASE or git("rev-parse", REPAIR + "^") != BEFORE:
        raise ValueError("unexpected ancestry")
    combined = git("merge-tree", "--write-tree", COMMAND, TESTS)
    observations = {}
    for name, ref in [("base", BASE), ("command", COMMAND), ("test", TESTS),
                      ("combined", combined), ("update", UPDATE), ("before_repair", BEFORE),
                      ("repair", REPAIR), ("land", LAND), ("release", TAG)]:
        menu = git("show", ref + ":" + MENU)
        spec = git("show", ref + ":" + SPEC) if git("ls-tree", ref, SPEC) else None
        observations[name] = dict(revision=ref, **extract(menu, spec))
    return {"command_files": git("diff", "--name-only", base, COMMAND).splitlines(),
            "test_files": git("diff", "--name-only", base, TESTS).splitlines(),
            "repair_files": git("diff", "--name-only", BEFORE, REPAIR).splitlines(),
            "observations": observations}


if __name__ == "__main__":
    if observe(sys.argv[1]) != json.loads(Path(__file__).with_suffix(".json").read_bytes()):
        raise SystemExit("menu or tree comparison differs")
    print("Pair observations match")
