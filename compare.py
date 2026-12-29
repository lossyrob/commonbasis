"""Compare two small, locally curated investigations under alternate meanings.

An observation is a single opportunity. Each rule is evaluated *within* an
opportunity. The outer question asks whether at least one opportunity qualifies.
"""
import argparse
from datetime import datetime
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate key: {key}")
        result[key] = value
    return result


def load(path):
    data = path.read_bytes()
    require(len(data) <= 1_000_000, f"split {path} into smaller investigations")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique), hashlib.sha256(data).hexdigest()


def fields(obj, required, optional=()):
    keys = required.split()
    require(isinstance(obj, dict) and set(keys) <= obj.keys() <= set(keys).union(optional),
            f"expected fields: {required} (optional: {', '.join(optional)})")


def text(value):
    require(isinstance(value, str) and value.strip(), "expected nonblank text")
    return value


def index(obj, allow_empty=False):
    require(isinstance(obj, dict) and (obj or allow_empty), "expected named entries")
    for key in obj:
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:/-]*", key), f"invalid ID: {key!r}")
    return obj


def names(obj):
    for value in index(obj).values():
        text(value)
    return obj


def compile_test(model, expression, criterion=None):
    """Resolve exact references before evaluating. No Python or SQL from the case."""
    atoms, imports = set(), set()
    budget = 512

    def resolve(expr, stack):
        nonlocal budget
        budget -= 1
        require(budget >= 0 and len(stack) <= 32, "definition expansion limit")
        if isinstance(expr, str):
            if expr == "$criterion":
                require(criterion is not None, "criterion only allowed in a use")
                return resolve("@" + criterion, stack)
            if expr.startswith("@"):
                name = expr[1:]
                require(name in model["definitions"], f"unmapped definition: {name}")
                require(name not in stack, f"circular definition: {name}")
                imports.add(name)
                return resolve(model["definitions"][name]["test"], stack + [name])
            require(expr in model["atoms"], f"unmapped atom: {expr}")
            atoms.add(expr)
            return expr
        require(isinstance(expr, dict) and len(expr) == 1, "expected one Boolean operation")
        op, children = next(iter(expr.items()))
        if op == "not":
            return (op, resolve(children, stack))
        require(op in ("all", "any") and isinstance(children, list) and children,
                "expected nonempty all/any or unary not")
        return (op, [resolve(child, stack) for child in children])

    tree = resolve(expression, [])
    return tree, sorted(atoms), sorted(imports)


def validate(model):
    fields(model, "atoms definitions meanings uses")
    names(model["atoms"])
    for rule in index(model["definitions"]).values():
        fields(rule, "author why test")
        text(rule["author"])
        text(rule["why"])
    for name in model["definitions"]:
        compile_test(model, "@" + name)
    for name in names(model["meanings"]).values():
        require(name in model["definitions"], f"unmapped meaning: {name}")
    require(len(model["meanings"]) == 2, "compare exactly two named meanings")
    for use in index(model["uses"]).values():
        fields(use, "question consumer next test")
        for key in ("question", "consumer", "next"):
            text(use[key])
        for name in model["meanings"].values():
            compile_test(model, use["test"], name)


def inventory(snapshot, atoms):
    fields(snapshot, "through scope inventory sources records", ["gaps"])
    instant = datetime.strptime(text(snapshot["through"]), "%Y-%m-%dT%H:%M:%SZ")
    text(snapshot["scope"])
    expected = names(snapshot["inventory"])
    sources = index(snapshot["sources"], allow_empty=True)
    for source in sources.values():
        text(source)
    rows = index(snapshot["records"], allow_empty=True)
    gaps = index(snapshot.get("gaps", {}), allow_empty=True)
    require(not rows.keys() & gaps.keys() and rows.keys() | gaps.keys() <= expected.keys(),
            "unexpected or multiply classified occurrence")
    for reason in gaps.values():
        text(reason)
    for key, row in rows.items():
        fields(row, "claims", ["objections", "unknown"])
        known = set()
        for ref, claims in index(row["claims"], allow_empty=True).items():
            require(ref in sources, f"{key}: missing source {ref}")
            require(isinstance(claims, list) and claims, f"{key}: empty claims")
            for literal in claims:
                atom = text(literal).removeprefix("!")
                require(atom in atoms, f"{key}: unmapped premise {literal}")
                known.add(atom)
        for field in ("objections", "unknown"):
            for atom, reason in index(row.get(field, {}), allow_empty=True).items():
                require(atom in atoms, f"{key}: unmapped {field} {atom}")
                require(field != "unknown" or atom not in known, f"{key}: known and unknown {atom}")
                text(reason)
    return instant


def holds(tree, world):
    if isinstance(tree, str):
        return world[tree]
    op, children = tree
    if op == "not":
        return not holds(children, world)
    combine = all if op == "all" else any
    return combine(holds(child, world) for child in children)


def evaluate(row, tree, atoms, budget):
    """Unknown atoms range over both values. Incompatible assignments stay visible."""
    facts = {}
    for source, claims in sorted(row["claims"].items()):
        for literal in sorted(set(claims)):
            if literal.removeprefix("!") in atoms:
                facts.setdefault(literal, []).append(source)
    conflicts = [a for a in atoms if a in facts and "!" + a in facts]
    free = [a for a in atoms if a not in facts and "!" + a not in facts]
    result = dict(premises=facts, conflicts=conflicts,
                  objections={a: s for a, s in row.get("objections", {}).items() if a in atoms},
                  unknown={a: row.get("unknown", {}).get(a, "unbound") for a in free})
    if conflicts:
        return dict(result, state="conflict")
    if len(free) > 14 or 2 ** len(free) > budget[0]:
        raise OverflowError("assignment budget exceeded")
    budget[0] -= 2 ** len(free)
    examples = {}
    world = {a: a in facts for a in atoms if a not in free}
    for values in itertools.product((False, True), repeat=len(free)):
        world.update(zip(free, values))
        answer = "yes" if holds(tree, world) else "no"
        examples.setdefault(answer, dict(world))
        if len(examples) == 2:
            break
    state = "open" if len(examples) == 2 else "entailed" if "yes" in examples else "ruled_out"
    return dict(result, state=state, examples=examples)


def reading(snapshot, rule, target, budget):
    tree, atoms, imports = rule
    rows, outside, gaps = {}, [], {}
    for key, revision in sorted(snapshot["inventory"].items()):
        if target is not None and target != revision:
            outside.append(key)
        elif key in snapshot["records"]:
            rows[key] = evaluate(snapshot["records"][key], tree, atoms, budget)
        else:
            gaps[key] = snapshot.get("gaps", {}).get(key, "missing")
    support = [k for k, row in rows.items() if row["state"] == "entailed"]
    disputed = [k for k, row in rows.items() if row["objections"]]
    states = {r["state"] for r in rows.values()}
    if "conflict" in states:
        answer = "conflict"
    elif support:
        answer = "entailed"
    elif not rows or gaps or "open" in states:
        answer = "open"
    else:
        answer = "ruled_out"
    return dict(through=snapshot["through"], scope=snapshot["scope"], target=target,
                matched=len(rows) + len(gaps),
                imports=imports, rows=rows, outside=outside, gaps=gaps,
                answer=answer, support=support, disputed=disputed,
                review=bool(disputed or gaps or "open" in states or answer in ("open", "conflict")))


def difference(left, right):
    before, after = set(left["support"]), set(right["support"])
    left_rows = {**left["rows"], **left["gaps"]}
    right_rows = {**right["rows"], **right["gaps"]}
    return dict(gained=sorted(after - before), lost=sorted(before - after),
                retained=sorted(before & after),
                changed=[k for k in sorted(left_rows.keys() | right_rows.keys())
                         if left_rows.get(k) != right_rows.get(k)])


def compare(model, before, after, use, target=None, retarget=None, limit=65536):
    validate(model)
    require(use in model["uses"], f"unknown use: {use}")
    require(inventory(before, model["atoms"]) <= inventory(after, model["atoms"]),
            "cutoffs in reverse order")
    for ref in before["sources"].keys() & after["sources"].keys():
        require(before["sources"][ref] == after["sources"][ref],
                f"{ref}: changed source needs a new ID")
    for key in before["inventory"].keys() & after["inventory"].keys():
        require(before["inventory"][key] == after["inventory"][key],
                f"{key}: occurrence changed target")
    question = model["uses"][use]
    budget = [limit]
    cells, changes = {}, {}
    for meaning, name in sorted(model["meanings"].items()):
        rule = compile_test(model, question["test"], name)
        cells[meaning] = pair = dict(before=reading(before, rule, target, budget),
                                    after=reading(after, rule, target, budget))
        changes["evidence/" + meaning] = difference(pair["before"], pair["after"])
        if retarget is not None:
            pair["retarget"] = reading(after, rule, retarget, budget)
            changes["target/" + meaning] = difference(pair["after"], pair["retarget"])
    first, second = cells.values()
    for position in first:
        changes["meaning/" + position] = difference(first[position], second[position])
    return dict(use=use, question=question["question"], consumer=question["consumer"],
                meaning_order=list(cells),
                next=question["next"], meanings=model["meanings"], readings=cells, changes=changes)


def explain(result):
    print(result["question"])
    print("Consumer:", result["consumer"])
    print("Meanings:", " -> ".join(result["meaning_order"]))
    for side in ("before", "after"):
        print(side, next(iter(result["readings"].values()))[side]["scope"])
    if result.get("challenge"):
        print("Hypothetical objection to later evidence:", *result["challenge"])
    for meaning, pair in result["readings"].items():
        print(f"\n{meaning} ({result['meanings'][meaning]})")
        for side, cell in pair.items():
            attention = " [REVIEW]" if cell["review"] else ""
            print(f"  {side} {cell['through']} target={cell['target'] or '*'}: "
                  f"{cell['answer']}{attention} ({len(cell['support'])} qualifying)")
            if not cell["matched"]:
                print("    no inventory for this target")
            for key, row in cell["rows"].items():
                premises = " ".join(row["premises"])
                print(f"    {key}: {row['state']}  {premises}")
                for field in ("conflicts", "unknown", "objections"):
                    if row[field] and (field != "unknown" or row["state"] == "open"):
                        print(f"      {field}: {row[field]}")
            if cell["gaps"]:
                print("    coverage gaps:", cell["gaps"])
            if cell["outside"]:
                print("    outside target:", len(cell["outside"]))
    print("\nChanges (conditional support in the stated scope)")
    for axis, delta in result["changes"].items():
        parts = [key + "=" + ", ".join(ids) for key, ids in delta.items() if ids and key != "changed"]
        if delta["changed"]:
            parts.append(f"{len(delta['changed'])} rows changed")
        print(f"  {axis}: {'; '.join(parts) or 'no row changes'}")
    print("Next:", result["next"])


class Once(argparse.Action):
    """Never silently replace an objection or the question it applies to."""

    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest, None) is not None:
            parser.error(f"specify {option_string} only once")
        setattr(namespace, self.dest, values)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("model", "before", "after"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--use", action=Once, type=text, required=True)
    parser.add_argument("--target", action=Once, type=text, help="limit both readings to this exact target")
    parser.add_argument("--retarget", action=Once, type=text, help="also try this target on the later inventory")
    parser.add_argument("--challenge", action=Once, nargs=3, metavar=("ID", "ATOM", "REASON"),
                        help="try a hypothetical objection on the later inventory, leaving claims in place")
    parser.add_argument("--json", action="store_true", help="include premises, assignments and input digests")
    args = parser.parse_args()
    try:
        files = {name: load(getattr(args, name)) for name in ("model", "before", "after")}
        model, before, after = (obj for obj, _ in files.values())
        if args.challenge:
            key, atom, reason = args.challenge
            validate(model)
            inventory(after, model["atoms"])
            require(key in after["records"], "challenge needs an observed occurrence")
            objections = after["records"][key].setdefault("objections", {})
            require(atom not in objections, "keep existing objection")
            objections[atom] = text(reason)
        result = compare(model, before, after, args.use, args.target, args.retarget)
        if args.challenge:
            applied = any(atom in cell["rows"].get(key, {}).get("objections", {})
                          for pair in result["readings"].values()
                          for side, cell in pair.items() if side != "before")
            require(applied, "challenge reaches no reading: check use, target and premise")
        result["challenge"] = args.challenge
        result["sha256"] = {key: digest for key, (_, digest) in files.items()}
        result["sha256"]["reader"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    except (OverflowError, RecursionError) as exc:
        parser.exit(2, f"unfinished: {exc}\n")
    except (ValueError, OSError) as exc:
        parser.exit(2, f"invalid input: {exc}\n")
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        explain(result)


if __name__ == "__main__":
    main()
