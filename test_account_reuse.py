"""A decision account that reuses checked history. Packed stores use tests/decision_case.py."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import basis
import decision_sources
import design_scan
from investigate import encode
import participate
import test_design
import test_participate
import upkeep


class Ledger(test_participate.Feed):
    """The shared fixture with reviewed publications. A pin names its revision, and the
    fixture confirms an earlier cutoff when asked."""

    def reviewed(self, end=None):
        return sum(row["kind"] == "publication" for row in self.events[:end])

    def pin(self, end=None):
        end = len(self.events) if end is None else end
        return f"at:{self.project}:{self.reviewed(end)}:{end}"

    def head(self, at=None):
        if self.deny:
            raise ValueError("access denied")
        return dict(actor="one", pin=at or self.pin())

    def append(self, finding=None):
        super().append(finding)
        if self.reviewed():
            self.events[-1]["received_under"] = self.reviewed()

    def publish(self, claim, *receipts):
        change = dict(project=self.project, base=self.reviewed(), holds="Holds.", unknown="Unknown.", next="Next.",
                      claim=dict(id=claim, text="Reviewed.", scope="fixture"), evidence=[],
                      inputs=[dict(receipt=rid, disposition="incorporated", reason="Read.") for rid in receipts])
        self.events.append(dict(kind="publication", event=len(self.events)+1, revision=change["base"]+1,
                                reviewer="one", change=change))

    def native(self, command, flag, limit, *args):
        assert (command, flag) == ("changes", "--limit")
        if args[0] == "--cursor":
            _, _, first, pin = args[1].split(":", 3)
            after = int(first)
        else:
            pin = args[1]
            after = int(args[3].split(":")[-1]) if len(args) > 2 else 0
        revision, through = map(int, pin.split(":")[2:])
        end = min(after + int(limit), through)
        return dict(pin=pin, project=self.project, through=through, revision=revision,
                    after=after, after_revision=self.reviewed(after), read_through=end,
                    events=self.events[after:end],
                    next_cursor=None if end == through else f"changes:{self.reviewed(end)}:{end}:{pin}")


def answer(reply):
    """A reply without its page progress, which depends on what the view had already fetched."""
    return encode({k: v for k, v in reply.items() if k != "progress"})


class Reuse(unittest.TestCase):
    """An account may reuse what a completed read checked. It may not skip a check or change an answer."""
    write = test_participate.Participant.write
    guard = test_participate.Participant.guard
    add = test_design.History.add
    WORK = ("decoded", "indexed", "rebuilt", "reused")
    ASK = dict(op="account", question="Proceed?", history=True)
    COMPARE = dict(reports=[dict(idea="storage", state="served", by="reader", reason="The copy reopened.",
                                 source="guide", revision="r1")])
    WEIGH = dict(remaining=6, required=2, delivery=1, now="Hold until verified.",
                 alternatives={"look": dict(time=1, tradeoff="A narrower check can miss scope.")},
                 choose="look", because="Verify the affected records.", reverse="Original unavailable.")

    def setUp(self):
        with patch.object(test_participate, "Feed", Ledger):
            test_participate.Participant.setUp(self)
        # A journal records the time of each step. Hold it still so that two answers can be compared whole.
        clock = patch.object(upkeep, "clock", return_value="2030-01-01T00:00:00Z")
        clock.start()
        self.addCleanup(clock.stop)
        self.home = self.feed.view["directory"]

    def note(self, words, source, **extra):
        return self.add(dict(basis.plain(words, source, "v1"), **extra))

    def point(self, idea, passage):
        return self.add(upkeep.finding(dict(kind="observation", subjects=["design/1", "idea:" + idea],
                                            source="purpose/" + idea, revision="v1", passage=passage)))

    def history(self):
        """Two purposes, a note with a reply and a review, and a record that cannot be read. Six events."""
        self.storage = self.point("storage", "Keep an original copy.")
        self.delivery = self.point("delivery", "Send a note before the choice closes.")
        self.trial = self.note("The copy opened.", "trial")
        self.reply = self.note("The copy was stale.", "trial", relation=dict(challenges=self.trial))
        self.feed.publish("handoff", self.trial)
        self.add(basis.finding(upkeep.MARK + "bad", upkeep.SOURCE, "bad"))

    def send(self, command):
        """One request, as from a new process: a new guard and no local work left from the last."""
        vars(self.feed).pop("history_cost", None)
        self.last = participate.handle(self.guard(view=True), command)
        return self.last

    def start(self):
        reply = self.send(self.ASK)
        self.journal = reply["journal"]
        return reply

    def step(self, **args):
        reply = self.send(dict(op="account", journal=self.journal, **args))
        self.journal = reply["journal"]
        return reply

    def cost(self, *names):
        """Local work of the latest request. The host reports it beside the response, never in it."""
        return [self.feed.history_cost[k] for k in names or self.WORK]

    def store(self):
        return closing(sqlite3.connect(Path(self.home) / "design.sqlite"))

    def kept(self):
        with self.store() as db:
            tables = [name for name, in db.execute("SELECT name FROM sqlite_master WHERE name LIKE '!_%' ESCAPE '!' "
                                                   "AND type='table' ORDER BY name")]
            return {name: db.execute("SELECT * FROM " + name).fetchall() for name in tables if name != "_state"}

    def rows(self, query, directory=None):
        with closing(sqlite3.connect(Path(directory or self.home) / "design.sqlite")) as db:
            return db.execute(query).fetchall()

    def view(self, name):
        """A further private directory under the same grant. It becomes the one in use."""
        other = self.root / name
        other.mkdir(mode=0o700)
        self.feed.view["directory"] = str(other)
        return str(other)

    def nest(self, levels):
        """A marked note that declares one key and opens that many containers inside one another."""
        note = '{"keys":["upkeep:source:needle"],"other":' + "[" * (levels - 1) + "1" + "]" * (levels - 1) + "}"
        return self.add(basis.finding(upkeep.MARK + note, "other", "v1"))

    def paired(self):
        """Answer each request from this view, then from a second one that is forced to reconstruct cleanly."""
        bare = self.root / "bare"
        bare.mkdir(mode=0o700)
        work = []

        def both(op="account", **command):
            replies = []
            for directory, clean in ((self.home, False), (str(bare), True)):
                self.feed.view["directory"] = directory
                with patch.object(design_scan, "CLEAN", clean):
                    replies.append(self.send(dict(op=op, **command)))
                cost = vars(self.feed).get("history_cost")
                work.append(cost and [cost[k] for k in self.WORK])
            self.feed.view["directory"] = self.home
            # Reuse must not change one byte of an answer.
            self.assertEqual(*map(encode, replies))
            if "journal" in replies[0]:
                self.journal = replies[0]["journal"]
            return replies[0]

        return both, work

    def test_each_step_answers_as_a_clean_reconstruction_does_and_decodes_only_what_it_reaches(self):
        self.history()
        both, work = self.paired()
        first = both(**{k: v for k, v in self.ASK.items() if k != "op"})
        self.assertEqual(([c["event"] for c in first["items"]], first["gaps"]), ([1, 2], []))
        opened, = both(journal=self.journal, read=dict(route="open", receipts=[self.trial]))["originals"]
        self.assertEqual((opened["event"], opened["links"], list(opened["reviews"])), (3, [self.reply], ["handoff"]))
        before = self.journal
        compared = both(journal=before, compare_work=self.COMPARE)
        self.assertEqual((compared["work"]["unmapped"], compared["adequacy"]["reported_served"], compared["gaps"]),
                         (["delivery"], ["storage"], ["unreadable history event 6"]))
        # The same comparison from the journal it started with, then once more from the latest journal.
        self.assertEqual(encode(both(journal=before, compare_work=self.COMPARE)), encode(compared))
        self.assertEqual(both(journal=self.journal, compare_work=self.COMPARE)["work"], compared["work"])
        both(journal=self.journal, weigh=self.WEIGH)
        self.note("A later change.", "later")
        # The account still reads at its own cutoff. The refresh moves it to the new one.
        past = both(journal=self.journal, read=dict(route="source", value="trial"))
        self.assertEqual(([c["event"] for c in past["items"]], past["later"]), ([3, 4], self.feed.pin()))
        renewed = both(journal=self.journal, refresh=True)
        self.assertEqual((renewed["at"], renewed["changed_routes"], renewed["reopen"]), (self.feed.pin(), [], []))
        everything = both(journal=self.journal, read=dict(route="all"))
        self.assertEqual((everything["total"], everything["gaps"]), (6, ["Unreadable events [6]"]))
        self.assertEqual(both(journal=self.journal, compare_work=self.COMPARE)["work"], compared["work"])
        # Events decoded, events indexed, interpretations rebuilt and reused. A step that reads no history has none.
        self.assertEqual(work[0::2], [[6, 6, 0, 0], [3, 0, 0, 0], [6, 6, 1, 0], [0, 0, 0, 1], [0, 0, 0, 1], None,
                                      [2, 0, 0, 0], [6, 1, 0, 0], [7, 0, 0, 0], [7, 7, 1, 0]])
        self.assertEqual(work[1::2], [[6, 6, 0, 0], [6, 6, 0, 0], [6, 6, 0, 0], [6, 6, 0, 0], [6, 6, 0, 0], None,
                                      [6, 6, 0, 0], [7, 7, 0, 0], [7, 7, 0, 0], [7, 7, 0, 0]])

    def test_a_warm_work_comparison_decodes_no_event_and_parses_no_lookup(self):
        self.history()
        self.start()
        before = self.journal
        first = self.step(compare_work=self.COMPARE)
        cold = dict(self.feed.history_cost)
        self.assertEqual(self.cost(), [6, 6, 1, 0])
        self.assertEqual([cold[k] for k in ("lookup_bytes", "retained_writes", "unsaved")], [0, 1, 0])
        self.journal = before
        again = self.step(compare_work=self.COMPARE)
        warm = self.feed.history_cost
        self.assertEqual(encode(again), encode(first))
        self.assertEqual(self.cost(), [0, 0, 0, 1])
        self.assertEqual([warm[k] for k in ("lookup_bytes", "retained_bytes", "retained_writes", "unsaved")],
                         [0, 0, 0, 0])
        # It still checks every retained event and authenticates everything kept, used or not.
        self.assertEqual((warm["hashed"], warm["hashed_bytes"]), (6, cold["hashed_bytes"]))
        self.assertEqual(warm["reused_bytes"], cold["retained_bytes"])
        self.assertGreater(warm["checked_bytes"], warm["reused_bytes"])
        # The design reader reuses the interpretation this comparison kept, and the other way round.
        read = self.send(dict(op="design", history=True))
        self.assertEqual((self.cost(), read["gaps"]), ([0, 0, 0, 1], first["gaps"]))
        other = self.root / "other"
        other.mkdir(mode=0o700)
        self.feed.view["directory"] = str(other)
        self.send(dict(op="design", history=True))
        self.assertEqual(self.cost(), [6, 6, 1, 0])
        self.start()
        self.assertEqual(self.cost(), [6, 6, 0, 0])
        shared = self.step(compare_work=self.COMPARE)
        self.assertEqual((self.cost(), shared["work"], shared["gaps"]), ([0, 0, 0, 1], first["work"], first["gaps"]))
        # After a later event the comparison at the earlier cutoff still decodes nothing and parses no lookup.
        # The interpretation kept there shows that the cutoff names the right revision.
        self.feed.view["directory"] = self.home
        self.note("A later change.", "later")
        self.send(dict(op="design", history=True))
        self.assertEqual(self.cost(), [7, 7, 1, 0])
        self.journal = before
        earlier = self.step(compare_work=self.COMPARE)
        self.assertEqual((earlier["work"], earlier["later"], self.cost(), self.cost("lookup_bytes")),
                         (first["work"], self.feed.pin(), [0, 0, 0, 1], [0]))
        # It shows nothing about another revision at the same event.
        guard = self.guard(view=True)
        host, _ = decision_sources.prefix(guard, self.feed.pin(), True)
        self.assertEqual(len(design_scan.Prefix(guard.host, before["at"], host.events).events), 6)
        with self.assertRaisesRegex(ValueError, "wrong historical cutoff"):
            design_scan.Prefix(guard.host, f"at:{self.feed.project}:0:6", host.events)

    def test_a_successor_rechecks_an_earlier_cutoff_without_a_second_decode_or_index(self):
        self.history()
        both, work = self.paired()
        both(**{k: v for k, v in self.ASK.items() if k != "op"})
        items = both(journal=self.journal, read=dict(route="open", receipts=[self.storage, self.trial]))["originals"]
        both(journal=self.journal, weigh=self.WEIGH)
        both(journal=self.journal, assess={i["receipt"]: dict(
            by="investigator", state="support", because="Inspected at source.", checked="original",
            clause=i["value"]["passage"]) for i in items})
        action = dict(do="Keep the copy.", fallback="Wait.", reopen="A changed original.", because="Read at source.",
                      alternative="Ask again.", required=[self.storage], challenge=self.trial,
                      independent="Separate records.", watch=[dict(route="source", value="trial")],
                      tracker=dict(source="draft", revision="1", state="open"))
        offer = dict(by="investigator", actions=dict(keep=action), sources={"purpose/storage": "v1", "trial": "v1"},
                     answer="Keep the copy.\nWait.\nKeep an original copy.\nThe copy opened.")
        held = both(journal=self.journal, offer=offer)
        # The watch also matches the reply, which nobody examined, so the offer is held.
        self.assertTrue(held["hold"] and "Unexamined matches 1" in held["issues"]["keep"])
        packet, prior = held["handoff"], self.feed.pin()
        self.note("A later change.", "later")
        request = dict(handoff=packet, shown=held["owner"], history=True, sources=offer["sources"],
                       trackers=dict(keep=action["tracker"]))
        checked = both("revisit-account", **request)
        self.assertEqual((checked["before"], checked["at"], checked["reopen"]), (prior, self.feed.pin(), ["keep"]))
        self.assertEqual(work[0::2], [[6, 6, 0, 0], [4, 0, 0, 0], None, None, [2, 0, 0, 0], [5, 1, 0, 0]])
        # A clean reconstruction decodes the seven events once and indexes both cutoffs, seven events and six.
        self.assertEqual(work[1::2], [[6, 6, 0, 0], [6, 6, 0, 0], None, None, [6, 6, 0, 0], [7, 13, 0, 0]])
        # The handoff is untrusted. A cutoff that names the wrong revision is refused either way.
        for clean in (False, True):
            for wrong in ("0:6", "2:6", "0:7"):
                forged = dict(packet, at=f"at:{self.feed.project}:{wrong}")
                with self.subTest(clean=clean, wrong=wrong), patch.object(design_scan, "CLEAN", clean), \
                        self.assertRaisesRegex(ValueError, "wrong historical cutoff"):
                    self.send(dict(request, op="revisit-account", handoff=forged))

    def test_a_route_that_found_nothing_finds_a_later_record_and_an_earlier_cutoff_still_does_not(self):
        self.history()
        both, work = self.paired()
        both(**{k: v for k, v in self.ASK.items() if k != "op"})
        route = dict(route="source", value="later")
        self.assertEqual(both(journal=self.journal, read=route)["total"], 0)
        early = self.journal
        later = self.note("A later change.", "later")
        self.assertEqual(both(journal=self.journal, refresh=True)["changed_routes"], [route])
        self.assertEqual([c["receipt"] for c in both(journal=self.journal, read=route)["items"]], [later])
        # The kept lookup now reaches the later record. A read at the earlier cutoff must not.
        past = both(journal=early, read=route)
        self.assertEqual((past["total"], past["later"]), (0, self.feed.pin()))
        self.assertEqual(work[0::2], [[6, 6, 0, 0], [0, 0, 0, 0], [3, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 0]])
        self.assertEqual(work[1::2], [[6, 6, 0, 0], [6, 6, 0, 0], [7, 7, 0, 0], [7, 7, 0, 0], [6, 6, 0, 0]])

    def test_the_prefix_over_checked_history_reads_as_the_complete_one_does(self):
        self.history()
        self.start()
        self.note("A later design change.", "later")
        at, early = self.feed.pin(), self.feed.pin(6)
        seeds = {"term:upkeep:subject:design/1", "term:upkeep:word:design", "word:design"}
        groups = [seeds, {"word:copy", "term:upkeep:word:copy"}, {"receipt:" + self.trial}, {"claim:handoff"},
                  {"source:knowledge/upkeep", "source:trial"}, {"reply:" + self.trial, "review:" + self.trial},
                  {"absent"}, set()]
        # Complete indexes over the fixture's own events, built before this read has any local work to count.
        vars(self.feed).pop("history_cost", None)
        whole, past = (design_scan.Prefix(self.feed, pin, self.feed.events) for pin in (at, early))
        guard = self.guard(view=True)
        host, progress = decision_sources.prefix(guard, at, True)
        # The one arrival was decoded and indexed. The lookup kept for the first six events supplied the rest.
        self.assertEqual((progress["added"], self.cost()), (1, [1, 1, 0, 0]))
        # The successor check builds an earlier cutoff in exactly this way.
        old = design_scan.Prefix(guard.host, early, host.events)
        for mine, full in ((host, whole), (old, past)):
            with self.subTest(pin=full.pin):
                self.assertEqual((mine.pin, len(mine.events), mine.gaps), (full.pin, len(full.events), full.gaps))
                self.assertEqual({key: set(found) for key, found in mine.index.items()}, dict(full.index))
                for keys in groups:
                    for follow in (False, True):
                        self.assertEqual(mine.read(mine.pin, keys, follow=follow),
                                         full.read(full.pin, keys, follow=follow))
                self.assertEqual(mine.trace(set(seeds)), full.trace(set(seeds)))
                self.assertEqual(list(mine.originals.items()), list(full.originals.items()))
                self.assertEqual((list(mine.events), mine.events[2], mine.events[-1], mine.events[1:4:2]),
                                 (full.events, full.events[2], full.events[-1], full.events[1:4:2]))
        self.assertEqual(host.gaps, ["unreadable history event 6"])
        # Plain words and upkeep words reach their records in event order, as exact originals.
        words = host.read(at, {"word:copy", "term:upkeep:word:copy"})["reports"]
        self.assertEqual([row["event"] for row in words], [1, 3, 4])
        self.assertEqual(words[1], {k: v for k, v in self.feed.events[2].items() if k != "kind"})
        thread = host.read(at, {"receipt:" + self.trial}, follow=True)
        self.assertEqual([[row["event"] for row in thread[k]] for k in ("reports", "history")], [[3, 4], [5]])
        self.assertEqual([row["event"] for row in host.read(at, {"word:design"})["reports"]], [7])
        self.assertEqual(old.read(early, {"word:design"}), dict(reports=[], history=[]))
        # Every event was decoded once by now, and no complete index was built.
        self.assertEqual(self.cost(), [7, 1, 0, 0])
        with patch.object(design_scan, "CLEAN", True):
            clean, _ = decision_sources.prefix(self.guard(view=True), at, True)
        self.assertEqual((clean.history, clean.events, self.cost()), (None, self.feed.events, [7, 7, 0, 0]))

    def test_a_kept_lookup_must_authenticate_while_absence_only_rebuilds(self):
        self.history()
        first = self.start()
        self.assertEqual(self.cost(), [6, 6, 0, 0])
        with self.store() as db:
            (through, runtime, seal, body), = db.execute("SELECT through, runtime, seal, body FROM _lookup")
        self.assertEqual((through, runtime), (6, design_scan.RUNTIME))
        self.assertIn("word:copy", body)

        def put(**columns):
            with self.store() as db, db:
                for name, value in columns.items():
                    db.execute("UPDATE _lookup SET " + name + "=?", (value,))

        def refused():
            # The design reader never uses the lookup. It still refuses while the lookup fails its seal.
            for read in (self.ASK, dict(op="design", history=True)):
                with self.assertRaisesRegex(ValueError, "damaged"):
                    self.send(read)

        for change in (dict(body=body.replace("word:copy", "word:cope")), dict(body=body + " "),
                       dict(seal="0" * 64), dict(seal=None), dict(through=1), dict(through=99)):
            with self.subTest(change=sorted(change)):
                put(**change)
                refused()
                put(through=through, seal=seal, body=body)
        with self.store() as db, db:
            db.execute("INSERT INTO _lookup SELECT 2, through, runtime, seal, body FROM _lookup")
        refused()
        with self.store() as db, db:
            db.execute("DELETE FROM _lookup WHERE slot=2")
        self.assertEqual((answer(self.start()), self.cost()), (answer(first), [2, 0, 0, 0]))
        self.assertEqual(self.cost("checked_bytes", "lookup_bytes"), [len(body.encode())] * 2)
        # A legitimate absence or another runtime rebuilds and says so.
        with self.store() as db, db:
            db.execute("DELETE FROM _lookup")
        self.assertEqual((answer(self.start()), self.cost()), (answer(first), [6, 6, 0, 0]))
        with patch.object(design_scan, "RUNTIME", "another runtime"):
            self.assertEqual((answer(self.start()), self.cost()), (answer(first), [6, 6, 0, 0]))
        with self.store() as db:
            self.assertEqual(db.execute("SELECT slot, through, runtime FROM _lookup").fetchall(),
                             [(1, 6, "another runtime")])
        self.assertEqual((answer(self.start()), self.cost()), (answer(first), [6, 6, 0, 0]))
        self.assertEqual((answer(self.start()), self.cost()), (answer(first), [2, 0, 0, 0]))

    def test_a_forced_clean_read_uses_and_changes_nothing_kept(self):
        self.history()
        first = self.start()
        self.step(compare_work=self.COMPARE)
        kept = self.kept()
        self.assertEqual([len(kept[name]) for name in ("_lookup", "_readings")], [1, 1])
        with patch.object(design_scan, "CLEAN", True):
            self.assertEqual(answer(self.start()), answer(first))
            self.assertEqual(self.cost("decoded", "indexed", "checked_bytes", "lookup_bytes", "retained_writes"),
                             [6, 6, 0, 0, 0])
            self.step(compare_work=self.COMPARE)
            self.assertEqual(self.cost("decoded", "indexed", "rebuilt", "reused", "retained_writes"),
                             [6, 6, 0, 0, 0])
        self.assertEqual(self.kept(), kept)

    def test_a_full_private_file_costs_no_answer_and_the_lookup_is_kept_once_there_is_room(self):
        self.note("design quota trial", "quota")
        with patch.object(design_scan, "CLEAN", True):
            clean = answer(self.start())
        hold = design_scan.History.hold

        def full(*args):
            # Only the save meets the limit: the file may not grow past the size its committed page left it.
            with patch.object(design_scan.p, "store", test_design.capped):
                return hold(*args)

        with patch.object(design_scan.History, "hold", full):
            for _ in range(2):
                self.assertEqual((answer(self.start()), self.cost(), self.cost("unsaved", "retained_writes")),
                                 (clean, [1, 1, 0, 0], [1, 0]))
        self.assertEqual(self.kept(), {})
        # With room again the next read keeps the lookup, and the one after uses it.
        self.assertEqual((answer(self.start()), self.cost(), self.cost("unsaved", "retained_writes")),
                         (clean, [1, 1, 0, 0], [0, 1]))
        self.assertEqual((answer(self.start()), self.cost(), self.cost("unsaved", "retained_writes")),
                         (clean, [1, 0, 0, 0], [0, 0]))

    def test_a_declined_save_excuses_no_other_failure(self):
        """Only keeping is optional. While it fails, authority, view, history and page commits are still required."""
        self.history()
        first = self.start()
        with self.store() as db, db:
            db.execute("CREATE TRIGGER unwritable BEFORE INSERT ON _lookup "
                       "BEGIN SELECT RAISE(ABORT, 'unwritable'); END")
            db.execute("DELETE FROM _lookup")
        # Each read rebuilds the lookup it could not keep, and answers as before.
        for _ in range(2):
            self.assertEqual((answer(self.start()), self.cost(), self.cost("unsaved", "retained_writes")),
                             (answer(first), [6, 6, 0, 0], [1, 0]))
        # A new event is still committed with its page, and the account reads it.
        later = self.note("A later design change.", "later")
        grown = self.start()
        self.assertEqual((grown["progress"]["added"], [c["receipt"] for c in grown["items"]][-1], self.cost(),
                          self.cost("unsaved")), (1, later, [7, 7, 0, 0], [1]))
        self.assertEqual(self.kept(), dict(_lookup=[]))
        guard = self.guard(view=True)
        keys = design_scan.entry

        def revoke(row):
            found = keys(row)
            self.write(self.access, dict(guard.grant, until="2001-01-01T00:00:00Z"))
            return found

        def move(row):
            found = keys(row)
            self.feed.view["generation"] = "2"
            return found

        # The save fails first each time. A revoked grant and a changed view still refuse the read.
        with patch.object(design_scan, "entry", revoke), self.assertRaisesRegex(ValueError, "external grant"):
            participate.handle(guard, self.ASK)
        with patch.object(design_scan, "entry", move), self.assertRaisesRegex(ValueError, "grant changed"):
            self.send(self.ASK)
        self.feed.view["generation"] = "1"
        # Damaged history is refused before any save.
        with self.store() as db, db:
            raw, = db.execute("SELECT raw FROM events WHERE event=3").fetchone()
            db.execute("UPDATE events SET raw=? WHERE event=3", (raw.replace("The copy", "the copy"),))
        with self.assertRaisesRegex(ValueError, "damaged"):
            self.send(self.ASK)
        with self.store() as db, db:
            db.execute("UPDATE events SET raw=? WHERE event=3", (raw,))
        # A lookup table that cannot be read is no failed save. It stops the read.
        with self.store() as db, db:
            db.execute("DROP TABLE _lookup")
            db.execute("CREATE TABLE _lookup(elsewhere)")
        with self.assertRaises(sqlite3.OperationalError):
            self.send(self.ASK)
        with self.store() as db, db:
            db.execute("DROP TABLE _lookup")
        # Without the obstacle the next read keeps the lookup, and the one after uses it.
        self.assertEqual((answer(self.start()), self.cost(), self.cost("unsaved", "retained_writes")),
                         (answer(grown), [7, 7, 0, 0], [0, 1]))
        self.assertEqual((answer(self.start()), self.cost()), (answer(grown), [3, 0, 0, 0]))

    def test_a_failed_page_keeps_nothing_and_the_retry_builds_the_lookup(self):
        self.history()
        with patch.object(self.feed, "native", side_effect=ValueError("page lost")):
            hold = self.send(self.ASK)
        self.assertTrue(hold["hold"] and hold["progress"]["failed"])
        self.assertEqual((hold["retry"], hold["next"]), (dict(self.ASK, at=self.feed.pin()), None))
        # An unfinished prefix did no local work. These zeros are counts.
        self.assertEqual(self.feed.history_cost, dict.fromkeys(design_scan.COSTS, 0))
        with self.store() as db:
            self.assertEqual(db.execute("SELECT count(*) FROM sqlite_master").fetchall(), [(0,)])
        done = self.send(hold["retry"])
        self.assertEqual((done["total"], self.cost(), len(self.kept()["_lookup"])), (2, [6, 6, 0, 0], 1))

    def test_one_lookup_and_two_interpretations_are_kept_however_many_cutoffs_are_read(self):
        self.history()
        journals = []
        for n in range(4):
            self.note("Arrival " + str(n), "arrivals")
            self.start()
            journals.append(self.journal)
            # Only the arrival is decoded and indexed for the lookup. The purposes read decodes its two records.
            self.assertEqual((self.cost(), self.cost("retained_writes")), ([3, 1, 0, 0] if n else [7, 7, 0, 0], [1]))
            self.step(compare_work=self.COMPARE)
            self.assertEqual(self.cost(), [7 + n, 7 + n, 1, 0])
        with self.store() as db:
            self.assertEqual(db.execute("SELECT slot, through FROM _lookup").fetchall(), [(1, 10)])
            self.assertEqual(db.execute("SELECT through FROM _readings ORDER BY through").fetchall(), [(9,), (10,)])
        # A replay at an earlier cutoff still makes room among cutoffs that the lookup covers and vouches for.
        self.journal = journals[0]
        self.step(compare_work=self.COMPARE)
        self.assertEqual((self.cost(), self.rows("SELECT through FROM _readings ORDER BY through")),
                         ([7, 7, 1, 0], [(7,), (10,)]))

    def test_a_lookup_out_of_its_slot_refuses_the_first_read_and_nothing_is_added(self):
        self.history()
        first = self.start()
        reads = (self.ASK, dict(op="design", history=True))

        def move(slot):
            with self.store() as db, db:
                db.execute("UPDATE _lookup SET slot=?", (slot,))

        for slot in (2, 0, -1):
            move(slot)
            kept = self.kept()
            for runtime in (design_scan.RUNTIME, "another runtime"):
                for read in reads:
                    # Whichever runtime kept the row, and whether or not the read would use a lookup.
                    with self.subTest(slot=slot, op=read["op"], same=runtime == design_scan.RUNTIME), \
                            patch.object(design_scan, "RUNTIME", runtime), \
                            self.assertRaisesRegex(ValueError, "damaged"):
                        self.send(read)
            self.assertEqual(self.kept(), kept)
        # An arrival is committed with its page. The read still refuses, and no second row is added.
        self.note("Unrelated", "other")
        for read in reads:
            with self.assertRaisesRegex(ValueError, "damaged"):
                self.send(read)
        self.assertEqual(self.kept(), kept)
        # Back in its slot the same row authenticates and takes the arrival.
        move(1)
        grown = self.start()
        self.assertEqual((grown["progress"]["added"], grown["total"], self.cost(), self.cost("retained_writes")),
                         (0, first["total"], [3, 1, 0, 0], [1]))
        self.assertEqual(self.rows("SELECT slot, through FROM _lookup"), [(1, 7)])

    def test_a_lookup_table_without_its_key_refuses_the_save_that_would_add_a_second_row(self):
        self.history()
        first = self.start()
        with self.store() as db, db:
            row, = db.execute("SELECT * FROM _lookup")
            db.execute("DROP TABLE _lookup")
            db.execute("CREATE TABLE _lookup(slot, through, runtime, seal, body)")
            db.execute("INSERT INTO _lookup VALUES (?,?,?,?,?)", row)
        # The one row is in its slot and authenticates, so a read that adds nothing answers.
        self.assertEqual((answer(self.start()), self.cost()), (answer(first), [2, 0, 0, 0]))
        self.note("Unrelated", "other")
        for _ in range(2):
            # The save would leave two rows. That is damage and no declined write, so it stops the read.
            with self.assertRaisesRegex(ValueError, "damaged"):
                self.start()
            self.assertEqual(self.kept(), dict(_lookup=[row]))

    def test_an_insert_that_the_file_takes_without_writing_a_row_counts_as_unsaved(self):
        self.history()
        self.start()
        first = self.step(compare_work=self.COMPARE)
        kept = self.kept()
        self.assertEqual(sorted(kept), ["_lookup", "_readings"])
        with self.store() as db, db:
            for table in kept:
                db.execute("CREATE TRIGGER quiet" + table + " BEFORE INSERT ON " + table +
                           " BEGIN SELECT RAISE(IGNORE); END")
        self.note("Unrelated", "other")
        with patch.object(design_scan, "CLEAN", True):
            clean = answer(self.start())
        saved = ("unsaved", "retained_writes", "retained_bytes")
        for _ in range(2):
            self.assertEqual((answer(self.start()), self.cost(), self.cost(*saved)), (clean, [3, 1, 0, 0], [1, 0, 0]))
        # Neither the lookup nor the interpretation at the new cutoff was written, and each says so.
        again = self.step(compare_work=self.COMPARE)
        self.assertEqual((again["work"], self.cost(), self.cost(*saved)), (first["work"], [7, 8, 1, 0], [2, 0, 0]))
        self.assertEqual(self.kept(), kept)
        with self.store() as db, db:
            for table in kept:
                db.execute("DROP TRIGGER quiet" + table)
        self.assertEqual((answer(self.start()), self.cost(), self.cost(*saved)[:2]), (clean, [3, 1, 0, 0], [0, 1]))
        self.assertEqual((answer(self.start()), self.cost(), self.cost(*saved)), (clean, [2, 0, 0, 0], [0, 0, 0]))

    def test_a_prefix_needs_no_measurement_and_a_measured_read_still_counts_its_index(self):
        self.history()
        self.start()
        pin, events = self.feed.pin(), self.feed.events
        measured = design_scan.Prefix(self.feed, pin, events)
        # Six events entered in the lookup by that read, and six in the complete index built here.
        self.assertEqual(self.cost("indexed"), [12])
        for host in (Mock(project=self.feed.project), SimpleNamespace(project=self.feed.project)):
            with self.subTest(host=type(host).__name__):
                bare = design_scan.Prefix(host, pin, events)
                self.assertEqual((bare.index, bare.gaps, bare.read(pin, {"word:copy"})),
                                 (measured.index, measured.gaps, measured.read(pin, {"word:copy"})))
        self.assertEqual(self.cost("indexed"), [12])
        # What a prefix requires of its cutoff does not depend on the host either.
        with self.assertRaisesRegex(ValueError, "wrong historical cutoff"):
            design_scan.Prefix(Mock(project=self.feed.project), f"at:{self.feed.project}:0:6", events)

    def test_a_declared_key_that_is_no_valid_text_is_kept_as_bytes_and_read_back_exactly(self):
        """An unsupported declaration can still declare a key, and that key can hold half of a surrogate pair."""
        self.history()
        self.start()
        self.assertEqual(self.rows("SELECT typeof(body) FROM _lookup"), [("text",)])
        odd = "term:\ud800"
        self.add(basis.finding(upkeep.MARK + r'{"keys":["\ud800"]}', upkeep.SOURCE, "bad"))
        with patch.object(design_scan, "CLEAN", True):
            clean = answer(self.start())
        # The first read to index the record keeps the lookup, and the next two use it.
        for cost in ([3, 1, 0, 0], [2, 0, 0, 0], [2, 0, 0, 0]):
            self.assertEqual((answer(self.start()), self.cost(), self.cost("unsaved")), (clean, cost, [0]))
        (kind, through, body), = self.rows("SELECT typeof(body), through, body FROM _lookup")
        self.assertEqual((kind, through, self.cost("checked_bytes", "lookup_bytes")), ("blob", 7, [len(body)] * 2))
        # A later record, and one the lookup leaves out, so that the kept bytes begin with the line that lists it.
        self.note("A later change.", "later")
        self.nest(design_scan.DEPTH + 1)
        at = self.feed.pin()
        vars(self.feed).pop("history_cost", None)
        whole, then, before = (design_scan.Prefix(self.feed, pin, self.feed.events)
                               for pin in (at, self.feed.pin(7), self.feed.pin(6)))
        guard = self.guard(view=True)
        host, _ = decision_sources.prefix(guard, at, True)
        for mine, full in ((host, whole), (design_scan.Prefix(guard.host, then.pin, host.events), then),
                           (design_scan.Prefix(guard.host, before.pin, host.events), before)):
            with self.subTest(pin=full.pin):
                self.assertEqual({key: set(found) for key, found in mine.index.items()}, dict(full.index))
                self.assertEqual((mine.gaps, mine.read(mine.pin, {odd}), list(mine.originals.items())),
                                 (full.gaps, full.read(full.pin, {odd}), list(full.originals.items())))
        self.assertEqual(host.gaps, ["unreadable history event 6", "unreadable history event 7"])
        self.assertEqual(host.read(at, {odd})["reports"],
                         [{k: v for k, v in self.feed.events[6].items() if k != "kind"}])
        self.assertEqual(before.read(before.pin, {odd}), dict(reports=[], history=[]))
        (kind, through, body), = self.rows("SELECT typeof(body), through, body FROM _lookup")
        self.assertEqual((kind, through, body[:4]), ("blob", 9, b"[9]\n"))
        self.assertIn(odd.encode(errors="surrogatepass"), body)

    def test_a_declaration_nested_past_the_limit_is_read_by_each_request_and_the_rest_is_reused(self):
        """The limit bounds what is reused. Both notes are valid to record, and both are found."""
        self.history()
        both, work = self.paired()
        ask = {k: v for k, v in self.ASK.items() if k != "op"}
        route = dict(route="source", value="needle")
        both(**ask)
        early = self.journal
        compared = both(journal=early, compare_work=self.COMPARE)
        # Nested as far as the limit allows. The lookup takes it in like any other record.
        within = self.nest(design_scan.DEPTH)
        both(**ask)
        self.assertEqual([c["receipt"] for c in both(journal=self.journal, read=route)["items"]], [within])
        self.assertEqual(self.rows("SELECT through, substr(body, 1, 1) FROM _lookup"), [(7, "{")])
        # One level further. The lookup lists it and leaves it out, and each request reads it.
        beyond = self.nest(design_scan.DEPTH + 1)
        both(**ask)
        found = both(journal=self.journal, read=route)
        self.assertEqual(([c["receipt"] for c in found["items"]], found["total"]), ([within, beyond], 2))
        head = self.journal
        again = both(journal=head, compare_work=self.COMPARE)
        self.assertEqual((again["work"], again["gaps"]), (compared["work"], ["unreadable history event 6"]))
        self.assertEqual(both(journal=head, compare_work=self.COMPARE)["work"], again["work"])
        self.assertEqual(self.rows("SELECT through, substr(body, 1, 4) FROM _lookup"), [(8, "[8]\n")])
        # No interpretation is kept at a cutoff that holds the record. The earlier one stays.
        self.assertEqual(self.rows("SELECT through FROM _readings"), [(6,)])
        # After growth the new record is added to the lookup, which reaches past the one it left out.
        self.note("A later change.", "later")
        both(**ask)
        both(journal=self.journal, read=route)
        latest = self.journal
        self.assertEqual(self.rows("SELECT through, substr(body, 1, 4) FROM _lookup"), [(9, "[8]\n")])
        # A replay before the record reuses the lookup and the interpretation kept at its cutoff.
        past = both(journal=early, read=route)
        self.assertEqual((past["total"], past["later"]), (0, self.feed.pin()))
        self.assertEqual(both(journal=early, compare_work=self.COMPARE)["work"], compared["work"])
        # The design reader keeps no interpretation where the record is in range either. It reconstructs
        # on each read, as a clean reconstruction does. An investigation at that cutoff still computes its own.
        both("design", history=True)
        both("design", history=True)
        both(journal=latest, compare_work=self.COMPARE)
        self.assertEqual(self.rows("SELECT through FROM _readings ORDER BY through"), [(6,)])
        # Before the record the design reader reuses what is kept, as before.
        both("design", history=True, at=early["at"])
        # Events decoded, events indexed, interpretations rebuilt and reused, for each request in turn.
        self.assertEqual(work[0::2], [[6, 6, 0, 0], [6, 6, 1, 0], [3, 1, 0, 0], [1, 0, 0, 0], [3, 1, 0, 0],
                                      [2, 1, 0, 0], [3, 1, 0, 0], [3, 1, 0, 0], [4, 2, 0, 0], [2, 1, 0, 0],
                                      [0, 0, 0, 0], [0, 0, 0, 1], [9, 9, 1, 0], [9, 9, 1, 0], [3, 1, 0, 0],
                                      [0, 0, 0, 1]])
        self.assertEqual(work[1::2], [[6, 6, 0, 0], [6, 6, 0, 0], [7, 7, 0, 0], [7, 7, 0, 0], [8, 8, 0, 0],
                                      [8, 8, 0, 0], [8, 8, 0, 0], [8, 8, 0, 0], [9, 9, 0, 0], [9, 9, 0, 0],
                                      [6, 6, 0, 0], [6, 6, 0, 0], [9, 9, 1, 0], [9, 9, 1, 0], [9, 9, 0, 0],
                                      [6, 6, 1, 0]])

    def test_notes_nested_as_deep_as_the_interpreter_allows_read_alike_with_and_without_reuse(self):
        """Whether such a note parses depends on the stack its reader has left. Span the depths at
        which that changes under this harness, whatever they are, and read in both orders."""
        self.point("storage", "Keep an original copy.")
        self.start()
        top = sys.getrecursionlimit()
        for levels in range(max(design_scan.DEPTH + 2, top - 128), top):
            self.nest(levels)
        total = len(self.feed.events)

        def journey(directory, clean=False, design_first=False, frames=0):
            if frames:
                # The same requests through an entry that reaches the reader one frame deeper.
                return journey(directory, clean, design_first, frames - 1)
            self.feed.view["directory"] = directory
            replies = []
            with patch.object(design_scan, "CLEAN", clean):
                if design_first:
                    replies.append(self.send(dict(op="design", history=True)))
                replies.append(self.start())
                replies.append(self.step(read=dict(route="source", value="needle", limit=64)))
                replies.append(self.step(compare_work=self.COMPARE))
                replies.append(self.send(dict(op="design", history=True)))
            return [answer(reply) for reply in replies]

        forced, cold, reverse = (self.view(name) for name in ("forced", "cold", "reverse"))
        expected = journey(forced, clean=True)
        # A fresh view, that view again, and the view that kept a lookup before the notes arrived.
        for directory in (cold, cold, self.home):
            with self.subTest(view=Path(directory).name):
                self.assertEqual(journey(directory), expected)
        first, *rest = journey(reverse, design_first=True)
        self.assertEqual((first, rest), (expected[-1], expected))
        # Through an entry two frames deeper: on a view the first entry has read, then on a fresh one, which
        # the first entry reads afterwards. Whichever came first, each answers as a clean reconstruction
        # through the same entry does. What the two entries make of these notes may or may not differ.
        far = self.view("far")
        deeper = journey(forced, clean=True, frames=2)
        for directory in (cold, far):
            with self.subTest(view=Path(directory).name, frames=2):
                self.assertEqual(journey(directory, frames=2), deeper)
        for directory in (far, cold):
            with self.subTest(view=Path(directory).name, frames=0):
                self.assertEqual(journey(directory), expected)
        for directory in (cold, self.home, reverse, far):
            with self.subTest(kept=Path(directory).name):
                # The lookup reaches every event and lists every note. Neither reader kept an interpretation.
                (through, body), = self.rows("SELECT through, body FROM _lookup", directory)
                self.assertEqual((through, json.loads(body.partition("\n")[0])), (total, list(range(2, total + 1))))
                self.assertEqual(self.rows("SELECT name FROM sqlite_master WHERE name='_readings'", directory), [])
        # Each request reads every one of those notes again, and the counts say so.
        self.feed.view["directory"] = self.home
        self.start()
        self.assertEqual(self.cost(), [total, total - 1, 0, 0])

    def test_what_an_exhausted_stack_decided_is_not_entered_in_the_lookup_or_kept_by_either_reader(self):
        self.history()
        with patch.object(design_scan, "CLEAN", True):
            clean = answer(self.start())
        keys = design_scan.receipt_keys

        def short(row):
            # Stands in for a read whose stack runs out on one event.
            if row["event"] == 3:
                raise RecursionError("stack")
            return keys(row)

        with patch.object(design_scan, "receipt_keys", short):
            # The lookup stops before the event. This read reconstructs from the events, and counts both.
            self.assertEqual((answer(self.start()), self.cost()), (clean, [6, 8, 0, 0]))
            self.assertEqual(self.rows("SELECT through FROM _lookup"), [(2,)])
            starved = self.step(compare_work=self.COMPARE)
            self.assertEqual((starved["gaps"], self.cost()),
                             (["unreadable history event 3", "unreadable history event 6"], [6, 6, 0, 0]))
        # With room again the lookup takes the event in, and the event is read.
        self.assertEqual((answer(self.start()), self.cost()), (clean, [6, 4, 0, 0]))
        self.assertEqual(self.rows("SELECT through, substr(body, 1, 1) FROM _lookup"), [(6, "{")])
        with patch.object(design_scan, "receipt_keys", short):
            # The lookup is complete now. The interpretation this read builds is still not kept.
            again = self.step(compare_work=self.COMPARE)
            self.assertEqual((again["gaps"], self.cost()), (starved["gaps"], [6, 6, 1, 0]))
            # Nor is the one a design read builds while its own stack runs out.
            read = self.send(dict(op="design", history=True))
            self.assertEqual((read["gaps"], self.cost()), (starved["gaps"], [6, 6, 1, 0]))
        self.assertNotIn("_readings", self.kept())
        compared = self.step(compare_work=self.COMPARE)
        self.assertEqual((compared["gaps"], self.cost()), (["unreadable history event 6"], [6, 6, 1, 0]))
        self.step(compare_work=self.COMPARE)
        self.assertEqual(self.cost(), [0, 0, 0, 1])

    def test_an_investigation_displaces_no_interpretation_at_a_cutoff_its_lookup_cannot_vouch_for(self):
        """A view can hold interpretations that a reader without the limit kept where a record nested past it
        is in range. A stand-in keeps two. They are still authenticated, and neither reader uses them."""
        self.history()
        self.start()
        early = self.journal
        other = self.view("other")
        self.nest(design_scan.DEPTH + 1)
        design = dict(op="design", history=True)
        with patch.object(design_scan, "DEPTH", sys.maxsize):
            seen = self.send(design)
            self.note("A later change.", "later")
            self.send(design)
        kept = self.rows("SELECT through FROM _readings ORDER BY through", other)
        self.assertEqual(kept, [(7,), (8,)])
        # A replay at the earlier cutoff finds no lookup on this view, so it cannot tell what those cutoffs hold.
        self.journal = early
        for cost, writes in (([6, 12, 1, 0], [1]), ([6, 6, 1, 0], [0])):
            replay = self.step(compare_work=self.COMPARE)
            self.assertEqual((replay["gaps"], self.cost(), self.cost("retained_writes"), self.cost("unsaved")),
                             (["unreadable history event 6"], cost, writes, [0]))
        self.assertEqual(self.rows("SELECT through FROM _readings ORDER BY through", other), kept)
        # Once its lookup reaches them it knows both hold the record, and still displaces neither.
        self.start()
        self.assertEqual(self.cost(), [4, 2, 0, 0])
        self.journal = replay["journal"]
        self.step(compare_work=self.COMPARE)
        self.assertEqual((self.cost(), self.rows("SELECT through FROM _readings ORDER BY through", other)),
                         ([6, 6, 1, 0], kept))
        # The design reader uses neither. It reconstructs the cutoff it reads and the one it compares with,
        # answers as a clean reconstruction does, and leaves both rows as they were.
        recheck = dict(design, before=seen["ref"])
        with patch.object(design_scan, "CLEAN", True):
            clean = answer(self.send(recheck))
        for _ in range(2):
            self.assertEqual((answer(self.send(recheck)), self.cost()), (clean, [8, 15, 2, 0]))
        self.assertEqual(self.rows("SELECT through FROM _readings ORDER BY through", other), kept)
        # Unused, they are still authenticated. While one fails its seal, every history read is refused.
        with closing(sqlite3.connect(Path(other) / "design.sqlite")) as db, db:
            db.execute("UPDATE _readings SET body=body || ' ' WHERE through=8")
        for read in (design, recheck, self.ASK):
            with self.subTest(read=sorted(read)), self.assertRaisesRegex(ValueError, "damaged"):
                self.send(read)

    def test_each_entry_makes_its_own_reading_of_a_note_at_the_edge_of_its_stack_and_none_is_kept(self):
        """Two entries reach the reader at different depths, and what a rebuild makes of a note at the edge
        of the stack depends on the frame it runs in. A stand-in fails each of two notes wherever it is read
        deeper than that note allows: the nearer entry reads both and the farther one, two frames on, neither."""
        self.point("storage", "Keep an original copy.")
        start = self.feed.pin()
        for _ in range(2):
            self.nest(design_scan.DEPTH + 1)
        keys, seen, room = design_scan.receipt_keys, [], {}

        def edge(row):
            if row["event"] in (2, 3):
                frame, depth = sys._getframe(), 0
                while frame:
                    frame, depth = frame.f_back, depth + 1
                seen.append(depth)
                if depth > room.get(row["event"], depth):
                    raise RecursionError("stack")
            return keys(row)

        stand = patch.object(design_scan, "receipt_keys", edge)
        stand.start()
        self.addCleanup(stand.stop)
        forced, near, far = (self.view(name) for name in ("forced", "near", "far"))

        def enter(frames, command):
            """One request through an entry that reaches the reader that many frames deeper."""
            return enter(frames - 1, command) if frames else self.send(command)

        def both(view, frames, command, refused=None):
            """The request on a view forced to reconstruct, then on the given one. Both answer alike."""
            replies = []
            for directory, clean in ((forced, True), (view, False)):
                self.feed.view["directory"] = directory
                with patch.object(design_scan, "CLEAN", clean):
                    if refused:
                        with self.assertRaisesRegex(ValueError, refused):
                            enter(frames, command)
                    else:
                        replies.append(enter(frames, command))
            if not refused:
                self.assertEqual(*map(answer, replies))
                return replies[1]

        design = dict(op="design", history=True)
        both(self.view("scratch"), 0, design)
        room.update({2: seen[-1], 3: seen[-1] + 1})
        # Each entry first reads a view of its own. One frame on, a third makes a third reading.
        mine, theirs = both(near, 0, design), both(far, 2, design)
        self.assertEqual((mine["gaps"], both(near, 1, design)["gaps"], theirs["gaps"]),
                         ([], ["unreadable history event 2"],
                          ["unreadable history event 2", "unreadable history event 3"]))
        # Compared with its own cutoff, a read reconstructs that cutoff once more in the same frame.
        same = both(near, 0, mine["recheck"])
        self.assertEqual((same["changes"]["earlier_gaps"], set(seen[-4:]), self.cost("rebuilt", "reused")),
                         ([], {room[2]}, [2, 0]))
        for n in (4, 5):
            self.note("Unrelated " + str(n), "other")
        # The nearer entry first. After two arrivals its recheck finds the inventory it saved, before and
        # after an investigation on the same view, and a direct replay makes the same of the earlier cutoff.
        again = both(near, 0, mine["recheck"])
        self.assertEqual((again["changes"]["earlier_gaps"], again["gaps"], self.cost("rebuilt", "reused")),
                         ([], [], [2, 0]))
        self.start()
        self.step(compare_work=self.COMPARE)
        self.assertEqual(answer(both(near, 0, mine["recheck"])), answer(again))
        self.assertEqual(both(near, 0, dict(design, at=mine["at"]))["inventory"], mine["inventory"])
        # The farther entry then makes its own reading of the new cutoff. It cannot reproduce the inventory
        # the nearer one saved, so that reference holds. The hold changes no later replay through either.
        self.assertEqual(both(near, 2, design)["gaps"], theirs["gaps"])
        for _ in range(2):
            both(near, 2, mine["recheck"], refused="old history changed")
            self.assertEqual(both(near, 0, dict(design, at=mine["at"]))["inventory"], mine["inventory"])
            self.assertEqual(both(near, 2, dict(design, at=mine["at"]))["inventory"], theirs["inventory"])
        # The farther entry first, on its own view. The nearer one cannot reproduce what that one saved, and
        # reads both cutoffs as it reads them on any view.
        for _ in range(2):
            both(far, 0, theirs["recheck"], refused="old history changed")
            self.assertEqual(both(far, 0, dict(design, at=theirs["at"]))["inventory"], mine["inventory"])
        self.assertEqual(both(far, 0, design)["gaps"], [])
        # The entry that saved the reference still finds its inventory, twice, and replays it.
        for _ in range(2):
            found = both(far, 2, theirs["recheck"])
            self.assertEqual((found["changes"]["earlier_gaps"], found["gaps"], self.cost("rebuilt", "reused")),
                             (theirs["gaps"], theirs["gaps"], [2, 0]))
        self.assertEqual(both(far, 2, dict(design, at=theirs["at"]))["inventory"], theirs["inventory"])
        # Neither view kept an interpretation at a cutoff that holds the notes.
        for view in (near, far):
            self.assertEqual(self.rows("SELECT name FROM sqlite_master WHERE name='_readings'", view), [])
        # Before the notes nothing depends on the stack. Either entry keeps that cutoff and the other reuses it.
        for view, first, second in ((near, 0, 2), (far, 2, 0)):
            both(view, first, dict(design, at=start))
            self.assertEqual(self.cost("rebuilt", "reused"), [1, 0])
            both(view, second, dict(design, at=start))
            self.assertEqual((self.cost("rebuilt", "reused"), self.rows("SELECT through FROM _readings", view)),
                             ([0, 1], [(1,)]))

    def test_a_removal_that_the_file_takes_without_removing_a_row_keeps_what_was_kept_and_counts_as_unsaved(self):
        self.history()
        saved = ("unsaved", "retained_writes", "retained_bytes")
        kept = "SELECT through FROM _readings ORDER BY through"
        quiet = "CREATE TRIGGER quiet BEFORE DELETE ON _readings BEGIN SELECT RAISE(IGNORE); END"

        def arrival(n):
            self.note("Another arrival " + str(n), "arrival")
            self.start()
            return self.step(compare_work=self.COMPARE)

        first = arrival(0)
        arrival(1)
        with self.store() as db, db:
            db.execute(quiet)
        rows = self.kept()["_readings"]
        self.assertEqual([row[1] for row in rows], [7, 8])
        for n in (2, 3):
            # The new interpretation goes in and the one it displaces does not come out. Nothing of that save
            # is committed: both earlier interpretations stay, and no write or byte is counted.
            reply = arrival(n)
            self.assertEqual((reply["work"], reply["gaps"], self.cost(), self.cost(*saved)),
                             (first["work"], first["gaps"], [7 + n, 7 + n, 1, 0], [1, 0, 0]))
            self.assertEqual(self.kept()["_readings"], rows)
        # Nothing was kept for this cutoff, so the same comparison reconstructs again and says so again.
        again = self.step(compare_work=self.COMPARE)
        self.assertEqual((again["work"], self.cost(), self.cost(*saved)), (first["work"], [10, 10, 1, 0], [1, 0, 0]))
        with self.store() as db, db:
            db.execute("DROP TRIGGER quiet")
        # Without the obstacle the next one keeps its interpretation and displaces the earliest: two rows changed.
        self.step(compare_work=self.COMPARE)
        self.assertEqual((self.cost(), self.cost(*saved)[:2], self.rows(kept)),
                         ([10, 10, 1, 0], [0, 2], [(8,), (10,)]))
        self.step(compare_work=self.COMPARE)
        self.assertEqual(self.cost(), [0, 0, 0, 1])
        # Only the save is excused. A grant revoked while a removal is declined still refuses the read.
        with self.store() as db, db:
            db.execute(quiet)
        self.note("Another arrival 4", "arrival")
        self.start()
        guard, put = self.guard(view=True), design_scan.put

        def revoke(db, statement, values):
            if statement.startswith("DELETE"):
                self.write(self.access, dict(guard.grant, until="2001-01-01T00:00:00Z"))
            return put(db, statement, values)

        with patch.object(design_scan, "put", revoke), self.assertRaisesRegex(ValueError, "external grant"):
            participate.handle(guard, dict(op="account", journal=self.journal, compare_work=self.COMPARE))
        self.assertEqual(self.rows(kept), [(8,), (10,)])

    def test_the_first_line_of_a_kept_lookup_is_counted_when_it_is_parsed_and_never_twice(self):
        self.history()
        self.start()
        early = self.journal
        first = self.step(compare_work=self.COMPARE)
        self.assertEqual(self.cost("lookup_bytes"), [0])
        for _ in range(20):
            self.nest(design_scan.DEPTH + 8)
        self.start()
        (through, body), = self.rows("SELECT through, body FROM _lookup")
        head = body.partition("\n")[0]
        self.assertEqual((through, json.loads(head), len(head)), (26, list(range(7, 27)), 58))
        # A read that needs where keys occur parses the whole row. Each stored byte counts once.
        self.start()
        self.assertEqual(self.cost("lookup_bytes"), [len(body.encode())])
        # A warm comparison before those records parses the first line alone, to learn what is left out.
        self.journal = early
        again = self.step(compare_work=self.COMPARE)
        self.assertEqual((again["work"], self.cost(), self.cost("lookup_bytes")),
                         (first["work"], [0, 0, 0, 1], [len(head) + 1]))
        # So does a design read, which never parses the rest.
        self.send(dict(op="design", history=True, at=early["at"]))
        self.assertEqual((self.cost(), self.cost("lookup_bytes")), ([0, 0, 0, 1], [len(head) + 1]))


if __name__ == "__main__":
    unittest.main()
