"""Finite thought experiment. Run with Python 3.9+ and no external packages."""
import ast
import itertools
import json
from pathlib import Path


def formula(text, atoms):
    """Parse a Boolean formula without executing input as code."""
    def visit(node):
        if isinstance(node, ast.Name) and node.id in atoms:
            return node.id
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return (ast.Not, visit(node.operand))
        if isinstance(node, ast.BoolOp):
            return (type(node.op), *(visit(child) for child in node.values))
        raise ValueError(f"Unknown name or syntax in {text!r}")
    return visit(ast.parse(text, mode="eval").body)


def holds(tree, world):
    if isinstance(tree, str):
        return world[tree]
    op, *args = tree
    if op == ast.Not:
        return not holds(args[0], world)
    combine = all if op == ast.And else any
    return combine(holds(arg, world) for arg in args)


def names(tree):
    if isinstance(tree, str):
        return {tree}
    return set().union(*(names(arg) for arg in tree[1:]))


def status(worlds, goal):
    possible = {holds(goal, w) for w in worlds}
    return {frozenset(): "conflict", frozenset({True}): "entailed",
            frozenset({False}): "ruled out", frozenset({True, False}): "open"}[frozenset(possible)]


def check(model, case):
    mode = case["mode"]
    allowed = {"design": {"assumption", "promise"}, "evidence": {"observation"}}[mode]
    allowed.add("definition")
    goal = formula(model["goals"][case["goal"]], model["atoms"])
    target = model["scopes"][case["at"]] if mode == "evidence" else None
    accepted, skipped = {}, {}
    for key in case["use"]:
        record = model["records"][key]
        if record["kind"] not in allowed:
            raise ValueError(f"{key} cannot serve as a premise in {mode} mode")
        if not record["source"].strip():
            raise ValueError(f"{key} has no provenance")
        if record["kind"] == "observation":
            seen = record["scope"]
            if not target or not seen:
                raise ValueError("Missing scope")
            diff = [f"{k} = {seen.get(k, '?')} vs {target.get(k, '?')}"
                    for k in sorted(set(seen) | set(target))
                    if k not in seen or k not in target or seen[k] != target[k]]
            if diff:
                skipped[key] = ", ".join(diff)
                continue
        accepted[key] = formula(record["expr"], model["atoms"])
    questions = {k: formula(model["questions"][k]["expr"], model["atoms"])
                 for k in case.get("ask", [])}
    symbols = sorted(names(goal).union(*(names(t) for t in [*accepted.values(), *questions.values()])))
    if len(symbols) > 14:
        raise ValueError("This demonstration is limited to 14 Boolean variables per query")
    worlds = []
    for values in itertools.product((False, True), repeat=len(symbols)):
        w = dict(zip(symbols, values))
        if all(holds(t, w) for t in accepted.values()):
            worlds.append(w)
    # Use a near miss where possible. A witness pair is not a unique explanation.
    samples = {}
    for w in worlds:
        outcome = holds(goal, w)
        if outcome not in samples or sum(w.values()) > sum(samples[outcome].values()):
            samples[outcome] = w
    branches = {}
    for key, question in questions.items():
        if not worlds:
            branches[key] = "Resolve the premise conflict first."
        elif len({holds(question, w) for w in worlds}) < 2:
            branches[key] = "No split among the remaining possibilities."
        else:
            outcomes = [status([w for w in worlds if holds(question, w) == v], goal)
                        for v in (True, False)]
            branches[key] = f"Yes → {outcomes[0]}. No → {outcomes[1]}."
    return dict(status=status(worlds, goal), used=list(accepted), skipped=skipped,
                samples=samples, questions=branches)


def report(model):
    yield "# Catalog decision experiment"
    yield model["fixture"]
    yield ("Each question stands alone. **Entailed** means every compatible assignment "
           "satisfies the goal. **Ruled out** means none do. **Open** means examples of "
           "both survive. **Conflict** means the premises themselves cannot coexist. "
           "Examples are logical possibilities, never additional observations.")
    for case in model["checks"]:
        r = check(model, case)
        yield "## " + case["title"]
        flavor = "Design" if case["mode"] == "design" else "Evidence at " + case["at"]
        yield f"{flavor} · **{r['status']}** · Goal `{model['goals'][case['goal']]}`"
        used = ", ".join(f"`{k}`" for k in r["used"])
        yield "Premises used — " + (used or "none")
        for k, v in r["skipped"].items():
            yield f"Excluded `{k}` — {v}."
        for value, w in r["samples"].items():
            details = ", ".join(f"{k}={'yes' if v else 'no'}" for k, v in w.items())
            yield f"{'Passing example' if value else 'Counterexample'} — `{details}`"
        for k, result in r["questions"].items():
            yield model["questions"][k]["action"] + " " + result


def load():
    return json.loads(Path(__file__).with_name("catalog.json").read_text(encoding="utf-8"))


def print_report(text, *, end="\n"):
    """Use UTF-8 for files and pipes, preserving the terminal's own encoding."""
    import sys

    if sys.stdout.isatty():
        print(text, end=end)
    else:
        sys.stdout.buffer.write((text + end).encode("utf-8"))


if __name__ == "__main__":
    print_report("\n\n".join(report(load())))
