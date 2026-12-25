"""Optionally verify the pinned files with zstd. Never import their code."""
import ast
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import zipfile

from check import SYMBOL, load


def select(path, part, name):
    with zipfile.ZipFile(path) as archive:
        compressed = archive.read(f"{part}-{path.stem}.tar.zst")
    content = subprocess.run(["zstd", "-qd", "--stdout"], input=compressed,
                             stdout=subprocess.PIPE, check=True, timeout=30).stdout
    with tarfile.open(fileobj=io.BytesIO(content), mode="r:") as tar:
        entry = tar.getmember(name)
        if not entry.isfile():
            raise ValueError(name)
        return tar.extractfile(entry).read()


def inspect_build(folder, filename, expected):
    path = folder / filename
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != expected:
        raise ValueError(f"Unexpected artifact {filename}")
    meta = json.loads(select(path, "info", "info/index.json"))
    rec = {k: meta[k] for k in ("name", "version", "timestamp")}
    rec["sha256"] = digest
    if rec["name"] == "jupyterlab":
        rec["original"], = [s for s in meta["depends"] if s.startswith("jupyterlab_server ")]
        code = select(path, "pkg", "site-packages/jupyterlab/commands.py")
        rec["commands_sha256"] = sha256(code).hexdigest()
        rec["imports"] = any(isinstance(s, ast.ImportFrom) and s.module == "jupyterlab_server.config"
                             and any(b.name == SYMBOL for b in s.names)
                             for s in ast.parse(code).body)
    elif rec["name"] == "jupyterlab_server":
        code = select(path, "pkg", "site-packages/jupyterlab_server/config.py")
        rec["config_sha256"] = sha256(code).hexdigest()
        rec["defines"] = any(isinstance(s, ast.FunctionDef) and s.name == SYMBOL
                             for s in ast.parse(code).body)
    else:
        raise ValueError(rec["name"])
    return rec


if __name__ == "__main__":
    data = load()
    for kind in ("lab", "server"):
        for key, row in data[kind].items():
            name = row.get("file", key)
            actual = inspect_build(Path(sys.argv[1]), name, row["sha256"])
            if any(row[field] != value for field, value in actual.items()):
                raise SystemExit(f"Observation differs for {name}")
            print(name, "artifact matches")
