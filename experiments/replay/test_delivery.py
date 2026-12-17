"""Distinguish message delivery, citation policy and evidence for an update."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from kafka import audit, audit_arrivals, maintenance, reader

A, B, C = "1234567890", "0f1e2d3c4b", maintenance.EVENTS["251"][1]
QUOTE = B + " [0 of 7]\nanother"
LEAD = C + " update\nApply café."
MESSAGES = {A: "é\n" + QUOTE + "\n" + LEAD, B: "another", C: LEAD + "\nOn Tuesday"}
VIEW = dict(messages=MESSAGES, task=A + " opening\n" + QUOTE, opening=A)
READ = ["read", A]


def receipt(view, commands, answer=B):
    raw = json.dumps(view, ensure_ascii=False).encode()
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "view.json").write_bytes(raw)
        trace = [dict(args=args, bytes=len(reader.run(root, args))) for args in commands]
    return dict(id="fixture", proposal="251", condition="search", stage="draft",
                view_sha256=sha256(raw).hexdigest(), trace=trace, answer=answer)


class DeliveryTest(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.trace = self.root / "trace.jsonl"
        self.view = self.root / "view.json"
        self.view.write_text(json.dumps(VIEW))

    def call(self, args):
        deliveries = []
        data = reader.run(self.root, args, delivered=deliveries)
        return data, deliveries

    def test_only_generated_read_headings_count(self):
        self.view.write_text(json.dumps(dict(VIEW, note=QUOTE, index={"1": [A]},
                                              messages={**MESSAGES, A: QUOTE})))
        for args in (["start"], ["note"], ["index", "1"], ["find", B]):
            data, deliveries = self.call(args)
            self.assertIn(QUOTE.splitlines()[0].encode(), data)
            self.assertEqual(deliveries, [])
        self.assertEqual(self.call(READ)[1], [(A, 0, len(QUOTE))])
        for bad in ("missing", B + ":²", B + ":0:1:2"):
            data, deliveries = self.call(["read", A, bad])
            self.assertIn(b"Use read", data)
            self.assertEqual(deliveries, [])
        self.assertEqual(self.call(READ), (b"", []))

    def test_every_byte_cut_including_marker_newline_and_multibyte(self):
        # Expected boundaries from independently assembled bytes, including a
        # quoted heading, repeated IDs, zero body and partial UTF-8 sequences.
        body = "π🎻\n" + QUOTE
        self.view.write_text(json.dumps(dict(VIEW, messages={A: "!" + body, B: "another"})))
        args = ["read", A + ":1", B + ":2:3", B + ":7", B + ":0:0"]
        full = b"Call 1/8, 48000 bytes before this result.\n"
        spans = []
        for key, offset, total, fragment in [(A, 1, len(body)+1, body), (B, 2, 7, "oth"),
                                              (B, 7, 7, ""), (B, 0, 7, "")]:
            full += f"{key} [{offset} of {total}]\n".encode()
            spans.append((key, offset, len(full), fragment))
            full += fragment.encode() + b"\n\n"
        full = full[:-1]
        for cap in range(60, len(full)+1):
            self.trace.write_bytes(b"")
            with patch.object(reader, "PAGE", cap):
                data, actual = self.call(args)
            clipped = cap < len(full)
            keep = cap-16 if clipped else cap
            prefix = full[:keep].decode(errors="ignore").encode()
            self.assertEqual(data, prefix + (b"\n[truncated]" if clipped else b""))
            expected = []
            for key, offset, pos, fragment in spans:
                if pos <= len(prefix):
                    size = len(prefix[pos:pos+len(fragment.encode())].decode())
                    expected.append((key, offset, offset+size))
            self.assertEqual(actual, expected, cap)

    def test_remaining_budget_and_overrun(self):
        self.trace.write_text(json.dumps(dict(args=["start"], bytes=reader.LIMIT-100)) + "\n")
        data, delivered = self.call(["read", A, B])
        self.assertTrue(data.endswith(b"\n[truncated]"))
        self.assertEqual([x.key for x in delivered], [A])
        self.assertEqual(self.call(READ), (b"", []))

    def test_vote_opening_exempt_and_indirect_citation_preserved(self):
        item = receipt(VIEW, [["start"]] + [["find", "é"]] * 7, A + " " + B)
        with patch.dict(audit.INPUTS, {"251": item["view_sha256"]}):
            self.assertEqual(audit.verify(self.view, item)[1], [B])
            with self.assertRaisesRegex(ValueError, "length"):
                item["trace"][-1]["bytes"] += 1
                audit.verify(self.view, item)

    def test_arrivals_first_real_read_and_repeated_read(self):
        item = receipt(VIEW, [["start"], READ])
        self.assertEqual(audit_arrivals.replay(VIEW, item), ({A: 2}, [B]))
        item = receipt(VIEW, [["start"], READ, ["read", B + ":7"], ["read", B]])
        self.assertEqual(audit_arrivals.replay(VIEW, item), ({A: 2, B: 3}, []))

    def test_marker_cannot_finish_the_second_heading_in_any_audit(self):
        # Clip after the closing bracket. The marker starts with a newline,
        # so even the old full-heading pattern would match this second ID.
        args = ["read", A + ":0:1", B, C]
        self.call(["start"])
        raw, _ = self.call(args)
        end = raw.index(b"]\n", raw.index(B.encode()))
        with patch.object(reader, "PAGE", end + 1 + 16):
            item = receipt(VIEW, [["start"], args] + [["find", "absent"]] * 6)
            self.assertEqual(audit_arrivals.replay(VIEW, item), ({A: 2}, [B]))
            with patch.dict(audit.INPUTS, {"251": item["view_sha256"]}):
                self.assertEqual(audit.verify(self.view, item)[1], [B])
            with self.assertRaisesRegex(ValueError, "Citation"):
                maintenance.replay(VIEW, item)

    def test_maintenance_rejects_borrowed_header_and_borrowed_update(self):
        commands = [["start"], READ]
        with self.assertRaisesRegex(ValueError, "Citation"):
            maintenance.replay(VIEW, receipt(VIEW, commands))
        commands.append(["read", C + ":0:1", C + ":1"])
        with self.assertRaisesRegex(ValueError, "complete update"):
            maintenance.replay(VIEW, dict(receipt(VIEW, commands, C), stage="current"))
        commands.append(["read", C + ":0:" + str(len(LEAD))])
        self.assertEqual(maintenance.replay(VIEW, dict(receipt(VIEW, commands, C),
                                                       stage="current"))[1], 4)
