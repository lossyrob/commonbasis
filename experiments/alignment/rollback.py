"""Replay one fictional handoff. No general language or ticket parser."""
import argparse
import json
from pathlib import Path
import re

SOURCE = Path(__file__).with_suffix(".md")
DEMO = SOURCE.with_suffix(".html")
START = '<script type="application/json" id="replay">'
END = '</script>'
PATHS = ("7 → 7", "8 → 8", "8 → 7")
ARRANGE = "Arrange the 8 → 7 test."
FIND = "Find and check the claimed result before repeating the test."
DONE = "No more testing needed for this check."
REVIEW = "Review the changed source before acting."


def excerpts():
    parts = re.split(r"^## (.+)$", SOURCE.read_text(encoding="utf-8"), flags=re.M)
    sections = dict(zip(parts[1::2], parts[2::2]))
    return [sections[key].strip() for key in (
        "Release note", "Ticket ED-412", "Test report",
        "Ticket comment", "Report supplement", "Release note edit")]


def snapshots(notes):
    release, ticket, report, claim, result, edit = notes
    yield release, ticket, report
    ticket += "\n\n" + claim
    yield release, ticket, report
    report += "\n\n" + result
    yield release, ticket, report
    yield release + "\n\n" + edit, ticket, report


def assess(release, ticket, report):
    """Hand-map the fixture. Rebuild every answer independently of past alerts."""
    scope = ("build 7 must reopen Harbor.note saved by build 8 "
             "with text and headings intact.")
    if scope not in " ".join(release.split()):
        raise ValueError("Review the release question before reusing the mapping")
    report = " ".join(report.split())
    ticket = " ".join(ticket.split())
    answers = {}
    for path in PATHS:
        writer, reader = path.split(" → ")
        run = "R" + writer + reader
        observation = (f"{run}. Build {writer} saved Harbor.note. Build {reader} "
                       "reopened it with text and headings intact. PASS.")
        answers[path] = run if observation in report else None
    if answers["8 → 7"]:
        action = DONE
    elif "R87." in report:
        action = REVIEW
    elif "The rollback check passed too." in ticket:
        action = FIND
    elif "The rollback run still needs to be arranged." in ticket:
        action = ARRANGE
    else:
        action = REVIEW
    return answers, action


def brief(answers, action):
    lines = [f"{sum(run is None for run in answers.values())} open"]
    for path, run in answers.items():
        status = f"Passed · {run}" if run else "Unverified"
        lines.append(f"{path} {status}")
    return "\n".join(lines + [action])


def render(notes, results):
    # Only the six source passages and their derived answers are copied into the demo.
    markup = DEMO.read_text(encoding="utf-8")
    before, rest = markup.split(START)
    _, after = rest.split(END, 1)
    data = json.dumps([notes, results], ensure_ascii=False, indent=2).replace("<", "\\u003c")
    return before + START + "\n" + data + "\n" + END + after


def size(texts):
    return sum(len(text.encode("utf-8")) for text in texts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true", help="refresh the local demo from rollback.md")
    args = parser.parse_args()
    notes = excerpts()
    stages = list(snapshots(notes))
    results = [assess(*docs) for docs in stages]
    for time, docs, result in zip(("09:00", "09:15", "09:30", "09:45"), stages, results):
        print(time, size(docs), "source bytes")
        print(brief(*result))
    repeated = sum(size(docs) for docs in stages)
    changed = size(stages[0]) + sum(
        size([new]) for prev, curr in zip(stages, stages[1:])
        for old, new in zip(prev, curr) if old != new)
    summaries = size(brief(*r) for r in results)
    print("Full reads", repeated, "bytes. Only changed documents", changed,
          "bytes. Excerpts once", size(notes), "bytes.")
    print("Four briefs", summaries, "bytes. Setup plus briefs", size(notes) + summaries,
          "bytes. With R87 read once", size(notes) + summaries + size([notes[4]]), "bytes.")
    held = None
    for index, (answers, action) in enumerate(results):
        if index == 0 or answers != results[index-1][0]:
            held = action
        if held != action:
            print("Stale action if only answers trigger updates at step", index + 1, held)
    html = render(notes, results)
    if args.build:
        DEMO.write_text(html, encoding="utf-8")
    elif DEMO.read_text(encoding="utf-8") != html:
        raise SystemExit("Demo is stale. Review the differences before rebuilding.")


if __name__ == "__main__":
    main()
