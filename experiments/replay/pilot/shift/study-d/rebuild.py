"""Reconstruct archived submissions for inspection. This does not run their code."""
import argparse
import json
from pathlib import Path
import prepare


def rebuild(environments, destination):
    here = Path(__file__).resolve().parent.parent
    records = [json.loads(row) for row in (here / "submissions.jsonl").read_text().splitlines()]
    if destination.exists():
        raise ValueError("Use a fresh destination")
    for later in (False, True):
        prepare.prepare(here / "product", environments, destination,
                        destination / "Cypress" if later else None)
        for record in records:
            if ("deployment" in record) != later:
                continue
            if not record["id"].isalpha():
                raise ValueError("Expected a plain trial ID")
            folder = destination / record["id"]
            for filename, content in record["writes"].items():
                if filename not in {"routing_digest/board.py", "routing_digest/run_info.py",
                                    "tests/test_digest.py", "requirements.txt"}:
                    raise ValueError(filename)
                (folder / filename).write_text(content, encoding="utf-8")
            (folder / "handoff.md").write_text(record["handoff"], encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("environments", type=Path)
    parser.add_argument("destination", type=Path)
    options = parser.parse_args()
    rebuild(options.environments, options.destination)
