"""Score the archived projections without a CLI or a project."""
import json
from pathlib import Path


def records():
    path = Path(__file__).with_name("observations.jsonl")
    for line in path.read_text(encoding="utf-8").splitlines():
        yield json.loads(line)


def score(row, cut, method):
    """A path, a distinct active decision, and an urgent check are different units."""
    if method == "groups":
        slots = [item["targets"] if "proof" in item else [item["ticket"]]
                 for item in row["cuts"][cut]["groups"]]
    elif method in ("open", "recent"):
        slots = [[key] for key in row[method]]
    else:
        raise ValueError("unknown policy")
    states = row["state"]
    # Independent fixture labels. West cites the disputed checks only in prose.
    # Restoration becomes a concern only at the second pin.
    due = {key for key in states if key.startswith("s")} | {"west", "permit"}
    if cut == 1:
        due.add("restore")
    active = []
    closed = set()
    permit_group = None
    prefixes = []
    references = 0
    for number, slot in enumerate(slots, 1):
        for key in slot:
            references += 1
            if states[key] == "verified":
                closed.add(key)
            elif key not in active:
                active.append(key)
                if key == "permit":
                    permit_group = number
        if number <= 3:
            prefixes.append({
                "references": references, "distinct": len(active) + len(closed),
                "closed": len(closed), "open": len(active), "due": len(due.intersection(active)),
                "queued": sum(states[k] == "queued" for k in active),
                "urgent": "permit" in active, "unlinked": "west" in active,
            })
    return {"prefixes": prefixes, "total_due": len(due), "missed": sorted(due.difference(active)),
            "urgent_slot": permit_group,
            "urgent_decision": active.index("permit") + 1 if "permit" in active else None,
            "due_at_equal_budget": [len(due.intersection(active[:b])) for b in (1, 2, 3)]}


if __name__ == "__main__":
    print("case pin order references open due/total queued permit(slot,decision) missing-at-end due@equal")
    for row in records():
        for cut in (0, 1):
            for method in ("groups", "open", "recent"):
                result = score(row, cut, method)

                def counts(key):
                    return "/".join(str(x[key]) for x in result["prefixes"])

                print(row["case"], cut + 1, method, counts("references"), counts("open"),
                      counts("due") + " of " + str(result["total_due"]), counts("queued"),
                      (result["urgent_slot"], result["urgent_decision"]), result["missed"],
                      result["due_at_equal_budget"])
