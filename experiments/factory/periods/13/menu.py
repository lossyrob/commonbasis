"""Re-extract three Notebook tests from the existing release receipt's optional ZIP."""
import base64
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile


HERE = Path(__file__).parent
RECEIPT = HERE.parents[2] / "replay" / "drives" / "release.json"
HELPER = "node_modules/@jupyterlab/galata/src/helpers/menu.ts"
SPEC = "test/notebook.spec.ts"


def read(blob, name):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        if z.getinfo(name).file_size > 10_000_000:
            raise ValueError(name)
        return z.read(name)


def observe(path):
    receipt = json.loads(RECEIPT.read_bytes())
    if path.stat().st_size != receipt["archive"]["size_in_bytes"]:
        raise ValueError("archive size")
    blob = path.read_bytes()
    if "sha256:" + hashlib.sha256(blob).hexdigest() != receipt["archive"]["digest"]:
        raise ValueError("archive digest")
    payload = re.search(rb'data:application/zip;base64,([A-Za-z0-9+/=]{50,})',
                        read(blob, "index.html"))
    if payload is None:
        raise ValueError("report payload")
    inner = base64.b64decode(payload[1], validate=True)
    summary = json.loads(read(inner, "report.json"))
    if summary["metadata"]["ci"] != receipt["run"]:
        raise ValueError("unexpected revision")
    file, = (e for e in summary["files"] if e["fileName"] == SPEC)
    suite = json.loads(read(inner, file["fileId"] + ".json"))
    selected = []
    for test in suite["tests"]:
        line = test["location"]["line"]
        if line not in (261, 281, 304):
            continue
        for result in test["results"]:
            steps = []
            for step in result["steps"]:
                loc = step.get("location", {})
                title = step["title"]
                if loc.get("file") == HELPER:
                    steps.append(["helper", loc["line"], title])
                elif title.startswith(("Press ", "Expect ")):
                    steps.append([loc.get("file"), loc.get("line"), title])
            selected.append(dict(line=line, case=test["title"], browser=test["projectName"],
                                 status=result["status"], retry=result["retry"], steps=steps))
    return {"run": receipt["run"]["buildHref"], "commit": receipt["run"]["commitHash"],
            "tests": selected}


if __name__ == "__main__":
    if observe(Path(sys.argv[1])) != json.loads((HERE / "menu.json").read_bytes()):
        raise SystemExit("release observations differ")
    print("Release observations match")
