"""What information reaches a reviewer of one section or the entire source?"""
from pathlib import Path
import re
import subprocess
import tempfile

from support import ROOT
from trace_handoff import BASE, NOTE, CLOCK, LEAD, amend, passage


def handoff(text):
    return passage(text, "Handoff after the file correction")


def linked(text):
    anchor, = re.findall(r"\]\(#([a-z-]+)\)", handoff(text))
    return passage(text, anchor.replace("-", " ").capitalize())


def size(text):
    return len(text.encode("utf-8"))


def main():
    original = subprocess.check_output(["git", "show", BASE + ":" + NOTE],
                                       cwd=ROOT).decode("utf-8")
    print("Starting handoff:", handoff(original))
    print("Linked passage:", linked(original))
    # Independent branches, never a sequence. A lead warrants finding the report
    # first, either clock edit leaves the original plan in force.
    variants = {
        "inside": lambda paragraph: amend(original, paragraph),
        "elsewhere": lambda paragraph: original + "\n## Later clarification\n\n" + paragraph + "\n",
    }
    units = {"Passage": linked, "Document": lambda text: text}
    reads = {label: [] for label in units}
    for location, edit in variants.items():
        for paragraph in (LEAD, CLOCK):
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "reopen.md"
                path.write_bytes(edit(paragraph).encode("utf-8"))
                current = path.read_text(encoding="utf-8")
                if current.count(paragraph) != 1 or handoff(current) != handoff(original):
                    raise ValueError("Expected one addition and the unchanged handoff")
                print("\n", location, paragraph)
                for label, select in units.items():
                    previous = select(original)
                    now = select(current)
                    if previous == now:
                        print(label, "unchanged. Reuse previous action.")
                        continue
                    additions_only = now.startswith(previous) or now.replace(
                        "\n\n" + paragraph, "", 1) == previous
                    if paragraph not in now or not additions_only:
                        raise ValueError("Review the comparison. Expected additions only.")
                    reads[label].append(size(now))
                    print(label, "review", size(now), "bytes including", size(previous),
                          "old bytes and", size(now) - size(previous), "added bytes.")
    for label, select in units.items():
        prior = size(select(original))
        reviews = reads[label]
        print(label, len(reviews), "reviews totaling", sum(reviews), "bytes.",
              len(reviews) * prior, "repeated bytes. Starting unit", prior, "bytes.")


if __name__ == "__main__":
    main()
