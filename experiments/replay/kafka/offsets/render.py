"""Render either pre-upgrade briefing with all and only the same observations."""
import json
import sys
from pathlib import Path


def render(view):
    data = json.loads(Path(__file__).with_name("handoffs.json").read_text(encoding="utf-8"))
    facts = data["facts"]
    sections = data["views"][view]
    ids = [key for members in sections.values() for key in members]
    if sorted(ids) != sorted(facts):
        raise ValueError("Each fact should appear exactly once")
    lines = ["# " + data["title"]]
    for title, keys in sections.items():
        lines.extend(["", "## " + title, ""])
        lines.extend("- " + facts[key] for key in keys)
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.stdout.write(render(sys.argv[1]))
