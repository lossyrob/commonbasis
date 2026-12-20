"""Exercise a trusted candidate on a copy of a populated schema 4 SQLite store."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from operations import client, seed, snapshot


def replay(root, baseline, candidate, claims):
    original = root / "original"
    restored = root / "restored"
    original.mkdir()
    restored.mkdir()
    old = client(original, baseline)
    new = client(restored, candidate)
    start, end = old("version"), new("version")
    # Schema 4 predates the installer. Only the baseline may omit its status.
    if "install" not in end:
        raise ValueError("candidate version must report the install field")
    if start["schema"] != 4 or start.get("install") is not None or end["install"] is not None:
        raise ValueError("use standalone builds and a schema 4 baseline")

    keys = seed(old, original, claims)
    expected = snapshot(old, *keys)
    with closing(sqlite3.connect(original / "simplex.sqlite")) as db, \
            closing(sqlite3.connect(restored / "simplex.sqlite")) as copy:
        db.backup(copy)

    # The old client retains its own database, even if the upgrade is irreversible.
    for _ in range(2):
        migration = new("migrate")
        assert migration["schema"] == end["schema"]
        with closing(sqlite3.connect(restored / "simplex.sqlite")) as db:
            assert db.execute("SELECT max(version) FROM simplex_schema").fetchone() == (end["schema"],)
        assert snapshot(new, *keys) == expected

    project, before, _ = keys
    page = expected["view"]
    sizes = {}
    for label, args in [("view", ["view", "--limit", "1"]),
                        ("trace", ["trace", "run"]),
                        ("find", ["find", "--source", "results"]),
                        ("inbox", ["inbox", "--after", str(before["through"])])]:
        new("--project", project, *args, measure=lambda n: sizes.update({label: n}))

    # A database can be readable while new writes or event allocation are broken.
    added = new("--project", project, "note", "Write after migration.", "--basis", page["pin"])
    assert added["event"] == page["through"] + 1 and added["client_build"] == end["build"]
    assert new("--project", project, "receipt", added["receipt"]) == added
    assert new("--project", project, "view", "--at", page["pin"], "--limit", "1") == page
    assert snapshot(old, *keys) == expected

    builds = [start["build"], end["build"]]
    comparison = "same-build-control" if builds[0] == builds[1] else "different-builds"
    return {"comparison": comparison, "schema": [start["schema"], end["schema"]], "builds": builds,
            "claims": claims, "before": before["pin"], "challenged": page["pin"],
            "stdout_bytes": sizes}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--claims", type=int, default=2, help="total claims including proof and dependent work")
    parser.add_argument("--keep", type=Path, help="keep generated homes in this new private directory")
    args = parser.parse_args()
    if not __debug__ or args.claims < 2:
        parser.error("enable Python assertions and use at least two claims")
    first = args.baseline.resolve(strict=True)
    second = args.candidate.resolve(strict=True)
    if args.keep:
        args.keep.mkdir(mode=0o700)
        result = replay(args.keep.resolve(), first, second, args.claims)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            result = replay(Path(tmp), first, second, args.claims)
    print(json.dumps(result))
