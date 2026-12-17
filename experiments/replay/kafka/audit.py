"""Replay the saved requests against rebuilt inputs. No model calls or network."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

if __package__:
    from .reader import run
else:
    from reader import run

HERE = Path(__file__).resolve().parent

INPUTS = {
    "229": "f89121d2f109505606d37c5ec5addbb610818f33c9423d2b2513bcbe7368051d",
    "247": "c935ba13bdf7e7afcb3d6eba889b757c9d8e4229a2b7cbea4448bb125fc039a9",
    "145": "18b9c4f49e737de48ecb8431e10aff9251bbecef927eec764ad71d8a28b48193",
}
KEY = "1cc7848cb6c98efd763e8f3674ab4fbd76440d4509b018af2f7a96335e744771"
NOTES = "ca12088cdcb650d54970f4d0005a330a1c2d87f6538866c0c72810b7a9189065"


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def verify(path, row):
    raw = path.read_bytes()
    view = json.loads(raw)
    n = row["proposal"]
    base = {k: view[k] for k in ("messages", "task", "opening")}
    check(sha256(json.dumps(base, ensure_ascii=False).encode()).hexdigest() == INPUTS[n],
          "changed reader inputs for " + n)
    check(("index" in view) == (row["condition"] != "search"), "index condition")
    check(("note" in view) == (row["condition"] == "notes"), "note condition")
    if "note" in view:
        check(view["note"] == json.loads((HERE / "notes.json").read_bytes())[n], "changed note")
    if "index" in view:
        hits = [k for k, text in base["messages"].items() if "kip-" + n in text.lower()]
        check(hits == view["index"][n], "target reach differs")
    check(len(row["answer"].split()) <= 250, "answer length")
    check(len(row["trace"]) == 8, "request count")
    check(row["trace"][0]["args"] == ["start"], "unexpected first command")
    citations = set(re.findall(r"\b[0-9a-f]{10}\b", row["answer"]))
    check(citations <= view["messages"].keys(), "unknown citation")
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "view.json").write_bytes(raw)
        received = []
        delivered = []
        for step in row["trace"]:
            result = run(root, step["args"], delivered=delivered)
            check(result and len(result) == step["bytes"], "changed request output length")
            received.append(result)
    text = b"\n".join(received).decode()
    check(all(key in text for key in citations), "citation ID never returned")
    opened = {d.key for d in delivered}
    return sum(map(len, received)), sorted(citations - opened - {view["opening"]})


def audit(root):
    for name, expected in [("criteria.md", KEY), ("notes.json", NOTES)]:
        check(sha256((HERE / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == expected, name)
    seen = set()
    totals = Counter()
    for line in (HERE / "runs.jsonl").read_text(encoding="utf8").splitlines():
        row = json.loads(line)
        n, arm = row["proposal"], row["condition"]
        check((n, arm) not in seen, "duplicate reading")
        seen.add((n, arm))
        size, indirect = verify(root / (n + "-" + arm) / "view.json", row)
        totals[arm + " bytes"] += size
        totals[arm + " findings"] += row["agreed_scores"][:3].count("1")
        print(n, arm, row["id"], size, "cited without a direct read", indirect)
    check(seen == {(n, a) for n in INPUTS for a in ("search", "index", "notes")}, "coverage")
    print(dict(totals))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
