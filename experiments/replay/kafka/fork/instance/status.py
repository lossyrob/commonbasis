"""Read a fork's checkout and each open review separately. No writes or builds."""
from pathlib import Path
import re
import subprocess

import project


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root).decode("utf-8")


def snapshots(root, state):
    """Use this fork's small tracker. A branch alone never implies an open review."""
    def plan(read=None):
        return project.derive(state, project.observations(root, state, read=read), {}, [])

    head = git(root, "rev-parse", "HEAD").strip()
    yield f"Checkout (working files on {head})", plan()
    lines = project.source_text(root, "product/reviews.md")
    if not lines or not lines.startswith("# Product reviews\n"):
        raise ValueError("Review queue missing or unreadable")
    seen = set()
    for line in lines.splitlines()[1:]:
        if not line.strip():
            continue
        match = re.fullmatch(r"(Open|Withdrawn) · (codex/review-[0-9]+) · (.+)", line)
        if not match or match[2] in seen:
            raise ValueError(f"Unrecognized or repeated review: {line}")
        status, branch, title = match.groups()
        seen.add(branch)
        if status == "Withdrawn":
            yield f"Withdrawn {branch} · {title}", None
            continue
        sha = git(root, "rev-parse", "--verify", f"refs/heads/{branch}^{{commit}}").strip()

        def read(name):
            if not git(root, "--literal-pathspecs", "ls-tree", sha, "--", name):
                return None
            return git(root, "cat-file", "blob", f"{sha}:{name}")

        yield f"Proposal only {branch} · {title} ({sha})", plan(read)


def report(root, state):
    parts = ["Tracked evidence only. Review heads are separate snapshots, not merged results."]
    for index, (label, plan) in enumerate(snapshots(root, state)):
        parts.append("\n" + label)
        if plan is None:
            continue
        for row in plan["rows"]:
            if index and not row["stale"]:
                continue
            parts.append(f'{row["kind"]} · {row["goal"]} — {row["condition"]}')
            if row["action"]:
                parts.append(row["action"])
            for probe in row["probes"].values():
                parts.append(f'{probe["status"]} · {probe["question"]} {probe["check"]}')
            for key in row["refs"]:
                fact = plan["facts"][key]
                parts.append(f'  {fact["source"]} ({fact["status"]}) · Prior reading: {fact["observed"]}')
        if not plan["order"]:
            parts.append("No tracked follow-up triggered.")
    return "\n".join(parts)


if __name__ == "__main__":
    try:
        print(report(Path.cwd(), project.load(Path(__file__).resolve().parent)))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Cannot assess tracked changes: {error}")
