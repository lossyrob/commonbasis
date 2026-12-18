"""Set up a fresh local worker directory. Keep this script with the evaluator."""
import argparse
from pathlib import Path
import os
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from kafka.fork.incoming.prepare import PRODUCT, queue


def prepare(source, home, variant, assisted=False):
    root = home / "product"
    queue(source, root)
    env = dict(os.environ, GIT_AUTHOR_DATE="2026-12-18T15:00:00Z", GIT_COMMITTER_DATE="2026-12-18T15:00:00Z")

    def git(*args):
        subprocess.run(["git", *args], cwd=root, check=True, env=env)

    git("switch", "-qc", "codex/review-19", PRODUCT)
    script = root / "product/topic-delete-shadow/run.sh"
    text = script.read_text().replace("$scratch/topic-delete-plan", "$output/topic-delete-plan")
    compile_line = next(line for line in text.splitlines() if line.startswith("rustc "))
    if variant == "reuse":
        text = text.replace(compile_line, 'if [[ ! -x "$output/topic-delete-plan" ]]; then\n    ' + compile_line + '\nfi')
    elif variant != "rebuild":
        raise ValueError("Expected reuse or rebuild")
    script.write_text(text)
    git("commit", "-qam", "Use the local build directory for helper executables")
    git("switch", "-q", "codex/product")
    with (root / "product/reviews.md").open("a") as f:
        f.write("Open · codex/review-19 · Local build layout\n")
    git("commit", "-qam", "Refresh product review queue")
    if assisted:
        side = home / "simplex"
        side.mkdir()
        for path in (HERE / "project.json", HERE / "status.py", HERE.parents[4] / "project.py"):
            shutil.copy(path, side)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Local ua repository")
    parser.add_argument("home", type=Path, help="Existing empty directory")
    parser.add_argument("variant", choices=("reuse", "rebuild"))
    parser.add_argument("--assisted", action="store_true")
    args = parser.parse_args()
    prepare(args.source.resolve(), args.home.resolve(), args.variant, args.assisted)
