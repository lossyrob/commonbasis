"""Read a fork's checkout and each open review separately. No writes or builds."""
import os
from pathlib import Path
import re
import subprocess

import project


def snapshots(root, state):
    """Use this fork's small tracker. A branch alone never implies an open review."""
    head, _ = project.git_reader(root, "HEAD")
    yield f"Checkout (working files on {head})", project.derive(state, project.observations(root, state), {}, [])
    lines = project.source_text(root, "product/reviews.md")
    if not lines or not lines.startswith("# Product reviews\n"):
        raise ValueError("Review queue missing or unreadable")
    seen, bases = set(), {}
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
        sha, read = project.git_reader(root, "refs/heads/" + branch)
        common = subprocess.check_output(
            ["git", "merge-base", "--all", head, sha], cwd=root,
            env=dict(os.environ, GIT_NO_LAZY_FETCH="1")).decode().splitlines()
        if len(common) != 1:
            raise ValueError(f"Expected one common ancestor for {branch}")
        base = common[0]
        if base not in bases:
            _, ancestor = project.git_reader(root, base)
            bases[base] = project.observations(root, state, read=ancestor)
        facts = project.observations(root, state, read=read)
        proposal = project.derive(state, facts, {}, [])
        # A file absent on both this branch and its base was never deleted here.
        proposal["edits"] = {k for k, fact in facts.items() if fact["actual"] != bases[base][k]["actual"]}
        yield f"Proposal only {branch} · {title} ({sha}, base {base})", proposal


def proposal_lines(plan):
    """Attribute only changes made on this branch, even within one commitment."""
    edits = plan["edits"]
    if not edits:
        yield "No tracked source edited by this proposal."
    for row in plan["rows"]:
        touched = [k for k in row["refs"] if k in edits]
        if not touched:
            continue
        yield f'Review source · {row["goal"]} — {row["condition"]}'
        for key in touched:
            fact = plan["facts"][key]
            yield f'  {fact["source"]} ({fact["status"]} vs reviewed) · Prior reading: {fact["observed"]}'
        for probe in row["probes"].values():
            if row["intent"] in edits or edits.intersection(probe["basis"]):
                yield f'Recheck · {probe["question"]} {probe["check"]}'


def report(root, state):
    parts = ["Tracked evidence only. Review heads are separate snapshots, not merged results."]
    for label, plan in snapshots(root, state):
        parts.append("\n" + label)
        if plan is None:
            continue
        if "edits" in plan:
            parts.extend(proposal_lines(plan))
            continue
        for row in plan["rows"]:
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
