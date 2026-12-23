"""Measure calls, stdout bytes and elapsed seconds in the saved comparisons."""
import json
from pathlib import Path
from statistics import median


def rows():
    with Path(__file__).with_name("runs.jsonl").open(encoding="utf-8") as source:
        for line in source:
            yield json.loads(line)


def medians(phase):
    return {edition: tuple(map(median, zip(*(t[1:] for t in phase["trials"] if t[0] == edition))))
            for edition in ("full", "one", "eight", "thirtytwo")}


def first(backend):
    return [(row, medians(row["reads"][0])) for row in rows() if row["backend"] == backend]


if __name__ == "__main__":
    for label in ("sqlite", "postgres"):
        sample = first(label)
        for row, result in sample:
            print(label, row.get("case", row.get("size")), " ".join(
                f"{key} {calls:g} / {size:.0f} / {seconds:.4f}"
                for key, (calls, size, seconds) in result.items()))
        chains = [values for row, values in sample if "case" in row]
        for variant in ("one", "eight", "thirtytwo"):
            print(label, variant, len(chains), "chain cases, fewer bytes / faster",
                  *(sum(r[variant][index] < r["full"][index] for r in chains) for index in (1, 2)))
