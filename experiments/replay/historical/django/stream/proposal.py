"""Check the public review tree separately from main and repeat both observations."""
from pathlib import Path
import json
import sys
import tempfile
from replay import ANCHOR, PARENT, HERE, check, git, tree

HEAD = "7ea3269804ec1bc3775e0307f35ac18588ca9ecd"
BEFORE = "b172e64f484529972b38d62d1620bb2be107b43f"
CHANGE = "00c690efbc0b10f67924687f24a7b30397bf47d9"


REPAIR = "47e5bb3f818dda4fd7dc84e35e0ca64db977089d"
LAND = "c1fa3fdd040718356e5a3b9a0fe699d73f47a940"
BASE = "957951755259b412d5113333b32bf85871d29814"


def inspect(repo, python, *, repair=False):
    current = {}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        positions = [(HEAD+"^^", PARENT), (BEFORE, ANCHOR), (HEAD, CHANGE)]
        if repair:
            positions = [(REPAIR+"^", BASE), (REPAIR, LAND)]
        for pending, merged in positions:
            oid = git(repo, "rev-parse", pending).decode().strip()
            paths = git(repo, "diff", "--name-only", oid, merged).decode().splitlines()
            package = git(repo, "rev-parse", oid+":django").decode().strip()
            assert git(repo, "rev-parse", merged+":django").decode().strip() == package
            current = tree(repo, oid, root, current)
            yield dict(pending=oid, merged=merged, different=paths, package=package,
                       prior=check(python, HERE / "originbox/keep/probe.py", root),
                       other=check(python, HERE / "additional.py", root))


if __name__ == "__main__":
    for row in inspect(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).absolute(), repair="--repair" in sys.argv[3:]):
        print(json.dumps(row, sort_keys=True))
