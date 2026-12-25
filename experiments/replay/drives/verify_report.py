"""Compare the optional historical Playwright archive with the recorded observations."""
import base64
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(archive, filename):
    with zipfile.ZipFile(io.BytesIO(archive)) as zf:
        check(zf.getinfo(filename).file_size <= 10000000, filename)
        return zf.read(filename)


def extract(data, receipt):
    check(hashlib.sha256(data).hexdigest() == receipt["archive"]["digest"][7:], "digest")
    html = read(data, "index.html")
    payload = re.search(rb'data:application/zip;base64,([A-Za-z0-9+/=]{50,})', html)
    check(payload, "report payload")
    inner = base64.b64decode(payload[1], validate=True)
    summary = json.loads(read(inner, "report.json"))
    check(summary["metadata"]["ci"] == receipt["run"], "CI")
    check(summary["stats"] == receipt["stats"], "summary")
    entry, = (f for f in summary["files"] if f["fileName"] == receipt["spec"])
    file = json.loads(read(inner, entry["fileId"] + ".json"))
    rows = []
    for test in file["tests"]:
        attempts = []
        for run in test["results"]:
            attempt = {k: run[k] for k in ["status", "startTime", "retry"]}
            attempt["path_equalities"] = [
                step["location"]["line"] for step in run["steps"]
                if step["title"] == 'Expect "toEqual"'
                and step.get("location", {}).get("file") == receipt["spec"]
            ]
            attempts.append(attempt)
        rows.append(dict(id=test["testId"], case=test["title"], browser=test["projectName"],
                         line=test["location"]["line"], outcome=test["outcome"], attempts=attempts))
    check(rows == receipt["tests"], "results")
    return len(rows)


if __name__ == "__main__":
    file = "release.json" if sys.argv[2:] == ["--release"] else "receipt.json"
    saved = json.loads(Path(__file__).with_name(file).read_bytes())
    path = Path(sys.argv[1])
    check(path.stat().st_size == saved["archive"]["size_in_bytes"], "size")
    print(extract(path.read_bytes(), saved), "test results matched")
