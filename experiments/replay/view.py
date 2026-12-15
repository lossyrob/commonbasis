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


def select(rows, mode, at, omit=()):
    """Project a validated, single-audience history independent of line order."""
    order = _validate(rows)
    cutoff = stamp(at)
    omitted = set(omit)
    if mode not in ("historical", "reconstruct") or (omitted and mode != "historical"):
        raise ValueError("Remove a stored assertion only in historical mode")
    eligible, latest = {}, {}
    for row in rows:
        when = stamp(row["available_at"])
        if when > cutoff:
            continue
        if mode == "historical":
            if row["recorded_at"] is None or stamp(row["recorded_at"]) > cutoff:
                continue
        elif row["kind"] != "source":
            continue
        if row["kind"] == "source":
            ref = row["ref"]
            if ref not in latest or when > stamp(latest[ref]["available_at"]):
                latest[ref] = row
        else:
            eligible[row["id"]] = row

    # A gap occupies its version's place. Never fall back to a superseded body.
    result = {r["id"]: dict(r) for r in latest.values()}
    if mode == "reconstruct":
        for row in result.values():
            del row["recorded_at"]
    usable = {key for key, row in result.items() if "gap" not in row}
    for key in order:
        if key in eligible and set(eligible[key]["basis"]) <= usable:
            result[key] = eligible[key]
            usable.add(key)
    if not omitted <= eligible.keys() & result.keys():
        raise ValueError("Omit only a visible assertion")
    # Remove downstream interpretations too, even with all source text retained.
    for key in order:
        if key in eligible and key in result and (key in omitted or omitted.intersection(eligible[key]["basis"])):
            del result[key]
            omitted.add(key)
    return sorted(result.values(), key=lambda r: (stamp(r["available_at"]), r["id"]))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=["historical", "reconstruct"])
    cli.add_argument("at", help="UTC timestamp, or HH:MM for the guide")
    cli.add_argument("--history", type=Path, default=GUIDE)
    cli.add_argument("--omit", action="append", default=[], metavar="ASSERTION")
    args = cli.parse_args()
    at = args.at
    if args.history == GUIDE and len(at) == 5:
        at = "2026-01-12T" + at + ":00Z"
    try:
        rows = load(args.history)
        records = select(rows, args.mode, at, args.omit)
    except (ValueError, OSError) as exc:
        cli.error(str(exc))
    for row in records:
        print(json.dumps(row, sort_keys=True, ensure_ascii=True))


if __name__ == "__main__":
    sys.exit(main())
