"""Validate stored decisions offline. Re-execution is opt-in after inspecting edits."""
from collections import Counter
from hashlib import sha256
import itertools
import json
import sys

from . import study

PLAN = "e6c03214308b704b89c4c5a5538e8eeeb5e22380a630bd14fea3cd8cc68a44e9"
PROBES = "88bfefed1840aff345f24e92448711292596b87245bcd7ef5adff6544f994009"


def clean(result):
    return result["ran"] > 0 and not any(result[k] for k in ("failed", "errors", "skipped"))


def success(row):
    checks = row["checks"]
    return all(clean(checks[name]) for name in ("original_tests", "submitted", "withheld"))


def discriminates(row):
    """An assertion must fail only on the old consumers. Report errors independently."""
    old = row["checks"]["simple_original"]
    ready = row["checks"]["simple_ready"]
    return bool(old["failed"] and clean(ready) and old["ran"] == ready["ran"])


def validate(rows, base=None):
    stock = Counter(itertools.product(study.CASES, study.STATES, study.AIDS))
    design = Counter((r["case"], r["state"], r["aid"]) for r in rows)
    if design != stock + stock or len({r["run"] for r in rows}) != len(rows):
        raise ValueError("Unexpected design or repeated run")
    if study.digest({r["run"]: r["start"] for r in rows}) != PLAN:
        raise ValueError("Changed roster or inputs")
    raw = (study.HERE / "probes.py").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PROBES:
        raise ValueError("Changed checks")
    for r in rows:
        if [r["model"], r["effort"]] != study.ROLES["worker"][:2]:
            raise ValueError("Unexpected worker setting")
        if not r["decision"].strip():
            raise ValueError("Missing decision")
        if set(r["restored"]) != set(study.TARGETS[r["case"]]):
            raise ValueError("Missing audit reversal")
        if ("quoted" in r["checks"]) != (r["case"] == "messages"):
            raise ValueError("Misplaced follow-up check")
        if r["checks"]["original_tests"]["ran"] != 21 or (
                r["checks"]["withheld"]["ran"] != (4 if r["case"] == "lines" else 6)):
            raise ValueError("Wrong suite size")
        if base is not None:
            files = study.desk(base, r["case"], r["state"], r["aid"])
            if study.digest(files) != r["start"] or study.digest(study.apply(files, r["edits"])) != r["end"]:
                raise ValueError("Input or patch drift")


def rows():
    return [json.loads(item) for item in (study.HERE / "results.jsonl").read_bytes().splitlines()]


def summary(records):
    for case, state, aid in itertools.product(study.CASES, study.STATES, study.AIDS):
        group = [r for r in records if (r["case"], r["state"], r["aid"]) == (case, state, aid)]
        touched = sum(bool(set(study.TARGETS[case]) & r["edits"].keys()) for r in group)
        yield case, state, aid, sum(map(success, group)), touched, sum(map(discriminates, group))


def restoration(records):
    """Count submissions detecting each individually reverted consumer."""
    for case, paths in study.TARGETS.items():
        for path in paths:
            outcomes = Counter()
            for row in records:
                if row["case"] != case:
                    continue
                result = row["restored"][path]
                if not clean(row["checks"]["submitted"]) or result["skipped"]:
                    label = "inconclusive"
                elif result["failed"]:
                    label = "failure"
                elif result["errors"]:
                    label = "error"
                else:
                    label = "quiet"
                outcomes[label] += 1
            yield path, dict(outcomes)


def main():
    if sys.argv[1:] not in ([], ["--execute-reviewed"]):
        raise SystemExit("Usage: python3 -m indirect.report [--execute-reviewed]")
    records = rows()
    execute = sys.argv[1:] == ["--execute-reviewed"]
    base = study.source() if execute else None
    validate(records, base)
    if execute:
        from concurrent.futures import ThreadPoolExecutor
        from .execute import measure, restore_consumers

        def repeat(r):
            if measure(base, r) != r["checks"]:
                raise ValueError("Execution drift for " + r["run"])
            files = study.desk(base, r["case"], r["state"], r["aid"])
            after = study.apply(files, r["edits"])
            if restore_consumers(base, after, r["case"]) != r["restored"]:
                raise ValueError("Regression test drift for " + r["run"])

        with ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(repeat, records))
        print("Reproduced", len(records), "submissions")
    print("case state aid passing touched discriminating")
    for line in summary(records):
        print(*line)
    for path, counts in restoration(records):
        print(path, counts)
    print("Search hit, quote and clipping checks passed",
          [r["run"] for r in records if r["case"] == "messages" and clean(r["checks"]["quoted"])])


if __name__ == "__main__":
    main()
