"""Measure the text in the Crank 11 handoff comparison. Requires Git history.

The investigator chose the cuts and assessed the decisions in qualifiers.md.
This script checks the extracts against the earlier record and counts words.
"""
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[2]
PIN = "07069b6664a6ab7044eaf3627504fa970919cf2c"
RECORD = "feedback/discussion-1.md"

# Paragraph line numbers in PIN, short extract, additional clauses.
# Each extract keeps the same report ID and subject in all versions.
CASES = {
    "w023": (
        (95,),
        "Both found the first blocker 19 days before it was confirmed.",
        ("after an audit already described it.",),
    ),
    "w027": (
        (13, 15),
        "One receiver worked from the follow-up and reported the gap.",
        ("The two originals arrived after the first turns.",
         "Both receivers noticed the gap."),
    ),
    "w029": (
        (19,),
        "The delayed original arrived after completion.",
        ("The second receiver worked mostly from recovered history.",
         "Its resend then excluded an edit and governed the remaining work.",
         "A separate correction added a classification rule."),
    ),
    "w030": (
        (118, 120),
        "Reaching all the passages was insufficient in this pair.",
        ("With no hits, necessity is untested.",
         "Including side files removed the apparent gain on the second gap because "
         "the original run's side file already earned partial credit."),
    ),
}
TIMING = "within about 25 seconds."


def plain(line):
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
    return text.replace("**", "").replace("`", "")


def measure(lines):
    for name, (numbers, short, additions) in CASES.items():
        source = " ".join(plain(lines[i - 1]) for i in numbers)
        # A cut at a clause boundary may replace a comma with a period.
        for part in (short, *additions):
            if source.count(part.removesuffix(".")) != 1:
                raise ValueError(f"{name} missing or ambiguous extract: {part}")
        if name == "w027" and "Both receivers noticed the gap " + TIMING not in source:
            raise ValueError("Missing timing control")
        yield name, len(short.split()), [len(p.split()) for p in additions], len(source.split())


def run():
    lines = subprocess.check_output(
        ["git", "show", f"{PIN}:{RECORD}"], cwd=ROOT
    ).decode("utf-8").splitlines()
    print("report   short   added by clause   restored   source paragraphs")
    before = after = total = 0
    for name, short, costs, full in measure(lines):
        restored = short + sum(costs)
        print(f"{name:8} {short:5}   {str(costs):17} {restored:8} {full:8}")
        before += short
        after += restored
        total += full
    print("Total short, added, restored, source:", before, after - before, after, total)
    print("Optional timing detail:", len(TIMING.split()))


if __name__ == "__main__":
    run()
