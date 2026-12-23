"""Compare a notice about a pinned pair with the next observed review.

No network. With --git, reproduce merge checks in a disposable bare mirror.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

if __package__:
    from .check import Mirror, oid
    from .score import stamp, windows
else:
    from check import Mirror, oid
    from score import stamp, windows


ANCHORS = {
    "kafka": "4cb5f1ca124b810b32fcef1ca23f00faf70603b6",
    "saleor": "5c728c13cab6373088525a2a5462c01d0f0c4c66",
}
WEEK = 7 * 86400
ARCHIVE = Path(__file__).with_name("at-review.jsonl")


def starts(name):
    """One entry per PR. Separately keep the first conflict, if any."""
    result = {}
    for week, proposals in windows(name):
        for pr, h, seen, n, end, why, prior, events in proposals:
            point = dict(head=h, base=week["base"], paths=prior,
                         when=week["date"] + "T00:00:00Z")
            result.setdefault((pr, "entry"), point)
            if prior:
                result.setdefault((pr, "alert"), point)
            else:
                for i, touched, paths in events:
                    if paths:
                        b, when = week["landings"][i]
                        result.setdefault((pr, "alert"), dict(head=h, base=b,
                                                             paths=paths, when=when))
                        break
    return result


def cases(name):
    remaining = starts(name)
    for line in ARCHIVE.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        if item["repo"] != name:
            continue
        state = remaining.pop((item["pr"], item["start"]))
        elapsed = stamp(item["at"]) - stamp(state["when"])
        if not 0 < elapsed <= WEEK or (item["exit"] == "window" and elapsed != WEEK):
            raise ValueError("outside observation interval")
        if item["exit"] == "review":
            for k in ("tip", "onto"):
                oid(item[k])
            if stamp(item["committed"]) > stamp(item["at"]):
                raise ValueError("postdated review target")
        elif item["exit"] not in {"closed", "window", "tie", "undated"}:
            raise ValueError("unknown outcome")
        yield dict(**state, **item)
    if remaining:
        raise ValueError("missing observations")



def comparison(name):
    """Reconstruct the first submission after excluding reply-only threads."""
    for row in cases(name):
        if not row.get("reply_only"):
            yield row
            continue
        reason, at, tip, now = row["timeline"]
        if not stamp(row["at"]) < stamp(at) <= stamp(row["when"]) + WEEK:
            raise ValueError("invalid replacement time")
        replacement = {k: row[k] for k in ("repo", "pr", "start", "head", "base", "paths", "when")}
        replacement.update(exit=reason, at=at)
        if reason == "review":
            replacement.update(row["comparison"], tip=oid(tip), now=now)
            oid(replacement["onto"])
            if stamp(replacement["committed"]) > stamp(at):
                raise ValueError("postdated replacement")
        yield replacement


def verify(name, directory, selection=cases):
    mirror = Mirror(directory)
    # Keep first-parent order even when timestamps are not monotone.
    history = mirror.run("log", "--first-parent", "--format=%H %ct",
                         "--since=2025-06-15T00:00:00Z", ANCHORS[name])
    steps = [(h, int(t)) for h, t in (s.split() for s in history)]
    checked = 0
    for r in selection(name):
        if r["exit"] != "review":
            continue
        at = next(h for h, t in steps if t <= stamp(r["at"]))
        if at != r["onto"]:
            raise ValueError(("base at review", r["pr"]))
        if mirror.run("show", "-s", "--format=%ct", r["tip"]) != [str(stamp(r["committed"]))]:
            raise ValueError(("clock", r["pr"]))
        mirror.conflicts(r["base"], r["head"], r["paths"])
        mirror.conflicts(at, r["head"], r["frozen"])
        mirror.conflicts(r["base"], r["tip"], r["replacement"])
        mirror.conflicts(at, r["tip"], r["now"])
        checked += 1
    return checked


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("name", choices=sorted(ANCHORS))
    p.add_argument("--git", type=Path, help="Disposable bare clone with the cited objects")
    args = p.parse_args()
    for group in ("entry", "alert"):
        filtered = [r for r in comparison(args.name) if r["start"] == group]
        print("Without bare replies", group, dict(Counter(r["exit"] for r in filtered)),
              "conflicts", sum(bool(r.get("now")) for r in filtered))
    print("All submission records including replies")
    for group in ("entry", "alert"):
        group_rows = [r for r in cases(args.name) if r["start"] == group]
        print(group, dict(Counter(r["exit"] for r in group_rows)))
        print("original conflict, same proposal, review conflict")
        print(Counter((bool(r["paths"]), r["head"] == r["tip"], bool(r["now"]))
                      for r in group_rows if r["exit"] == "review"))
    if args.git:
        print("All submissions checked", verify(args.name, args.git))
        print("Without reply-only records", verify(args.name, args.git, comparison))


if __name__ == "__main__":
    main()
