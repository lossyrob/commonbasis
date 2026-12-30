"""Generate an exchange from a selected investigation in a disposable store."""
from pathlib import Path
import os
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
import basis
import knowledge
import operations


STREAM = dict(origin="guide", audience="maintenance", topic="launcher")


def request(host, op, **args):
    return basis.handle(host, "maintain", dict(op=op, stream=STREAM, operator="guide", **args))


def offer(host, edition, previous=None):
    data = host.inputs("launcher")["parts"]
    target = data["model"]["target"]
    evidence = data["evidence"]
    return dict(name="launcher", checks=["either", "windows"], edition=edition, previous=previous,
                request="review-" + edition, holds={}, allow_gaps=True,
                observations={k: k for k, v in evidence["inventory"].items() if v == target},
                sources=list(evidence["sources"]),
                description=dict(question="Which installed launcher routes were exercised?",
                                 purpose="Check the guide", scope="Two native jobs in attempt 1",
                                 revision=target, cutoff=evidence["through"],
                                 limits="Step results under the pinned workflow assumptions."))


def issue(host, **options):
    draft = request(host, "offer", **options)
    # This example uses ONLY intentionally public fixture data. Review the
    # grounds, leads, aliases, rules and every byte before a real disclosure.
    return request(host, "offer", at=draft["at"], approve=draft["digest"], **options)["packet"]


if __name__ == "__main__":
    exe = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as temp:
        os.environ["SIMPLEX_HOME"] = temp
        home = Path(temp)
        _, host, _, _ = knowledge.fixture(home, exe, operations.client(home, exe), "local")
        sys.stdout.buffer.write(basis.encode(issue(host, **offer(host, "first"))) + b"\n")
