"""Check one local Simplex checkpoint and propose one next action. Read only."""
import argparse
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
REPLAY = "experiments/alignment/replay.py"


def capture(*args):
    # Let Python receive the writer's actual bytes, even in a text-mode shell.
    return subprocess.check_output([sys.executable, "-B", *args], cwd=ROOT)


def compare(output, reference):
    output.decode("utf-8")  # Require valid UTF-8 and LF from the writer.
    expected = reference.read_bytes().replace(b"\r\n", b"\n")
    if output != expected:
        raise ValueError(f"Output differs from {reference.name}. Inspect before updating it.")


def checkpoint(notes=None):
    for suite in [("discover", "-s", "experiments/catalog"),
                  ("discover", "-s", "experiments/alignment"), ("test_loop",)]:
        subprocess.run([sys.executable, "-B", "-m", "unittest", *suite],
                       cwd=ROOT, check=True)
    compare(capture("experiments/catalog/check.py"), ROOT / "experiments/catalog/results.md")
    compare(capture(REPLAY, "--diff"), ROOT / "experiments/alignment/proposed.patch")
    print("Catalog report and README patch match the saved outputs.")
    extra = ["--notes", notes.resolve()] if notes else []
    return json.loads(capture(REPLAY, *extra).decode("utf-8"))


def next_action(report, plan):
    reviews = []
    for row in report["passages"]:
        if row["state"] in ("review", "locate"):
            reason = row["reason"]
            if row.get("challenges"):
                reason = ", ".join(f"{new} challenges {old}"
                                   for new, old in sorted(row["challenges"].items()))
            reviews.append(f'- {row["claim"]} ({reason})')
    if reviews:
        return "Reassess the affected passages before using them.\n" + "\n".join(reviews)
    if report["untriaged"]:
        return "Investigate pending receipts " + ", ".join(report["untriaged"])
    if not plan.strip():
        raise ValueError("No next action recorded in NEXT.md.")
    return plan.strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notes", type=Path, help="try additional README receipts for this run")
    args = parser.parse_args()
    try:
        report = checkpoint(args.notes)
        if report["untriaged"]:
            print("Pending receipts:", ", ".join(report["untriaged"]))
        action = next_action(report, (ROOT / "NEXT.md").read_text(encoding="utf-8"))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"Paused. Check the failure before continuing.\n{exc}", file=sys.stderr)
        return 1
    print(f"\n{action}\n\nPaused. Go ahead with this one turn?")
    return 0


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.exit(main())
