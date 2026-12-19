"""Regenerate the optional aids with the post-refresh writer's unedited record."""
from pathlib import Path
import json
from forward import run

if __name__=="__main__":
    state=json.loads(Path("revised/record/project.json").read_text())
    for at in ["revised","transfer/Pine"]:
        view=run(Path(at),state)
        print(at,len(view["facts"]),[(row["id"],row["kind"],row["stale"]) for row in view["rows"]])
        (Path(at)/"reading.json").write_text(json.dumps(view,indent=2,ensure_ascii=False)+"\n")
    path=Path("transfer/Lake")
    (path/"release.md").write_text((path/"operator/docs/src/release_notes/v1.29.md").read_text())
