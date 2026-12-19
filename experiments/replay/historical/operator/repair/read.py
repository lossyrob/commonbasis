"""Build a view using the repository's existing project module, no new interpretation of versions."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
import project

root = Path(sys.argv[2])
def cite(file, statement):
    val = project.fingerprint(root, file)
    if not val:
        raise ValueError(file)
    return {"source": file, "observed": statement, "sha256": val}

warning = next(line for line in (root / "review.md").read_text().splitlines()
               if line.startswith("**Integration.**"))
facts = {
    "work": cite("proposals/schedule.md", "Propose up to two review slots and actionable follow-up."),
    "report": cite("contribution/review_queue.py", "Pending proposal from the June rehearsal."),
    "change": cite("issue.md", "The screen now covers a second target, with the earlier default."),
    "review": cite("review.md", warning),
}
state = {"milestone": "Can a coordinator use this proposal?", "record": "review",
         "update": "The screen engineer flagged additional work in the pending report.",
         "facts": facts, "commitments": {"calendar": {
             "intent": "work", "basis": ["report", "change", "review"],
             "goal": "Review queue", "condition": "Can we use the report for the upcoming window?",
             "assessment": "The integration warning is open for this proposal.",
             "gap": "The scheduler contribution still predates the screen change.",
             "step": "Check the report against the handoff and record any remaining integration work.",
             "reopen": "A change to what the coordinator can schedule or to the screen."}}}
view = project.derive(state, project.observations(root, state), {}, [])
print(json.dumps(view, indent=2))
