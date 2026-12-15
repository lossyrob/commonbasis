"""Read scoped observations and derive advisory work. Never accept changed evidence."""
from hashlib import sha256
import json
from pathlib import Path
import re


def fingerprint(root, source):
    """Hash a whole local text file or one uniquely named Markdown section."""
    name, _, anchor = source.partition("#")
    path = (root / name).resolve()
    if (not name or Path(name).is_absolute() or root.resolve() not in path.parents
            or name in ("NEXT.md", "simplex.html", "project.json", "work.json")):
        raise ValueError(f"Invalid project source {source}")
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8")
    if anchor:
        if not name.endswith(".md") or not re.fullmatch("[a-z0-9-]+", anchor):
            raise ValueError(f"Use a plain Markdown heading in {source}")
        headings = list(re.finditer(r"^(#{1,6}) +(.+)$", text, re.M))
        matches = [h for h in headings if re.sub(r"[^\w -]", "", h[2].lower()).strip().replace(" ", "-") == anchor]
        if len(matches) != 1:
            return None
        start = matches[0]
        stop = next((h.start() for h in headings if h.start() > start.start()
                     and len(h[1]) <= len(start[1])), len(text))
        text = text[start.start():stop].rstrip()
    return sha256(text.encode()).hexdigest()


def require(entry, *keys):
    for key in keys:
        if not isinstance(entry.get(key), str) or not entry[key].strip():
            raise ValueError(f"Expected project text for {key}")


def observations(root, state):
    facts = {}
    for key, fact in state["facts"].items():
        require(fact, "source", "observed", "sha256")
        if not re.fullmatch("[0-9a-f]{64}", fact["sha256"]):
            raise ValueError(f"Invalid reviewed digest for {key}")
        actual = fingerprint(root, fact["source"])
        status = "missing or ambiguous" if actual is None else (
            "unchanged" if actual == fact["sha256"] else "changed")
        facts[key] = dict(fact, actual=actual, status=status)
    return facts


def load(root):
    return json.loads((root / "project.json").read_text(encoding="utf-8"))


def derive(state, facts, items, reviews):
    """Keep human readings separate from content checks and task outcomes."""
    require(state, "milestone", "update", "record")
    if not state["commitments"] or state["record"] not in facts:
        raise ValueError("Missing commitments or progress record")
    rows, covered, used = [], set(), set()
    for key, entry in state["commitments"].items():
        require(entry, "goal", "intent", "assessment", "reopen")
        if "step" in entry:
            require(entry, "step", "gap")
        if "gap" in entry:
            require(entry, "gap", "step")
        refs = [entry["intent"], *entry["basis"]]
        tasks = entry.get("work", [])
        for ids, available in [(refs, facts), (tasks, items)]:
            if len(set(ids)) != len(ids) or set(ids) - available.keys():
                raise ValueError(f"Unknown or repeated reference in {key}")
        used.update(refs)
        covered.update(tasks)
        stale = [f for f in refs if facts[f]["status"] != "unchanged"]
        if stale:
            reason = ", ".join(f'{facts[f]["source"]} ({facts[f]["status"]})' for f in stale)
            action = "Recheck the affected conclusion against " + reason + "."
            kind = "Review source"
        elif not entry["basis"]:
            kind, action = "Missing evidence", "Find evidence for this commitment before relying on it."
        elif entry.get("gap"):
            kind, action = "Open question", entry["step"]
        else:
            kind, action = "Monitor", ""
        rows.append(dict(entry, id=key, refs=refs, stale=stale, kind=kind, action=action))

    unused = set(facts) - used
    if unused:
        raise ValueError(f"Unconnected observations: {sorted(unused)}")
    outstanding = [k for k, t in items.items() if not t.get("evidence")]
    if set(outstanding) - covered:
        raise ValueError(f"Connect outstanding work to a commitment: {sorted(set(outstanding) - covered)}")
    # Reconsider existing advice before relying on it. Preserve unaffected alternatives.
    actions = [row for row in rows if row["action"]]
    actions.sort(key=lambda row: row["kind"] == "Open question")
    return dict(milestone=state["milestone"], update=state["update"], record=state["record"],
                facts=facts, rows=rows, order=[row["id"] for row in actions],
                reviews=reviews, outstanding=outstanding)


def compare(root, prior, current, old_items, items):
    """Check the working files against both accounts, even if the new one drops a source."""
    old = derive(prior, observations(root, prior), old_items, [])
    new = derive(current, observations(root, current), items, [])
    lines = []
    if prior["milestone"] != current["milestone"]:
        lines.append("The milestone changed. Check the delegated outcome.")
    before, after = prior["commitments"], current["commitments"]
    for row in old["rows"]:
        key = row["id"]
        changes = []
        if key not in after:
            changes.append("commitment removed")
        elif before[key] != after[key]:
            changes.append("commitment edited")
        for ref in row["refs"]:
            fact = old["facts"][ref]
            reasons = []
            if ref in row["stale"]:
                reasons.append(fact["status"] + " since reviewed")
            if ref not in current["facts"]:
                reasons.append("record removed")
            elif prior["facts"][ref] != current["facts"][ref]:
                reasons.append("record edited")
            if reasons:
                changes.append(f'{fact["source"]} ({", ".join(reasons)})')
        for task in row.get("work", []):
            if old_items[task] != items.get(task):
                changes.append(f"task {task} changed or removed")
        reason = " · ".join(changes) if changes else "no direct change found"
        lines.append(f'- {row["goal"]} — {reason}')
    for row in new["rows"]:
        if row["id"] not in before:
            lines.append(f'- {row["goal"]} — new commitment')
        if row["kind"] in ("Review source", "Missing evidence"):
            lines.append(f'- Current check for {row["goal"]} — {row["action"]}')
    return lines


def render(plan, items, *, brief=False):
    """The tracked handoff keeps the decisions. Expand source lists on demand."""
    facts = plan["facts"]
    record = facts[plan["record"]]
    lines = ["# " + plan["milestone"], "", "## What changed", "",
             plan["update"] if record["status"] == "unchanged" else "Recheck the previous progress record.",
             "", f'[Evidence and limits]({record["source"]}) · [How to resume](AGENTS.md#one-local-turn)', "",
             "## What deserves attention", ""]
    if plan["reviews"]:
        lines.extend(["Check incoming README evidence before relying on the plan.", "", *plan["reviews"], "",
                      "The suggestions below are conditional on that review.", ""])
    by_id = {r["id"]: r for r in plan["rows"]}
    for key in plan["order"]:
        row = by_id[key]
        lines.append(f'- **{row["goal"]}** {row["action"]}')
        if row["kind"] == "Open question":
            lines.append("  " + row["gap"])
    if not plan["order"]:
        lines.append("No additional action follows from the tracked commitments.")
    lines.extend(["", "Recommendations grant no authority. By default Rob reviews and merges PRs.", "",
                  "## What supports the plan", ""])
    if brief:
        lines.extend(["See the [project record](project.json) or run `python3 -B loop.py --plan` "
                      "for the observations and links behind each assessment.", ""])
    for row in plan["rows"]:
        lines.append(f'### {row["goal"]}')
        lines.append("")
        if row["kind"] in ("Review source", "Missing evidence"):
            lines.append("Previous assessment withheld until the evidence is reviewed.")
        else:
            lines.append(row["assessment"])
        lines.extend(["", "Revisit when " + row["reopen"], ""])
        refs = row["stale"] if brief else row["refs"]
        for ref in refs:
            fact = facts[ref]
            label = "Intent" if ref == row["intent"] else "Evidence"
            if ref in row["stale"]:
                label += " · " + fact["status"]
            lines.append(f'- [{label}]({fact["source"]}) · {fact["observed"]}')
        if refs:
            lines.append("")
    if plan["outstanding"]:
        lines.extend(["## Existing work", ""])
    for key in plan["outstanding"]:
        t = items[key]
        needs = [d for d in t.get("after", []) if not items[d].get("evidence")]
        state = t.get("wait") or ("Depends on " + ", ".join(needs) if needs else "Available within authority.")
        lines.append(f'- [{t["title"]}]({t["source"]}) · {state}')
    return "\n".join(lines).rstrip() + "\n"
