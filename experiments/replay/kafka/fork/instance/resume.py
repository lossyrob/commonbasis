"""Print the next reviewed record for the Fir history. Never accept the local checkout."""
from copy import deepcopy
import json
from pathlib import Path


def resume(seed):
    state = deepcopy(seed)
    state["update"] = "A standalone APPEND candidate passed both examples. JVM comparison is still due."
    state["record"] = "append"
    state["facts"]["append"] = {
        "source": "product/append.rs",
        "observed": "Fir's four Rust tests passed. The CLI printed delete,compact with no override and compact with one.",
        "sha256": "e92e98dd7608e035f8d8d227c7348483060573f0d22acf95455b5f1f6baefe61",
    }
    lists = state["commitments"]["lists"]
    lists["basis"].extend(["append", "charter", "policy"])
    lists["assessment"] = state["update"]
    lists["gap"] = "The standalone run provides no evidence about JVM observations."
    lists["step"] = "Compare APPEND responses, ordered records and exact JVM policy inputs on equivalent snapshots."
    return state


if __name__ == "__main__":
    seed = Path(__file__).with_name("project.json")
    print(json.dumps(resume(json.loads(seed.read_text())), indent=2))
