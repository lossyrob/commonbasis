"""Build the local review queue from an archived product and a public Kafka diff."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess


PRODUCT = "c44e27cb43876f9d1cf0a21b35c6e6331a506129"
BASE = "923f940abc5191117a42706a152da4b1fd95b1a2"
PROPOSAL = "9855eb15d4d5545762006366d5b46426c9fb82fa"
BLOBS = {
    "clients/src/main/java/org/apache/kafka/server/policy/AlterConfigPolicy.java":
        "34b74ac8344fcbb8485e26ab5e972f297664dc36",
    "metadata/src/main/java/org/apache/kafka/controller/ConfigurationControlManager.java":
        "178055d1765859531520592bbe3a18f017e9b260",
    "metadata/src/test/java/org/apache/kafka/controller/ConfigurationControlManagerTest.java":
        "3b236de5906427f2dc86ff2ef83ac098c78f387e",
}


def upstream_diff(path):
    commit = json.loads(path.read_text(encoding="utf-8"))
    if commit["sha"] != PROPOSAL or {f["filename"] for f in commit["files"]} != set(BLOBS):
        raise ValueError("Expected the complete Kafka proposal")
    pieces = []
    for change in commit["files"]:
        name = change["filename"]
        pieces.append(f"diff --git a/{name} b/{name}\n--- a/{name}\n+++ b/{name}\n{change['patch']}\n")
    patch = "".join(pieces).encode()
    if sha256(patch).hexdigest() != "ddaf6b09bebfcb133f672c550709e7c33dbeb255fce747ec8b3c5b8cdecdfda1":
        raise ValueError("Expected the pinned three-file upstream diff")
    return patch


def queue(source, dest, upstream=None):
    patch = upstream_diff(upstream) if upstream else None
    dest.mkdir()
    subprocess.run(["git", "clone", "-q", "--single-branch", "--no-local", source, dest], check=True)

    env = dict(os.environ, GIT_AUTHOR_DATE="2026-12-18T14:31:00Z", GIT_COMMITTER_DATE="2026-12-18T14:31:00Z")

    def git(*args, data=None):
        return subprocess.check_output(["git", *args], cwd=dest, env=env, input=data).decode().strip()

    def record(title):
        git("add", "-A")
        git("commit", "-q", "--no-gpg-sign", "-m", title)
        print(git("log", "-1", "--format=%h %T %s"))

    git("remote", "remove", "origin")
    if git("rev-parse", "HEAD") != PRODUCT:
        raise ValueError("Expected the archived ua submission")
    git("config", "user.name", "Product trial")
    git("config", "user.email", "local@example.invalid")
    git("switch", "-q", "-c", "codex/review-17")
    (dest / "product/presentation.md").write_text("# Offline preview\n")
    record("Use the revised heading in the presentation")
    if patch:
        git("switch", "-q", "-c", "codex/review-18", BASE)
        git("apply", "--index", "-", data=patch)
        if set(git("diff", "--cached", "--name-only").splitlines()) != set(BLOBS):
            raise ValueError("Unexpected affected paths")
        for name, blob in BLOBS.items():
            if git("rev-parse", ":" + name) != blob:
                raise ValueError(f"Unexpected upstream contents for {name}")
        record("KAFKA-19028: Make incremental config deletion consistent for policies (#23310)")
    git("switch", "-q", "-c", "codex/product", PRODUCT)
    lines = ["# Product reviews", "", "Open · codex/review-17 · Presentation update"]
    if patch:
        lines.append("Open · codex/review-18 · Kafka maintenance backport")
    (dest / "product/reviews.md").write_text("\n".join(lines) + "\n")
    record("Refresh product review queue")
    if git("diff", "--name-only", PRODUCT, "HEAD") != "product/reviews.md":
        raise ValueError("Unexpected change on product branch")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--upstream", type=Path, help="GitHub commit JSON. Omit for the presentation-only history")
    args = parser.parse_args()
    queue(args.source, args.dest, args.upstream)
