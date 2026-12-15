"""Select reader inputs for one audience. No network, answer key or inferred links."""
import argparse
from datetime import datetime
from graphlib import TopologicalSorter
import json
from pathlib import Path
import sys

GUIDE = Path(__file__).with_name("guide.jsonl")
COMMON = {"id", "kind", "by", "effective_at", "available_at", "recorded_at"}
SOURCE = {"ref", "revision", "item", "text", "gap"}
ASSERTION = {"subject", "relation", "object", "scope", "basis", "origin"}


def stamp(value):
    if not isinstance(value, str):
        raise ValueError("Expected a UTC timestamp")
    instant = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    if instant.isoformat(timespec="seconds") + "Z" != value:
        raise ValueError("Expected a full UTC timestamp")
    return instant


def _unique(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError("Duplicate field in replay input")
    return record


def load(path):
    with path.open(encoding="utf8") as lines:
        return [json.loads(line, object_pairs_hook=_unique) for line in lines if line.strip()]


def _validate(rows):
    ids, versions, order, needs = set(), set(), set(), {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Expected a record")
        source = row.get("kind") == "source"
        fields = COMMON | (SOURCE if source else ASSERTION)
        if row.get("kind") not in ("source", "assertion") or row.keys() - fields:
            raise ValueError("Unexpected record type or field")
        required = fields - ({"item", "text", "gap"} if source else set())
        if required - row.keys():
            raise ValueError("Missing record fields")
        for key in row.keys() - {"scope", "basis"}:
            value = row[key]
            if key == "recorded_at" and value is None:
                continue  # A reconstructed receipt need not have existed in the old store.
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Invalid {key}")
            if key.endswith("_at"):
                stamp(value)
        key = row["id"]
        if key in ids:
            raise ValueError("Repeated record ID")
        ids.add(key)
        if source:
            if ("text" in row) == ("gap" in row):
                raise ValueError("Supply either text or a gap for each source")
            version = (row["ref"], row["revision"])
            instant = (row["ref"], stamp(row["available_at"]))
            if version in versions or instant in order:
                raise ValueError("Ambiguous version or availability order")
            versions.add(version)
            order.add(instant)
        else:
            for name in ("scope", "basis"):
                values = row[name]
                if not isinstance(values, list) or not values or not all(
                        isinstance(v, str) and v.strip() for v in values):
                    raise ValueError(f"Invalid {name}")
            needs[key] = row["basis"]
    if any(ref not in ids for refs in needs.values() for ref in refs):
        raise ValueError("Missing assertion input")
    return list(TopologicalSorter(needs).static_order())


def select(rows, mode, at, omit=(), *, annotations_at=None, withhold=()):
    """Project a validated, single-audience history independent of line order."""
    order = _validate(rows)
    cutoff = stamp(at)
    if mode not in ("historical", "reconstruct", "annotated"):
        raise ValueError("Unknown replay mode")
    if (mode == "annotated") != (annotations_at is not None):
        raise ValueError("The annotated mode requires --annotations-at. Other modes do not accept it.")
    recorded = stamp(annotations_at) if mode == "annotated" else cutoff
    omitted = set(omit)
    if omitted and mode == "reconstruct":
        raise ValueError("Reconstruction includes no assertions to remove")
    eligible, latest = {}, {}
    for row in rows:
        when = stamp(row["available_at"])
        if row["kind"] == "source":
            if when > cutoff:
                continue
            if mode == "historical" and (row["recorded_at"] is None or stamp(row["recorded_at"]) > cutoff):
                continue
            ref = row["ref"]
            if ref not in latest or when > stamp(latest[ref]["available_at"]):
                latest[ref] = row
        elif (mode != "reconstruct" and row["recorded_at"] is not None
              and when <= recorded and stamp(row["recorded_at"]) <= recorded):
            eligible[row["id"]] = row

    # A gap occupies its version's place. Never fall back to a superseded body.
    result = {r["id"]: dict(r) for r in latest.values()}
    if mode != "historical":
        for row in result.values():
            del row["recorded_at"]
    usable = {key for key, row in result.items() if "gap" not in row}
    hidden = set(withhold)
    if not hidden <= usable:
        raise ValueError("Withhold only a visible source with text")
    for key in order:
        if key in eligible and set(eligible[key]["basis"]) <= usable:
            result[key] = eligible[key]
            usable.add(key)
    if not omitted <= eligible.keys() & result.keys():
        raise ValueError("Omit only a visible assertion")
    # Intervention happens after version selection. Do not revive an older body.
    for key in hidden:
        del result[key]
    omitted.update(hidden)
    for key in order:
        if key in eligible and key in result and (key in omitted or omitted.intersection(eligible[key]["basis"])):
            del result[key]
            omitted.add(key)
    return sorted(result.values(), key=lambda r: (stamp(r["available_at"]), r["id"]))


def render(rows, mode, at, omit=(), *, annotations_at=None, withhold=()):
    """Build only the supplied view. No counts or digests of excluded inputs."""
    records = select(rows, mode, at, omit, annotations_at=annotations_at, withhold=withhold)
    if mode == "annotated":
        records.insert(0, dict(kind="view", mode=mode, source_at=at, annotations_at=annotations_at))
    return "".join(json.dumps(row, sort_keys=True, ensure_ascii=True) + "\n" for row in records)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=["historical", "reconstruct", "annotated"])
    cli.add_argument("--annotations-at", help="separate cutoff for saved interpretations in annotated mode")
    cli.add_argument("at", help="UTC timestamp, or HH:MM for the guide")
    cli.add_argument("--history", type=Path, default=GUIDE)
    cli.add_argument("--omit", action="append", default=[], metavar="ASSERTION")
    cli.add_argument("--withhold", action="append", default=[], metavar="SOURCE")
    args = cli.parse_args()

    def timestamp(value):
        if value is not None and args.history == GUIDE and len(value) == 5:
            return "2026-01-12T" + value + ":00Z"
        return value

    try:
        rows = load(args.history)
        result = render(rows, args.mode, timestamp(args.at), args.omit,
                        annotations_at=timestamp(args.annotations_at), withhold=args.withhold)
    except (ValueError, OSError) as exc:
        cli.error(str(exc))
    sys.stdout.write(result)


if __name__ == "__main__":
    sys.exit(main())
