"""Stage a maintenance job from an actual ticket delivery with no future evidence."""
from pathlib import Path
import sys
import csv
import json
import subprocess
import shutil
import judge

for row in csv.DictReader(Path("carry.tsv").read_text().splitlines(), delimiter="\t"):
    if row["id"] not in sys.argv[1:]:
        continue
    output=Path("carry")/row["id"]
    output.parent.mkdir(exist_ok=True)
    # Reuse an ancestry-only checkout via a platform copy-on-write copy.
    subprocess.run(["cp","-cR","jobs/Juniper",str(output)],check=True)
    for name in ["task.md","delivery.md",".calls"]:
        (output/name).unlink()
    assert not subprocess.check_output(["git","-C",output,"diff","HEAD"])
    submitted=json.loads((Path("graded")/row["from"]/"result.json").read_text())
    judge.apply(output,submitted["files"])
    shutil.copyfile("ticket.md",output/"request.md")
    task=Path("carry-task.md").read_text()
    if row["materials"]=="note":
        (output/"handoff.md").write_text(submitted["handoff"])
        task+="\nThe earlier engineer's handoff.md is available if useful.\n"
    (output/"task.md").write_text(task+"\n"+Path("instructions.md").read_text())
    print(row["id"],len(task.encode()),flush=True)
