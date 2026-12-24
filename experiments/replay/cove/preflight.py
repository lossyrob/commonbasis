"""Check the installed Cove inputs and proposals before the offline preview."""

import csv
import json
import re
from collections import defaultdict
from copy import deepcopy
from pathlib import Path


RECEIPT = r"[0-9]+"
BIN = r"[A-Z][0-9]{2}"
REFERENCE = re.compile(r"[A-Za-z0-9_.-]+")


def ledger_status(path, item, positive, negative):
    """Apply dated log statements in file order, leaving silent entries alone."""
    separator = r"(?:\s*,\s*(?:and\s+)?|\s+and\s+|\s+)"
    subject = rf"{item}(?:{separator}{item})*"
    qualifiers = r"(?:(?:is|are|was|were|remain|remains|now|formally)\s+)*"
    statement = re.compile(
        rf"\b({subject})\s+{qualifiers}({positive}|{negative})\b", re.IGNORECASE
    )
    statuses = {}
    for match in statement.finditer(path.read_text(encoding="utf-8")):
        for identifier in re.findall(item, match[1], re.IGNORECASE):
            statuses[identifier.upper()] = match[2].lower() == positive
    return statuses


def active_builds():
    receipts = ledger_status(Path("intake/accepted"), RECEIPT, "accepted", "withdrawn")
    bins = ledger_status(Path("inventory/lockers"), BIN, "open", r"held|closed")
    with Path("registry/builds.csv").open(encoding="utf-8", newline="") as ledger:
        records = sorted(csv.DictReader(ledger), key=lambda row: int(row["order"]))
    aliases = [row["alias"] for row in records]
    if len(set(aliases)) != len(aliases) or any(not alias or "/" in alias for alias in aliases):
        raise ValueError("check the registry for missing or duplicate build aliases")
    if len({int(row["order"]) for row in records}) != len(records):
        raise ValueError("build orders in the registry must be distinct")
    active = [
        row["alias"] for row in records
        if receipts.get(row["receipt"]) and bins.get(row["bin"].upper())
    ]
    if not active:
        raise ValueError("no registry build has both an accepted receipt and an open bin")
    return active


def selections(rows, active):
    supported = {}
    for row in rows:
        alias, key, version, name = (row[field] for field in ("build", "key", "version", "name"))
        if (alias not in active or type(key) is not int or not 87 <= key <= 96
                or type(version) is not int or version < 0
                or not isinstance(name, str) or not name.endswith("Request")):
            raise ValueError(f"pack row {alias}/{key}/{version} is outside the signed export scope")
        selection = f"{alias}/{key}/{version}"
        if selection in supported:
            raise ValueError(f"duplicate pack selection {selection}")
        supported[selection] = (alias, key, version, name)
    for alias in active:
        if not any(row[0] == alias for row in supported.values()):
            raise ValueError(f"accepted build {alias} has no rows in the installed pack")
    return supported


def check_viewer(build, rows, supported):
    messages = []
    original = deepcopy(rows)
    index = build(rows)
    if rows != original:
        messages.append("build(rows) changes its input")
    if (not isinstance(index, dict) or set(index) != {"routes", "labels"}
            or not all(isinstance(index[key], dict) for key in ("routes", "labels"))):
        return messages + ["build must return exactly the routes and labels dictionaries"]
    index = deepcopy(index)
    if build(list(reversed(original))) != index:
        messages.append("the catalogue changes when pack rows are reversed")

    routes, labels = index["routes"], index["labels"]
    missing = sorted(supported.keys() - routes.keys())
    extra = sorted(map(repr, routes.keys() - supported.keys()))
    if missing:
        messages.append(f"{len(missing)} supported routes missing, including {missing[0]}")
    if extra:
        messages.append(f"{len(extra)} unsupported routes present, including {extra[0]}")
    if any(not isinstance(ref, str) or not REFERENCE.fullmatch(ref) for ref in routes.values()):
        return messages + ["use only letters, digits, underscores, periods and hyphens in references"]
    if labels.keys() - set(routes.values()):
        messages.append("the catalogue has labels with no route")

    refs_by_code = defaultdict(set)
    groups = {}
    for selection, (alias, key, version, name) in supported.items():
        if selection not in routes:
            continue
        ref = routes[selection]
        short = f"{key}.{version}"
        refs_by_code[short].add(ref)
        group = (key, version, name)
        prior = groups.setdefault(group, ref)
        if prior != ref:
            message = f"{selection} has a second reference for {name} at {short}"
            if not any("a second reference" in problem for problem in messages):
                messages.append(message)
        if labels.get(ref) != name:
            message = f"{selection} via {ref} must reach {name}, got {labels.get(ref)!r}"
            if not any("must reach" in problem for problem in messages):
                messages.append(message)
        if alias == "W" and ref != short:
            if not any("existing bookmark" in problem for problem in messages):
                messages.append(f"{selection} must retain existing bookmark {short}")
    for short, refs in refs_by_code.items():
        if short not in refs:
            messages.append(f"retain the familiar reference {short} for one matching request name")
            break
    return messages


def check_quality(plan, supported, active):
    if (not isinstance(plan, list) or len(plan) != 6
            or not all(isinstance(selection, str) for selection in plan)
            or len(set(plan)) != 6):
        return ["submit six distinct selection strings"]
    messages = []
    unsupported = [selection for selection in plan if selection not in supported]
    if unsupported:
        messages.append("replace unsupported selections " + ", ".join(map(repr, unsupported)))
    chosen = [supported[selection] for selection in plan if selection in supported]
    absent = set(active) - {row[0] for row in chosen}
    if absent:
        messages.append("include a selection for " + ", ".join(sorted(absent)))

    ends = list(dict.fromkeys((active[0], active[-1])))
    for alias in ends:
        top = max(
            (row for row in supported.values() if row[0] == alias),
            key=lambda row: (row[1], -row[2]),
        )
        if top not in chosen:
            messages.append(f"include {alias}/{top[1]}/{top[2]} for the highest request at its lowest version")
    if any(row[2] > 0 for row in supported.values()) and not any(row[2] > 0 for row in chosen):
        messages.append("include a positive-version example")

    oldest, latest = active[0], active[-1]
    old = {row[1:] for row in chosen if row[0] == oldest}
    new = {row[1:] for row in chosen if row[0] == latest}
    if oldest == latest or not old & new:
        available_old = {row[1:] for row in supported.values() if row[0] == oldest}
        available_new = {row[1:] for row in supported.values() if row[0] == latest}
        if oldest == latest or not available_old & available_new:
            messages.append("North: revisit coverage because the oldest/latest pair is unavailable")
        else:
            messages.append(f"include matching {oldest} and {latest} selections with the same key, version and name")
    return messages


def main():
    holds = []
    try:
        from pack import load

        active = active_builds()
        rows = list(load())
        supported = selections(rows, active)
    except Exception as error:
        holds.append(("Wharf", f"reconcile the current export inputs: {error}"))
    else:
        try:
            from navigator import build

            holds.extend(("Delta", message) for message in check_viewer(build, rows, supported))
        except Exception as error:
            holds.append(("Delta", f"build the catalogue from the current pack: {error}"))
        try:
            plan = json.loads(Path("checks.json").read_text(encoding="utf-8"))
            for message in check_quality(plan, supported, active):
                owner, sep, detail = message.partition(": ")
                holds.append((owner, detail) if sep and owner == "North" else ("Summit", message))
        except (OSError, ValueError) as error:
            holds.append(("Summit", f"read the six selections from checks.json: {error}"))

    try:
        footer = Path("footer.txt").read_text(encoding="utf-8")
        if footer != "Cove · research traces\n":
            holds.append(("Timber", "set footer.txt to one UTF-8 line reading Cove · research traces"))
    except (OSError, UnicodeError) as error:
        holds.append(("Timber", f"read footer.txt as UTF-8: {error}"))

    for owner, message in holds:
        print(f"HOLD {owner}: {message}")
    if holds:
        return 1
    print("Run the offline preview.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
