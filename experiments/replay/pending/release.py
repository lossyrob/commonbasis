"""Read four checks in the previously pinned Notebook 7.7.0 report, offline."""
import base64
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile

HERE = Path(__file__).parent
RECEIPT = HERE.parent / "drives" / "release.json"
LINES = {"test/editor.spec.ts": {36, 90, 108}, "test/terminal.spec.ts": {59}}


def member(archive, name):
    with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
        if bundle.getinfo(name).file_size > 10_000_000:
            raise ValueError(name)
        return bundle.read(name)


def observe(path):
    receipt = json.loads(RECEIPT.read_bytes())
    archive = receipt["archive"]
    if path.stat().st_size != archive["size_in_bytes"]:
        raise ValueError("archive size")
    raw = path.read_bytes()
    if "sha256:" + hashlib.sha256(raw).hexdigest() != archive["digest"]:
        raise ValueError("archive digest")
    payload = re.search(rb'data:application/zip;base64,([A-Za-z0-9+/=]+)', member(raw, "index.html"))
    if payload is None:
        raise ValueError("report payload")
    content = base64.b64decode(payload[1], validate=True)
    summary = json.loads(member(content, "report.json"))
    if summary["metadata"]["ci"] != receipt["run"]:
        raise ValueError("unexpected report")
    output = []
    for spec, lines in LINES.items():
        index, = (item for item in summary["files"] if item["fileName"] == spec)
        suite = json.loads(member(content, index["fileId"] + ".json"))
        for test in suite["tests"]:
            line = test["location"]["line"]
            if line not in lines:
                continue
            for run in test["results"]:
                steps = [[s["location"]["line"], s["title"]] for s in run["steps"]
                         if s.get("location", {}).get("file") == spec]
                output.append(dict(spec=spec, line=line, title=test["title"],
                                   browser=test["projectName"], retry=run["retry"],
                                   status=run["status"], steps=steps))
    return dict(run=receipt["run"], tests=output)


if __name__ == "__main__":
    if observe(Path(sys.argv[1])) != json.loads((HERE / "release.json").read_bytes()):
        raise SystemExit("release observations differ")
    print("Release observations match")
