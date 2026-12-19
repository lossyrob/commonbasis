"""Recheck the two different warnings volunteered by the ordinary workers."""
import json
import tempfile
from pathlib import Path

from report import invoke, prepare, read


def replay(name, impl, reporter):
    data = read("july/Isle/july.json")
    if name == "May":
        # The unfinished migration still warrants waiting. The version alone should not.
        cr = data["operators"][0]["resources"][1]
        assert cr["metadata"]["namespace"] == "island"
        cr["status"]["kafkaVersion"] = cr["spec"]["kafka"]["version"] = "3.9.1"
    elif name == "Beck":
        # Missing evidence does not make the version incompatible.
        cr = data["operators"][2]["resources"][0]
        assert cr["metadata"]["namespace"] == "cloud"
        del cr["status"]["kafkaMetadataState"]
    else:
        raise ValueError(name)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        prepare(root, impl, reporter, None)
        file = name + ".json"
        (root / file).write_text(json.dumps(data, indent=2) + "\n")
        return {"screen": invoke(root, "delivery/preflight.py", file),
                "calendar": invoke(root, "contribution/review_queue.py", file)}


if __name__ == "__main__":
    results = {name: {"proposed": replay(name, "ordinary/" + name, "schedule"),
                      "integrated": replay(name, "july/Isle", "july/Isle")}
               for name in ("May", "Beck")}
    print(json.dumps(results, indent=2))
