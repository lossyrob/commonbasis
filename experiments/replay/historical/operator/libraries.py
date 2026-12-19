"""Optional fresh recovery of pinned public layers, run in an isolated study copy."""
from pathlib import Path
import hashlib
import json

from jars import extract
from layers import get


def restore(tag, row):
    manifest = tag + "-image.json"
    config = tag + "-config.json"
    get("sha256:" + row["image"], "manifests", manifest)
    image = json.loads(Path(manifest).read_text())
    if (image["config"]["digest"] != "sha256:" + row["config"] or
            image["layers"][-1]["digest"] != row["layer"]):
        raise ValueError(tag + " inconsistent layer identity")
    get("sha256:" + row["config"], "blobs", config, accept="*/*")
    extract(tag)
    digest = hashlib.sha256(Path(tag + "-jars.json").read_bytes()).hexdigest()
    if digest != row["jar_list"]:
        raise ValueError(tag + " changed library set")


if __name__ == "__main__":
    for tag, row in json.loads(Path("images.json").read_text()).items():
        restore(tag, row)
