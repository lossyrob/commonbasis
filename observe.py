"""Build the personal operator view. All reads are local and the output is disposable."""
from datetime import datetime
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import loop

ROOT = Path(__file__).resolve().parent
RECORD = "docs/iterations/03-local-loop.md"
OUTPUT = "simplex.html"
ASSETS = ROOT / "observer"


def git(root, *args):
    if not (root / ".git").exists():
        return ""
    try:
        return subprocess.check_output(["git", *args], cwd=root, stderr=subprocess.DEVNULL,
                                       encoding="utf-8").strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def projection(work, report):
    items, waves, waiting = loop.schedule(work)
    done = [k for k, row in items.items() if row.get("evidence")]
    ready = [k for k in items if k not in waiting and k not in done
             and set(items[k].get("after", [])) <= set(done)]
    reviews = loop.intake(report)
    if "project" in work:
        return dict(items=items, waiting=waiting, ready=ready, done=done,
                    waves=[], proposed=[], reviews=reviews, project=True)
    return dict(turn=work["turn"], scope=work["scope"], limit=work["limit"],
                width=work["next_limit"], items=items, waves=waves, waiting=waiting,
                done=done, ready=ready, reviews=reviews,
                proposed=waves[0] if waves and not reviews else [])


def recorded_plan(text):
    # Use the proposal that was actually saved. Never rerun old code.
    body = text.split("## Proposed next turn", 1)[-1]
    blocks = re.split(r"^### Wave \d+\s*$", body.split("### Still waiting")[0], flags=re.M)
    return [re.findall(r"^- \*\*([^*]+)\*\*", b, re.M) for b in blocks]


def history(root, current):
    """First recorded pause per turn. Later intake stays distinct from that pause."""
    entries = []
    empty = dict(passages=[], untriaged=[])
    # A merge may bring in the entire history on its second parent.
    for sha in git(root, "log", "--topo-order", "--reverse", "--format=%H", "--", "NEXT.md").splitlines():
        saved = git(root, "show", sha + ":NEXT.md")
        if not saved:
            continue
        raw = git(root, "show", sha + ":work.json")
        if not raw:
            # The first two pauses predate the machine-readable queue.
            if saved.startswith("# Next turn - "):
                entries.append(dict(turn=len(entries) + 1, revision=sha, text=saved))
            continue
        try:
            work = json.loads(raw)
            if "project" in work:
                entries.append(dict(project=True, text=saved, revision=sha))
                continue
            if any(e.get("turn") == work["turn"] for e in entries):
                continue
            past = projection(work, empty)
        except (ValueError, KeyError, TypeError):
            continue
        plans = recorded_plan(saved)
        past.update(revision=sha, text=saved, waves=plans, proposed=plans[0])
        entries.append(past)
    if current.get("project"):
        if not entries or entries[-1]["text"] != current["text"].strip():
            entries.append(current)
    elif not entries or entries[-1]["turn"] != current["turn"]:
        entries.append(current)
    elif any(current[k] != entries[-1].get(k) for k in ("items", "proposed", "scope")):
        entries.append(dict(current, interim=True))
    return entries


def documents(root):
    # Keep the index deliberately scoped. Never walk arbitrary project or feedback files.
    paths = [root / name for name in ("README.md", "AGENTS.md", "REVIEW.md",
                                       "feedback/discussion-1.md", "feedback/README.md")]
    for folder in ("docs/design", "docs/intent", "docs/iterations", "experiments/alignment",
                   "experiments/catalog", "experiments/alignment/mechanisms", "experiments/alignment/paired"):
        paths.extend(sorted((root / folder).glob("*.md")))
    return {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8") for p in paths
            if p.is_file() and not p.is_symlink()}


def build(root, work, report, action):
    current = projection(work, report)
    current["text"] = action
    docs = documents(root)
    docs["NEXT.md"] = action
    records = history(root, current)
    sha = git(root, "rev-parse", "HEAD")
    dirty = bool(git(root, "status", "--porcelain", "--untracked-files=normal"))
    data = dict(now=current, history=records, docs=docs, record=RECORD,
                revision=sha, dirty=dirty, branch=git(root, "branch", "--show-current"),
                built=datetime.now().astimezone().isoformat(timespec="seconds"),
                discussion=work.get("discussion_1", {}))
    if current.get("project"):
        data["plan"] = report.get("plan") or loop.current_plan(root, current["items"], report)
    # JSON lives inside a script element. Never allow a source to terminate it.
    payload = json.dumps(data, ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")
    markup = (ASSETS / "index.html").read_text(encoding="utf-8")
    for name in ("style.css", "app.js"):
        markup = markup.replace("{{" + name + "}}", (ASSETS / name).read_text(encoding="utf-8"))
    return markup.replace("{{data}}", payload)


def write(root, markup):
    with tempfile.NamedTemporaryFile(dir=root, delete=False, suffix=".tmp") as fh:
        tmp = Path(fh.name)
        fh.write(markup.encode("utf-8"))
    try:
        tmp.replace(root / OUTPUT)
    finally:
        tmp.unlink(missing_ok=True)
    print(f"Operator view written to {root / OUTPUT}")


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.exit(loop.main(observe_only=True))
