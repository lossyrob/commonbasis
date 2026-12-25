"""Verify one of the six optional Playwright reports without executing its contents."""
import base64
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile


def read(blob, name):
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        if archive.getinfo(name).file_size > 10_000_000:
            raise ValueError(name)
        return archive.read(name)


def git_id(blob):
    return hashlib.sha1(b"blob %d\0" % len(blob) + blob).hexdigest()


def observe(blob):
    html = read(blob, "index.html")
    payload = re.search(rb'data:application/zip;base64,([A-Za-z0-9+/=]{50,})', html)
    if not payload:
        raise ValueError("missing Playwright report")
    inner = base64.b64decode(payload[1], validate=True)
    summary = json.loads(read(inner, "report.json"))
    ci = summary["metadata"]["ci"]
    cases = []
    for entry in summary["files"]:
        if entry["fileName"] not in ("test/mobile.spec.ts", "test/settings.spec.ts"):
            continue
        detail = json.loads(read(inner, entry["fileId"] + ".json"))
        for test in detail["tests"]:
            attempts = []
            for result in test["results"]:
                checks = {}
                for step in result["steps"]:
                    match = re.search(r"toHaveScreenshot\(([\w-]+)\.png\)", step["title"])
                    if not match:
                        continue
                    name = match[1]
                    if name in checks:
                        raise ValueError("unexpected repeated step")
                    checks[name] = "failed" if step.get("error") else "passed"
                if not checks:
                    continue
                pixels = {}
                for error in result["errors"]:
                    message = error["message"]
                    match = re.search(r"(\d+) pixels [^\n]+\s+Snapshot: ([\w-]+)\.png", message)
                    if match:
                        pixels[match[2]] = int(match[1])
                images = {a["name"]: git_id(read(blob, a["path"]))
                          for a in result["attachments"]
                          if a["name"].endswith(("-expected.png", "-actual.png"))}
                attempts.append(dict(start=result["startTime"], retry=result["retry"],
                                     status=result["status"], checks=checks,
                                     differences=pixels, images=images))
            if attempts:
                cases.append(dict(spec=entry["fileName"], browser=test["projectName"],
                                  title=test["title"], attempts=attempts))
    return dict(run=ci["buildHref"], tested=ci["commitHash"], totals=summary["stats"],
                cases=cases)


def verify(path, records):
    if path.stat().st_size > 10_000_000:
        raise ValueError("archive length")
    blob = path.read_bytes()
    digest = "sha256:" + hashlib.sha256(blob).hexdigest()
    record, = (r for r in records if r["archive"]["digest"] == digest)
    if observe(blob) != record["observed"]:
        raise ValueError("different report")
    return record["observed"]["run"]


if __name__ == "__main__":
    records = json.loads(Path(__file__).with_name("reports.json").read_bytes())
    if len(sys.argv) == 1:
        raise SystemExit("provide original zip file(s)")
    for filename in sys.argv[1:]:
        print(verify(Path(filename), records), "matched")
