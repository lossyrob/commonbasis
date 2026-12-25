"""Recount archived observations. No installations, network or solver."""
import json
from pathlib import Path

ROOT = Path(__file__).parent
OLD = "jupyterlab_server >=2.19.0,<3"
NEW = "jupyterlab_server >=2.27.1,<3"
CUTOFF = 1715435708000
SYMBOL = "get_allowed_levels"


def load():
    return json.loads((ROOT / "observations.json").read_bytes())


def evaluate(data):
    # Specific clauses from this case only. No partial parsing or solver claims.
    allows = {OLD: {"2.25.1", "2.27.1"}, NEW: {"2.27.1"}}
    results = []
    for filename, lab in data["lab"].items():
        if lab["sha256"] != lab["index_sha256"]:
            raise ValueError("index and artifact differ")
        under = lab["timestamp"] < CUTOFF
        target = (under and lab["name"] == "jupyterlab" and lab["version"] == "4.2.0"
                  and lab["original"] == OLD)
        expected = NEW if target else lab["original"]
        for version, server in data["server"].items():
            if server["sha256"] != server["index_sha256"]:
                raise ValueError("index and artifact differ")
            results.append({
                "file": filename,
                "server": version,
                "before_cutoff": under,
                "replacement_applies": target,
                "index_matches_prediction": lab["indexed"] == expected,
                "original_permits": version in allows[lab["original"]],
                "index_permits": version in allows[lab["indexed"]],
                "missing_definition": lab["imports"] and not server["defines"],
            })
    return results


if __name__ == "__main__":
    print(json.dumps(evaluate(load()), indent=2))
