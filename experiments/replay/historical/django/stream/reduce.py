"""Summarize repeat costs and changes. No new Django or Git calls."""
import csv
from datetime import datetime
import json
from pathlib import Path
import sys


COLUMNS = ["n", "revision", "utc", "files", "prior", "other", "prior_ms", "other_ms"]
FILES = {"django/db/models/expressions.py": "E", "django/db/models/fields/json.py": "J",
         "docs/ref/models/expressions.txt": "D"}


def pack(source, folder):
    options = {"prior": {}, "other": {}}
    dest = folder / "observations.json"
    with source.open() as stream, (folder / "events.tsv").open("w") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(COLUMNS)
        for row in map(json.loads, stream):
            fields = [row["n"], row["revision"], row["utc"],
                      "".join(FILES[f] for f in row["cites"]) + ("C" if row["composite"] else "")]
            for which, values in options.items():
                check = row[which]
                item = {k:v for k,v in check.items() if k != "elapsed_ms"}
                key = next((k for k,v in values.items() if item == v), str(len(values)))
                values[key] = item
                fields.append(key)
            writer.writerow(fields + [row["prior"]["elapsed_ms"], row["other"]["elapsed_ms"]])
    dest.write_text(json.dumps(options, indent=2, sort_keys=True) + "\n")


def summarize(folder):
    observed = json.loads((folder / "observations.json").read_text())
    with (folder / "events.tsv").open() as stream:
        events = list(csv.DictReader(stream, delimiter="\t"))
    assert [int(r["n"]) for r in events] == list(range(-1, 325))
    rows = {int(r["n"]): r for r in events}
    follow = list(range(1, 325))
    stamp = {n: datetime.fromisoformat(rows[n]["utc"]) for n in follow}
    assert all(stamp[n] <= stamp[n+1] for n in follow[:-1])
    weekly = {stamp[n].isocalendar()[:2]: n for n in follow}
    schedules = {"every": follow,
                 "named": [n for n in follow if set(rows[n]["files"]) & set("EJD")],
                 "including_tests": [n for n in follow if rows[n]["files"]],
                 "weekly": list(weekly.values())}
    result = {"scope": "Commits 1 through 324 inclusive, separate parent and starting checks."}
    for which in ("prior", "other"):
        invalid = [n for n in rows if observed[which][rows[n][which]]["exit"]]
        if invalid:
            raise ValueError(f"{which} failed at {invalid}. Inspect instead of scoring.")
        changes = [n for n in follow if rows[n][which] != rows[n-1][which]]
        readings = {"moves": changes, "schedules": {}}
        for schedule, indices in schedules.items():
            # For an actual transition, find the first replay within that uninterrupted state.
            # A state that appeared and reverted between checks would be unavailable.
            hits = {}
            for n, until in zip(changes, changes[1:] + [325]):
                match = next((m for m in indices if n <= m < until), None)
                delay = None if match is None else [match-n, int((stamp[match]-stamp[n]).total_seconds())]
                hits[str(n)] = delay
            readings["schedules"][schedule] = dict(
                runs=len(indices), time_ms=round(sum(float(rows[n][which+"_ms"]) for n in indices), 2),
                delay_commits_seconds=hits)
        result[which] = readings
    return result


if __name__ == "__main__":
    folder = Path(__file__).parent
    if len(sys.argv)==2:
        pack(Path(sys.argv[1]), folder)
    print(json.dumps(summarize(folder), indent=2))
