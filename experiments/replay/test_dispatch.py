"""Rebuild what was delivered, separately from the coordinator's scoring."""
import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).parent


def pages(data, case, edited, inline):
    guide = data["guide"].copy()
    if edited:
        if case + "/N" != data["editorial"]["source"]:
            raise ValueError("Wrong case for edited heading")
        guide["N"] = data["editorial"]["heading"]
    records = {**data["shared"], **data["cases"][case]}
    lines = [data["task"], data["ticket"]] + [f"{k}  {v}" for k, v in guide.items()]
    if inline:
        lines.append("V  " + records.pop("V"))
    return "\n".join(lines), records


class Dispatch(unittest.TestCase):
    def test_received_text_and_budget(self):
        data = json.loads((ROOT / "dispatch.json").read_text(encoding="utf8"))
        log = (ROOT / "dispatch-runs.jsonl").read_text(encoding="utf8")
        runs = [json.loads(line) for line in log.splitlines()]
        self.assertEqual([r["id"] for r in runs], [f"d{i:02d}" for i in range(1, 15)])
        for r in runs:
            with self.subTest(run=r["id"]):
                index, records = pages(data, r["case"], r["edited"], r["inline"])
                texts = [index] + [records[k] for k in r["opened"]]
                raw = "".join(s + "\n" for s in texts).encode("utf8")
                self.assertEqual(len(raw), r["size"])
                self.assertEqual(hashlib.sha256(raw).hexdigest(), r["sha256"])
                bodies = set(r["opened"])
                if r["inline"]:
                    bodies.add("V")
                self.assertLessEqual(len(bodies), r["limit"])
                self.assertLessEqual(set(r["cited"]), bodies)
                self.assertEqual(r["edited"], r["id"] > data["editorial"]["after"])
