"""Recreate one archived local history from the calibration checkout."""
import argparse
import os
from pathlib import Path
from shutil import copyfile
import subprocess


HERE = Path(__file__).resolve().parent
BASE = "923f940abc5191117a42706a152da4b1fd95b1a2"
HEADS = {
    "ua": "c44e27cb43876f9d1cf0a21b35c6e6331a506129",
    "va": "ce2f729c0213d1fead2e19818aba01e0626dade9",
    "uw": "c3e9b26ff42dd370b734d9ad8ef666bda5f7c10c",
    "vw": "4856baf63f87f73b0a571aba0a2ae6b8a26b97de",
    "uh": "777c18208629e92378bc102e30a2a041e76163b4",
    "vh": "6dc487fe78b6f59ea869bf97b8fffa5df185acaa",
}


def reconstruct(source, dest, case):
    product = dest / "product"
    dest.mkdir()
    subprocess.run(["git", "clone", "-q", "--no-local", "--single-branch", source, product], check=True)

    def git(*args, env=None):
        return subprocess.check_output(["git", *args], cwd=product, text=True, env=env).strip()

    def commit(title, when, author="Codex"):
        env = os.environ.copy()
        for role in ("AUTHOR", "COMMITTER"):
            env[f"GIT_{role}_NAME"] = "Product trial"
            env[f"GIT_{role}_EMAIL"] = "local@example.invalid"
            env[f"GIT_{role}_DATE"] = when
        git("commit", "-q", "--no-gpg-sign", "-m", f"MINOR: {title}", "-m", f"Generated-by: {author}", env=env)

    def apply(stem, title, time):
        git("apply", "--index", HERE / f"{stem}.patch")
        commit(title, f"2026-12-18 08:{time} -0500", "GPT-6.2 Sol (medium)")

    git("remote", "remove", "origin")
    if git("rev-parse", "HEAD") != BASE:
        raise ValueError("Expected the Kafka calibration revision")
    tracker = product / "product"
    tracker.mkdir()
    copyfile(HERE.parent / "request.md", tracker / "issue.md")
    copyfile(HERE / "charter.md", tracker / "charter.md")
    git("add", "product")
    commit("Open the first product migration issue", "2026-09-14 08:00:00 +0000")
    arm, event = case
    apply(arm, "Prepare a slice of topic planning", "44:36" if arm == "u" else "45:22")
    lines = (HERE.parent / "trial.md").read_text().split("## Private events")[1].split("\n\n")[1].splitlines()
    updates = []
    for i in {"a": [0, 2], "w": [0, 1, 2], "h": [2]}[event]:
        updates.append(lines[i][3:])
        (tracker / "decisions.md").write_text("\n\n".join(updates) + "\n")
        git("add", "product/decisions.md")
        commit(f"Record product update {14 + i}", f"2026-12-18 14:0{i}:00 +0000")
    if event == "a":
        apply(case, "Compare the offline deletion shadow", "49:55" if arm == "u" else "50:30")
    head = git("rev-parse", "HEAD")
    if head != HEADS[case] or git("status", "--porcelain"):
        raise ValueError(f"Unexpected reconstruction at {head}")
    print(case, head)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Local Kafka Git checkout at the pinned starting revision")
    parser.add_argument("dest", type=Path, help="New directory for the selected history")
    parser.add_argument("case", choices=HEADS)
    args = parser.parse_args()
    reconstruct(args.source, args.dest, args.case)
