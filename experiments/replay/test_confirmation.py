"""Audit change provenance and traces. The checkpoint never launches Node."""
from hashlib import sha256
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).parent / "confirmation"


def read(name):
    return json.loads((ROOT / (name + ".json")).read_bytes())


class Confirmation(unittest.TestCase):
    def test_recorded_inputs_and_outputs(self):
        paths = sorted([*ROOT.glob("*.json"), ROOT / "command.cjs"])
        snapshot = b"".join(p.name.encode() + b"\0" + p.read_bytes().replace(b"\r\n", b"\n")
                            for p in paths)
        self.assertEqual(sha256(snapshot).hexdigest(),
                         "00f95ef36597a20e0409a816d0f778aef22506630d35e96a8df41d951918a092")

    def test_order(self):
        desks = read("desks")
        june, july, review = (desks[s] for s in ["jun25", "jul20", "jul25"])
        self.assertLess(june["as_of"], july["as_of"])
        self.assertLess(july["as_of"], review["as_of"])
        self.assertEqual([d["threads"] for d in [june, july, review]], [449, 464, 466])
        self.assertEqual(review["source"][:7], "1b5a56b")
        self.assertEqual(july["source"][:7], "43b8cce")
        accounts = read("accounts")
        for stage, revision in (("jun25", 5), ("jul20", 9)):
            rec = accounts[stage]
            self.assertIn("7398", rec["document_first_item"])
            self.assertIn("7398", rec["project"]["shutdown"]["claim"]["text"])
            self.assertEqual(rec["project"]["revision"], revision)
        self.assertEqual(len(accounts["message"].encode()), 580)
        self.assertEqual(set(read("reviews")), {"ordinary", "document", "project"})
        self.assertEqual(set(read("draft_reviews")), {"mist", "shore", "coral", "irisbay"})

    def test_excerpts(self):
        js = (ROOT / "command.cjs").read_text(encoding="utf-8")
        for name, draft in read("drafts").items():
            self.assertEqual(draft["base"], read("desks")["jul20"]["source"])
            self.assertIs(draft["schema"]["properties"]["confirmShutdown"]["default"], False)
            text = js.split("  async " + name + "(", 1)[1].split("\n", 1)[1].split("\n  }", 1)[0].strip()
            self.assertEqual(sha256(text.encode()).hexdigest(), draft["excerpt_sha256"])

    def test_recorded_calls(self):
        rows = read("commands")
        self.assertEqual(len(rows), 22)
        expected = {(draft, mode, choice, False) for draft in ("ordinary", "question")
                    for mode in ("on", "later", "off", "error", "absent") for choice in (True, False)}
        expected.update((draft, "on", True, True) for draft in ("ordinary", "question"))
        self.assertEqual(expected, {(r["draft"], r["mode"], r["accept"], r["rejected"]) for r in rows})
        done = ["shutdown requested", "request resolved", "close requested"]
        for r in rows:
            if r["rejected"]:
                self.assertEqual(["accepted", "shutdown requested", "request rejected"], r["events"])
            elif r["mode"] in ("on", "later"):
                self.assertEqual((["accepted"] + done if r["accept"] else ["declined"]), r["events"])
            else:
                prefix = ["load error"] if r["mode"] == "error" else []
                self.assertEqual(prefix + done, r["events"])
