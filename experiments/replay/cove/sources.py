"""Optional check against a local Apache Kafka Git object store. No checkout or fetch."""
import json
from pathlib import Path
import re
import subprocess
import sys


CUTS = {
    "W": "4f2114a49e124e33ab8495f982bbe73ec140e6a4",
    "U": "423330ebe7d76697f6cb108530fcd4cb8be1db48",
    "J": "27b8a5eaa8355c2999ab58a52b703e35d9fd2e9b",
}
DIRECTORY = "clients/src/main/resources/common/message"


def read_rows(repository, build, commit=None):
    """Read the top-level fields of request definitions at these pinned cuts only."""
    git = ["git", "-C", str(repository)]
    tree = (commit or CUTS[build]) + ":" + DIRECTORY
    paths = subprocess.check_output(git + ["ls-tree", "--name-only", tree]).splitlines()
    requests = [tree.encode() + b"/" + p for p in paths if p.endswith(b"Request.json")]
    objects = subprocess.check_output(git + ["cat-file", "--batch"],
                                      input=b"".join(p + b"\n" for p in requests))
    rows = []
    for path in requests:
        header, _, objects = objects.partition(b"\n")
        if b" blob " not in header:
            raise ValueError(path)
        length = int(header.split()[-1])
        source = objects[:length].decode("utf-8")
        objects = objects[length + 1:]
        # Kafka schemas include comments and may include trailing commas in fields.
        fields = {}
        for line in source.splitlines():
            m = re.match(r'^  "(name|apiKey|validVersions|listeners)"\s*:\s*(.+)', line)
            if m:
                fields[m[1]] = json.JSONDecoder().raw_decode(m[2])[0]
        key = fields["apiKey"]
        if 87 <= key <= 96 and "broker" in fields["listeners"]:
            low, _, high = fields["validVersions"].partition("-")
            for version in range(int(low), int(high or low) + 1):
                rows.append(dict(build=build, key=key, version=version, name=fields["name"]))
    return sorted(rows, key=lambda row: (row["key"], row["version"]))


def trace(repository):
    """Reconstruct each update to the two-build follow-up, in first-parent order."""
    start, stop = CUTS["U"], CUTS["J"]
    args = ["git", "-C", str(repository), "log", "--first-parent", "--reverse",
            "--format=%H", start + ".." + stop]

    def commits(*extra):
        return subprocess.check_output(args + list(extra)).decode("ascii").splitlines()

    positions = {sha: i for i, sha in enumerate(commits(), start=1)}
    old = read_rows(repository, "U")
    events = []
    for sha in commits("--", DIRECTORY + "/*Request.json"):
        current = read_rows(repository, "U", sha)
        events.append(dict(position=positions[sha], commit=sha, changed=current != old,
                           rows=current if current != old else None))
        old = current
    return dict(total=len(positions), events=events)


if __name__ == "__main__":
    stored = json.loads(Path(__file__).with_name("inventory.json").read_text(encoding="utf-8"))
    rows = []
    for alias in CUTS:
        rows.extend(read_rows(sys.argv[1], alias))
        print(alias, len(rows), "cumulative rows")
        if alias in ("U", "J") and rows != stored["prior" if alias == "U" else "accepted"]:
            raise SystemExit("inventory differs at " + alias)
    sequence = Path(__file__).with_name("moving.json")
    if trace(sys.argv[1]) != json.loads(sequence.read_text(encoding="utf-8"))["history"]:
        raise SystemExit("request history differs")
    print("History matches")
