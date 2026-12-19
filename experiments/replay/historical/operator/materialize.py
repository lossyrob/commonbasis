"""Export public primary snapshots. Data only, no build or package hooks."""
import concurrent.futures
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tarfile

MAX_BYTES = 80_000_000
UNPACKED = 450_000_000


def export(spec):
    vintage, repo, revision = spec
    name = repo.split("/")[-1]
    root = Path(vintage)
    dest = root / name
    roll = Path("scratch") / (name + "-" + revision + ".tgz")
    if not re.fullmatch("strimzi/strimzi-kafka-operator", repo) or not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError(spec)
    if not roll.exists():
        download = roll.with_suffix(".part")
        subprocess.run(["curl", "-q", "--max-filesize", str(MAX_BYTES), "--max-time", "150",
                        "--fail", "--retry", "2", "--silent", "--show-error", "-o", str(download),
                        f"https://codeload.github.com/{repo}/tar.gz/{revision}"], check=True)
        download.rename(roll)
    if roll.stat().st_size > MAX_BYTES:
        raise ValueError("large archive")
    with tarfile.open(roll, "r:gz") as source:
        members = list(source)
        total = sum(f.size for f in members if f.isfile())
        if total > UNPACKED:
            raise ValueError("large tree")
        written = omitted = 0
        dest.mkdir(parents=True, exist_ok=False)
        for f in members:
            parts = PurePosixPath(f.name).parts
            if f.isdir():
                continue
            if not f.isfile() or len(parts)<2 or parts[0] != name+"-"+revision or any(
                    item.lower() in ("..", ".git", "") for item in parts):
                omitted += 1
                continue
            path = dest.joinpath(*parts[1:])
            if dest.resolve() not in path.resolve().parents:
                raise ValueError(f.name)
            path.parent.mkdir(exist_ok=True, parents=True)
            with path.open("xb") as handle:
                handle.write(source.extractfile(f).read())
            written += 1
    return dict(vintage=vintage, repo=repo, rev=revision, files=written, other=omitted, bytes=total,
                downloaded=roll.stat().st_size, archive_sha256=hashlib.sha256(roll.read_bytes()).hexdigest())


if __name__ == "__main__":
    Path("scratch").mkdir(exist_ok=True)
    for date in sys.argv[1:]:
        specs = [(date, name, info[0]) for name, info in json.loads(Path(date+".json").read_text()).items() if info]
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            runs = [(spec, pool.submit(export, spec)) for spec in specs]
            for spec, result in runs:
                try:
                    print(json.dumps(result.result()), flush=True)
                except Exception as error:
                    print(json.dumps(dict(input=spec, failed=str(error))), flush=True)
