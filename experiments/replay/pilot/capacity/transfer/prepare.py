"""Give each worker the same ordinary workspace with assigned earlier materials."""
from pathlib import Path
import csv
import json
import shutil
import sys

HERE = Path(__file__).resolve().parent


def prepare(sources, output, clone=shutil.copy2):
    for row in csv.DictReader((HERE / "assignment.tsv").read_text().splitlines(), delimiter="\t"):
        arm, name = row["arm"], row["id"]
        dst = output / name
        (dst / "operations").mkdir(parents=True)
        (dst / "deployment").mkdir()
        for label, files in [("", ["ticket.md", "plan.csv"]), ("operations", ["runbook.md"]),
                             ("deployment", ["templates.csv", "change.md"])]:
            for filename in files:
                shutil.copyfile(HERE / filename, dst / label / filename)
        shutil.copyfile(HERE / "guide.md", dst / "README.md")
        if arm != "R":
            shutil.copytree(sources / "old-notes", dst / "operations/2024-inventory")
            if arm == "V":
                shutil.copyfile(sources / "comparison.json", dst / "operations/2024-inventory/review.json")
        supplied = sum(f.stat().st_size for f in dst.rglob("*") if f.is_file())
        print(name, supplied, flush=True)
        for folder, cut in [("current","2025-07-01"), ("baseline","2024-08-01")]:
            for repo in json.loads((sources / (cut + ".json")).read_text()):
                path = repo.split("/")[-1]
                shutil.copytree(sources / cut / path, dst / folder / path, copy_function=clone)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))
