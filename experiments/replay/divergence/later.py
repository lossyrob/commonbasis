"""What if the latest submitted review determined which proposal we checked?"""
import argparse
from collections import Counter
import json
from pathlib import Path

if __package__:
    from .check import Mirror, oid
    from .score import windows, stamp
else:
    from check import Mirror, oid
    from score import windows, stamp


def alternatives(name, mirror=None):
    """Expand archived substitutions. The original weekly sample stays fixed."""
    path = Path(__file__).with_name(name + "-later.jsonl")
    archive = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if not row["counts"] or row["relation"] not in ("earlier", "later", "diverged"):
            raise ValueError(row)
        for i, count in enumerate(row["counts"], row["first"]):
            key = (row["week"], row["pr"], i)
            if key in archive or type(count) is not int or count < 0:
                raise ValueError(key)
            archive[key] = row, count

    for week, proposals in windows(name):
        for pr, head, seen, length, stop, reason, initial, changes in proposals:
            by_index = {i: k for i, overlap, k in changes}
            actual = initial
            ticks = [(week["base"], week["date"] + "T00:00:00Z")] + week["landings"][:length]
            for i, (base, when) in enumerate(ticks, -1):
                actual = by_index.get(i, actual)
                entry = archive.pop((week["date"], pr, i), None)
                if entry is None:
                    continue
                row, count = entry
                tip = oid(row["tip"])
                if head == tip or not stamp(seen) < stamp(row["submitted"]) <= stamp(when):
                    raise ValueError(("ineligible review", pr, i))
                if mirror:
                    if i == row["first"]:
                        common = mirror.run("merge-base", head, tip)[0]
                        order = ("earlier" if tip == common else
                                 "later" if head == common else "diverged")
                        dated = int(mirror.run("show", "-s", "--format=%ct", tip)[0])
                        if order != row["relation"] or dated > stamp(row["submitted"]):
                            raise ValueError(("history", head, tip))
                    mirror.conflicts(base, head, actual)
                    mirror.conflicts(base, tip, count)
                yield dict(pr=pr, head=head, tip=tip, base=base, order=row["relation"],
                           original=actual, substitute=count, review=row["review"])
    if archive:
        raise ValueError("substitution outside original sample")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=("kafka", "saleor"))
    parser.add_argument("--git", type=Path, help="Disposable bare mirror for Git replay")
    args = parser.parse_args()
    rows = list(alternatives(args.name, Mirror(args.git) if args.git else None))
    pairs = {(r["head"], r["tip"]): r["order"] for r in rows}
    print("Distinct ordered pairs", Counter(pairs.values()))
    print("Substitutions", len(rows))
    print("Changes by PR, previous conflict, new conflict")
    print(Counter((r["pr"], bool(r["original"]), bool(r["substitute"])) for r in rows
                  if bool(r["original"]) != bool(r["substitute"])))


if __name__ == "__main__":
    main()
