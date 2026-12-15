"""Compare two authorized readings of the same valid history, without scoring the change."""
import argparse
import json
from pathlib import Path

from view import GUIDE, load, select, stamp


def changes(rows, mode, start, end, *, notes_start=None, notes_end=None, include_basis=False):
    """One audience, one archive. Keep the two source and inference walks separate."""
    if stamp(start) > stamp(end):
        raise ValueError("The evidence cutoff moved backwards")
    if mode == "annotated" and stamp(notes_start) > stamp(notes_end):
        raise ValueError("The annotation cutoff moved backwards")
    old = select(rows, mode, start, annotations_at=notes_start)
    new = select(rows, mode, end, annotations_at=notes_end)
    before = {r["id"] for r in old}
    after = {r["id"] for r in new}
    refs = {r["ref"]: r["id"] for r in old if r["kind"] == "source"}
    added, replaced, lost = [], [], []
    for row in new:
        if row["id"] in before:
            continue
        prior = refs.get(row.get("ref"))
        if prior is None:
            added.append(row)
        else:
            replaced.append({"previous": prior, "current": row})
    for row in old:
        if row["kind"] == "assertion" and row["id"] not in after:
            lost.append(row["id"])
    result = dict(mode=mode, start=start, end=end, added=added,
                  replaced=replaced, absent_assertions=lost)
    if include_basis:
        # Keep the original edges. A replacement has a new ID and needs its own review.
        prior = {r["id"]: r for r in old}
        result["prior_basis"] = {
            key: dict(absent=[b for b in prior[key]["basis"] if b not in after],
                      retained=[b for b in prior[key]["basis"] if b in after])
            for key in lost
        }
    if mode == "annotated":
        result.update(notes_start=notes_start, notes_end=notes_end)
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=["historical", "reconstruct", "annotated"])
    cli.add_argument("start", help="first UTC cutoff")
    cli.add_argument("end", help="second UTC cutoff")
    cli.add_argument("--history", type=Path, default=GUIDE)
    cli.add_argument("--notes-start")
    cli.add_argument("--notes-end")
    cli.add_argument("--basis", action="store_true", help="partition former direct premises by visibility")
    args = cli.parse_args()
    try:
        result = changes(load(args.history), args.mode, args.start, args.end,
                         notes_start=args.notes_start, notes_end=args.notes_end, include_basis=args.basis)
    except (ValueError, OSError) as exc:
        cli.error(str(exc))
    print(json.dumps(result, sort_keys=True, ensure_ascii=True))


if __name__ == "__main__":
    main()
