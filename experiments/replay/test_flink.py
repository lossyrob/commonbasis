"""No network, archive download or upstream project needed for the checkpoint."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from flink import prefix, PROPOSAL


def notice(text, sent="12:29:00 +0000", receipt="13:30:00 +0100"):
    return (
        "From MAILER-DAEMON Mon Nov 13 12:30:00 2017\n"
        f"Received: by archive; Mon, 13 Nov 2017 {receipt}\n"
        "Received: by relay; Mon, 13 Nov 2017 12:28:00 +0000\n"
        f"Message-ID: <{text}@example.org>\n"
        f"Date: Mon, 13 Nov 2017 {sent}\n"
        f"Subject: {text}\n\n{text}\n\n"
    ).encode()


class DatedMail(unittest.TestCase):
    def test_sender_change_does_not_fold_future_reply_into_earlier_body(self):
        later = notice("future", receipt="13:30:01 +0100").replace(
            b"MAILER-DAEMON ", b"dev-return-1@example.org  "
        ).replace(b"Received: by archive", b"Return-Path: <list@example.org>\nReceived: by archive")
        with TemporaryDirectory() as folder:
            archive, output = Path(folder) / "input", Path(folder) / "cut"
            archive.write_bytes(notice("early") + later)
            prefix(archive, PROPOSAL, output)
            self.assertEqual(output.read_bytes(), notice("early"))

    def test_repeated_cut_preserves_original_bytes_on_both_hosts(self):
        for host in (b"\n", b"\r\n"):
            with self.subTest(host=host), patch("mailbox.linesep", host), TemporaryDirectory() as folder:
                archive, first, second = (Path(folder) / n for n in ("list", "first", "second"))
                data = notice("one") + notice("two").replace(b"\n", b"\r\n")
                archive.write_bytes(data)
                prefix(archive, PROPOSAL, first)
                prefix(first, PROPOSAL, second)
                self.assertEqual(first.read_bytes(), data)
                self.assertEqual(second.read_bytes(), data)

    def test_incomplete_envelope_prevents_publication(self):
        with TemporaryDirectory() as folder:
            archive = Path(folder) / "list"
            archive.write_bytes(notice("one") + b"From MAILER-DAEMON incomplete\n")
            destination = Path(folder) / "early"
            with self.assertRaises(ValueError):
                prefix(archive, PROPOSAL, destination)
            self.assertFalse(destination.exists())

    def test_same_second_reordering_preserves_both_notices(self):
        with TemporaryDirectory() as folder:
            archive = Path(folder) / "list"
            a, b = notice("one"), notice("two")
            for name, data in (("first", a + b), ("second", b + a)):
                archive.write_bytes(data)
                output = Path(folder) / name
                prefix(archive, PROPOSAL, output)
                self.assertEqual(output.read_bytes(), a + b)

    def test_neither_delivery_lag_nor_file_order_reveals_future_mail(self):
        with TemporaryDirectory() as folder:
            archive = Path(folder) / "list"
            early = Path(folder) / "early"
            archive.write_bytes(
                notice("late delivery", receipt="13:30:01 +0100")
                + notice("available")
                + notice("future sender date", sent="12:30:01 +0000")
            )
            prefix(archive, PROPOSAL, early)
            self.assertEqual(early.read_bytes(), notice("available"))

    def test_no_implicit_timezone(self):
        with TemporaryDirectory() as folder:
            archive = Path(folder) / "list"
            archive.write_bytes(notice("uncertain", sent="12:29:00 -0000"))
            with self.assertRaises(ValueError):
                prefix(archive, PROPOSAL, Path(folder) / "early")
