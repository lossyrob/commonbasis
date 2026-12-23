"""What if the latest submitted review determined which proposal we checked?"""
import argparse
from collections import Counter
import json
from pathlib import Path

if __package__:
    from .at_review import ANCHORS, WEEK, cases
    from .check import Mirror, oid
    from .score import windows, stamp
else:
    from at_review import ANCHORS, WEEK, cases
    from check import Mirror, oid
    from score import windows, stamp


def alternatives(name, mirror=None, *, others=False):
    """Expand archived substitutions. The original weekly sample stays fixed."""
    if others and name == "saleor":
        return  # No substituted observations in this arm.
    path = Path(__file__).with_name(name + ("-others.jsonl" if others else "-later.jsonl"))
    archive = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if others and row["author"]:
            raise ValueError("author in other-account selection")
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
                           author=row["author"], state=row["state"],
                           reply_only=(row["comments"] == row["replies"] == 1
                                       and not row["opens"] and not row["summary"]
                                       and row["state"] == "COMMENTED"),
                           thread_original=row["original"],
                           original=actual, substitute=count, review=row["review"])
    if archive:
        raise ValueError("substitution outside original sample")


def followups(name, mirror=None):
    """Reselect after an author comment. Preserve the original seven-day cut."""
    data = json.loads(Path(__file__).with_name("other-review.json").read_text(encoding="utf-8"))
    if mirror:
        log = mirror.run("log", "--first-parent", "--format=%H %ct", ANCHORS[name])
        parents = [(h, int(t)) for h, t in (line.split() for line in log)]
    for row in cases(name):
        if row["start"] != "alert" or row["exit"] != "review":
            continue
        value = data[str(row["pr"])]
        if not row["author"]:
            if mirror:
                common = mirror.run("merge-base", row["tip"], row["base"])[0]
                if (common == row["base"]) != value["includes"]:
                    raise ValueError(("ancestry", row["pr"]))
            yield row, row, value["includes"]
            continue
        if value is not None:
            when = stamp(value["at"])
            if not stamp(row["at"]) < when <= stamp(row["when"]) + WEEK:
                raise ValueError("replacement outside window")
            tip = oid(value["tip"])
            if mirror:
                base = next(h for h, t in parents if t <= when)
                if base != value["onto"] or int(mirror.run("show", "-s", "--format=%ct", tip)[0]) > when:
                    raise ValueError(("replacement pair", row["pr"]))
                mirror.conflicts(base, tip, value["now"])
        yield row, value, None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=("kafka", "saleor"))
    parser.add_argument("--git", type=Path, help="Disposable bare mirror for Git replay")
    args = parser.parse_args()
    mirror = Mirror(args.git) if args.git else None
    rows = list(alternatives(args.name, mirror))
    pairs = {(r["head"], r["tip"]): r["order"] for r in rows}
    print("Non-reply substitutions", sum(not r["reply_only"] for r in rows))
    print("Distinct ordered pairs", Counter(pairs.values()))
    print("Substitutions", len(rows))
    print("Changes by PR, previous conflict, new conflict")
    print(Counter((r["pr"], bool(r["original"]), bool(r["substitute"])) for r in rows
                  if bool(r["original"]) != bool(r["substitute"])))

    other = list(alternatives(args.name, mirror, others=True))
    print("Different login, scheduling substitutions", len(other))
    print("Different login, conflict at subsequent review",
          Counter(bool(next_row["now"]) for _, next_row, _ in followups(args.name, mirror)
                  if next_row is not None))


if __name__ == "__main__":
    main()
