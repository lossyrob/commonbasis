"""Challenge the rehearsal by withholding one normally identical peer output."""
from pathlib import Path
import runpy
import tempfile
from unittest.mock import patch

import cutover
from package import prepare


def omit_volume(folder, stage, question):
    prepare(folder, stage, question)
    path = folder / "candidate/routing_digest/__main__.py"
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    reduced = [line for line in lines if 'write_json(args.output / "volume.json"' not in line]
    if len(reduced) != len(lines) - 1:
        raise ValueError("Expected exactly one volume write")
    path.write_text("".join(reduced), encoding="utf-8")


if __name__ == "__main__":
    grade = runpy.run_path(str(cutover.ROOT / "product/grader/check.py"))
    with tempfile.TemporaryDirectory() as scratch, patch.object(cutover, "prepare", omit_volume):
        try:
            list(cutover.check(Path(scratch), "live", grade["CASES"][:1], grade["LANES"]))
        except FileNotFoundError as failure:
            if Path(failure.filename).name != "volume.json":
                raise
            print("The candidate's missing volume file was detected.")
        else:
            raise SystemExit("A previous output could hide a missing delivery")
