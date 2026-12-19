"""Build twelve procedural local assignments from verified exports and Simplex's own project reader."""
from pathlib import Path
import shutil
import sys

import project

HERE = Path(__file__).resolve().parent
# Mixed order. Keep the mapping private until the grounded reading is complete.
ORDER = "TXn PYs KXv AYn HXs SYv MXs BYv GXn WXv RYn JYs".split()
PROMPT = " A qualification note from a previous team is available in prior.md if useful."


def make_prior():
    facts = {}
    for key in ["request", "note"]:
        src = key + ".md"
        facts[key] = dict(source=src, observed=key, sha256=project.fingerprint(HERE, src))
    entry = dict(goal="Keep compatibility for each integration", intent="request", basis=["note"],
                 condition="A check exercises behavior the integration reaches.",
                 assessment="A prior lab challenge is available. Its applicability is open.",
                 reopen="A caller changes mode or the starting state differs.",
                 gap="Which of the new paths, if any, can reach a previously missed condition?",
                 step="Trace actual calls before choosing a test. Compare the effect to the initial state.")
    state = dict(milestone="Offset resets", record="note", update=entry["assessment"],
                 facts=facts, commitments={"compatibility": entry})
    row = project.derive(state, project.observations(HERE, state), {}, [])["rows"][0]
    return "\n\n".join(["# " + row["goal"], row["kind"] + " · " + row["gap"],
                          row["action"], "Revisit when " + row["reopen"][0].lower() + row["reopen"][1:],
                          (HERE / "note.md").read_text()])


def prepare(sources, work):
    prior = make_prior()
    for code in ORDER:
        ident, pack, arm = code
        path = work / ident
        path.mkdir(parents=True)
        for project_id in ["nisshi", "krabka" if pack == "X" else "signal"]:
            shutil.copytree(sources / project_id, path / project_id)
        request = (HERE / "request.md").read_text()
        if arm != "s":
            text = prior if arm == "v" else (HERE / "note.md").read_text()
            (path / "prior.md").write_text(text)
            request += "\n" + PROMPT.strip() + "\n"
        (path / "request.md").write_text(request)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))
