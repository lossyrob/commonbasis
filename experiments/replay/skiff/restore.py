"""Rehydrate the historical reading from the five input trees without storing source copies."""

import argparse
import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
SNAPSHOTS = {
    "kubernetes": "752b88759ecfcbbd9de1c30e94a7bdcde992cb17",
    "test-infra": "1430c85cfa00eafce3fc89306a50fb59ff24500c",
    "enhancements": "64765b4b02389318f2113119dd9e491479f978a0",
    "website": "b27066b9ad60391460abe9bb285a82d8b0e69770",
    "perf-tests": "e07d91dd808b039facab0503f64bba4be7b8dcb5",
}


def restore(trees):
    data = json.loads((ROOT / "prior.json").read_text(encoding="utf-8"))
    for claim in data["claims"]:
        for i, item in enumerate(claim["evidence"]):
            repo, route, sha, path = item["source"].split("kubernetes/", 1)[1].split("/", 3)
            if route != "blob" or sha != SNAPSHOTS[repo] or item["revision"] != sha:
                raise ValueError("wrong snapshot")
            text = (trees / repo / path).read_text(encoding="utf-8").encode("utf-8")
            offset = item.pop("offset")
            passage = text[offset:offset + item.pop("length")]
            if hashlib.sha256(passage).hexdigest() != item["sha256"]:
                raise ValueError(f"source drift in {path}")
            claim["evidence"][i] = dict(passage=passage.decode("utf-8"), **item)
    return data


def emit(data):
    # Binary stdout keeps the reconstructed UTF-8 and LF bytes even on redirected Windows output.
    content = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    sys.stdout.buffer.write(content.encode("utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trees", type=Path)
    args = parser.parse_args()
    emit(restore(args.trees))
