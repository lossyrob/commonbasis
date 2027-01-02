"""Focused denial, paging and successor tests. Run tests/consultation_case.py for actual stores."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
import uuid

import consultation
import participant_setup as setup
import participate
import test_participate
from investigate import digest, encode


class Setup(unittest.TestCase):
    setUp = test_participate.Participant.setUp
    write = test_participate.Participant.write
    guard = test_participate.Participant.guard

    def inputs(self):
        return dict({k: self.base[k] for k in setup.REQUIRED.split()}, until=self.given["until"],
                    entry=dict(standing=[dict(source="README.md", revision="v1")]))

    def test_approval_checks_exact_private_inputs(self):
        profile = self.root / "route" / "profile"
        request = self.inputs()
        summary = setup.proposal(profile, request, None)
        self.assertEqual(summary["profile"]["permissions"], ["catalog"])
        self.assertNotIn("secret", summary["profile"])
        self.assertFalse((profile.parent / "approval.json").exists())
        self.program.write_bytes(b"different program")
        with self.assertRaises(ValueError):
            setup.authorize(profile, summary["approve"])
        self.program.write_bytes(b"fixture")
        self.write(profile, dict(setup.read(str(profile)), audience="wider"))
        with self.assertRaises(ValueError):
            setup.authorize(profile, summary["approve"])
        self.assertFalse((profile.parent / "approval.json").exists())
        with self.assertRaises(FileExistsError):
            setup.proposal(profile, request, None)

    def test_source_context_needs_a_separate_grant_and_bound_repository(self):
        work = dict(github="example/orders", short_issues=True)
        request = self.inputs()
        entry = dict(request["entry"], work=work)
        permissions = ["catalog", "source-context"]
        profile = self.root / "route" / "profile"
        for change in (dict(entry=entry), dict(permissions=permissions)):
            with self.assertRaises(ValueError):
                setup.proposal(profile, dict(request, **change), None)
            with self.assertRaises(ValueError):
                self.guard(**(change if "entry" in change else dict(permissions=permissions + ["sentence"])))
        offer = setup.proposal(profile, dict(request, entry=entry, permissions=permissions), None)
        self.assertIn("thread reads", offer["access"])
        setup.authorize(profile, offer["approve"])
        older = test_participate.Guard(profile)
        self.assertTrue(older.can("source-context"))
        updated = self.root / "other" / "profile"
        upgrade = setup.proposal(updated, dict(client=str(self.program)), str(profile))
        self.assertEqual(upgrade["profile"]["entry"], entry)
        self.assertEqual(upgrade["profile"]["permissions"], permissions)
        data = setup.read(str(profile))
        data["entry"]["work"]["short_issues"] = False
        self.write(profile, data)
        with self.assertRaises(ValueError):
            older.verify()
        with self.assertRaises(ValueError):
            setup.authorize(updated, upgrade["approve"])

    def test_upgrade_preserves_channel_and_requires_authority(self):
        original = self.guard()
        profile = self.root / "route" / "profile"
        proposal = setup.proposal(profile, dict(client=str(self.program)), str(self.path))
        self.assertNotIn(self.base["secret"].encode(), encode(proposal))
        self.write(self.access, dict(original.grant, until="2001-01-01T00:00:00Z"))
        with self.assertRaises(ValueError):
            setup.authorize(profile, proposal["approve"])
        with self.assertRaises(ValueError):
            setup.proposal(profile, dict(client=str(self.program), audience="new"), str(self.path))

    def test_uses_view_digest_and_holds_after_change(self):
        self.guard(view=True)
        request = dict(self.inputs(), view=str(self.view_path), decision=str(self.decision_path),
                       permissions=["catalog", "full-prefix", "decision"])
        profile = self.root / "route" / "profile"
        summary = setup.proposal(profile, request, None)
        self.assertEqual(summary["grant"]["view"], digest(self.feed.view))
        self.assertTrue(summary["retention"]["whole_prefix"])
        self.assertNotIn(b"SELECT", encode(summary))
        self.write(self.decision_path, dict(self.given, route="elsewhere"))
        with self.assertRaises(ValueError):
            setup.authorize(profile, summary["approve"])

    def test_deny_misconfigured_or_expired_route(self):
        for i, changes in enumerate((dict(permissions=[]), dict(permissions=["catalog", "decision"]),
                                     dict(permissions=["catalog", "record"]), dict(logging="on"),
                                     dict(until="2001-01-01T00:00:00Z"), dict(home="/other"),
                                     dict(entry=dict(standing=[dict(source="/file")])),
                                     dict(entry=dict(shell="cat")), dict(entry=dict(terms=["!"])))):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                setup.proposal(self.root / str(i) / "profile", dict(self.inputs(), **changes), None)

    def test_legacy_profile_and_read_only_entry(self):
        guard = self.guard()
        result = participate.handle(guard, dict(op="consult", question="Should we extend the reader?"))
        self.assertTrue(result["gaps"])
        self.assertFalse(result["checked"]["available"])
        self.assertEqual(result["reads"][-1]["op"], "search")
        self.assertFalse(list(self.outbox.iterdir()))
        for command in (dict(op="consult", question="why", path="/arbitrary"),
                        dict(op="search", words="*", limit=1024), dict(op="grounds", offset=True),
                        dict(op="locate", source=str(self.view_path), project=self.feed.project)):
            with self.assertRaises(ValueError):
                participate.handle(guard, command)
        focused = self.guard(view=True)
        entry = participate.handle(focused, dict(op="consult", question="What matters?"))
        self.assertEqual(entry["checked"]["read"], dict(op="prepare", query=dict(name="west")))


class Consult(unittest.TestCase):
    def setUp(self):
        self.project = str(uuid.uuid4())
        self.pin = "at:" + self.project + ":0:1"
        self.host = Mock(project=self.project, cost=dict(hits=0, scanned=1, loaded=1))
        self.host.head.return_value = dict(pin=self.pin)
        self.rid = str(uuid.uuid4())
        self.row = dict(project=self.project, receipt=self.rid, event=1,
                        finding=dict(source="purpose", source_revision="v1", note="Do less.", relation=None))
        self.host.read.return_value = dict(reports=[self.row], history=[])
        self.guard = SimpleNamespace(host=self.host, initial=self.pin, can=lambda _: False,
                                     profile=dict(program="one", build="two", audience="recipient",
                                                  generation="same", entry=dict(terms=list("abcdefg"))))

    def call(self, **command):
        return consultation.handle(self.guard, command)

    def work(self, **work):
        return self.call(op="consult", question="Can we reuse the overnight check?", work=work)

    def test_scope_is_an_explicit_host_choice(self):
        url = "https://github.com/example/orders/issues/7"
        self.assertFalse(self.work(issue=url)["work"]["routes"])
        policy = dict(github="example/orders", short_issues=False)
        self.guard.profile["entry"]["work"] = policy
        for bad in (dict(policy, github="example/orders/other"), dict(policy, github="example/.."),
                    dict(policy, github="https://github.com/example/orders"), dict(policy, short_issues="yes")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                consultation.validate_entry(dict(work=bad))
        for args in (dict(issue=url, short_issues=True), dict(issue=url, github="other/orders"),
                     dict(issue=url, file="path"), dict(file="path"), dict(issue="x"*2048)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.work(**args)
        self.assertFalse(self.work(issue="issue/7")["work"]["routes"])
        self.host.native.assert_not_called()
        self.host.native.side_effect = OSError()
        only = self.work(issue=url)
        self.assertTrue(only["gaps"])
        route, = only["work"]["routes"]
        self.assertTrue(route["unavailable"])
        self.assertEqual(route["source"], url)
        self.host.native.assert_called_once()

    def test_older_client_missing_previews_only_holds_the_affected_route(self):
        url = "https://github.com/example/orders/issues/7"
        self.guard.profile["entry"]["work"] = dict(github="example/orders", short_issues=True)
        self.row["finding"]["source"] = url
        direct = dict(receipt=self.rid, via=None, withdrawn=False)
        literal = dict(pin=self.pin, project=self.project, selector=dict(source=url), through=1,
                       after=0, limit=6, matches=[direct], withdrawn_matches=[],
                       notes=[dict(arrival=self.row)], next_after=None)
        via = dict(receipt=str(uuid.uuid4()), target=dict(source="issue/7"))
        hit = dict(receipt=str(uuid.uuid4()), via=via)
        old = dict(literal, selector=dict(source="issue/7"), matches=[hit], notes=[])
        for page in (old, dict(old, matches=[], withdrawn_matches=[hit])):
            self.host.native.side_effect = [literal, page]
            answer = self.work(issue=url)
            first, second = answer["work"]["routes"]
            self.assertEqual(first["direct"][0]["receipt"], self.rid)
            self.assertTrue(second["unavailable"])
            self.assertTrue(any("native client" in gap for gap in answer["gaps"]))
            self.assertNotIn(hit["receipt"], str(answer))
            self.assertTrue(any(r["op"] == "search" for r in answer["reads"]))
        via["target"] = dict(source="issue/8")
        self.host.native.side_effect = [literal, old]
        with self.assertRaises(ValueError):
            self.work(issue=url)

    def test_other_repositories_comments_and_paths_do_not_expand(self):
        self.guard.profile["entry"]["work"] = dict(github="example/orders", short_issues=True)
        base = "https://github.com/example/orders/"
        for issue in ("https://github.com/other/orders/issues/7", base + "pull/7", base + "issues/7/",
                      base + "issues/7#issuecomment-8", base + "issues/7?x", base + "issues/07",
                      base.upper() + "issues/7", "#7", "issue/٧", "issue/7\n", "issue/7#x", "--backend"):
            with self.subTest(issue=issue):
                self.assertFalse(self.work(issue=issue)["work"]["routes"])
        for path in ("issue/7", "/absolute", "z:\\outside", "../other", "a//b", base + "issues/7"):
            with self.subTest(path=path):
                self.assertFalse(self.work(file=path, revision="r7")["work"]["routes"])
        self.host.native.assert_not_called()

    def test_pinned_path_preserves_fragment_revision_and_argument_boundary(self):
        self.guard.profile["entry"]["work"] = dict(github="example/orders", short_issues=True)
        path = "--backend#one"
        page = dict(pin=self.pin, through=1, project=self.project, selector=dict(source=path),
                    after=0, limit=6, next_after=None, matches=[dict(receipt=self.rid, via=None, withdrawn=False)],
                    withdrawn_matches=[], notes=[dict(arrival=self.row)])
        self.row["finding"]["source"] = path
        self.host.native.return_value = page
        answer = self.work(file=path, revision="v2")
        self.host.native.assert_called_once_with("context", "--source="+path, "--at", self.pin,
                                                 "--limit", "6", "--after", "0")
        self.assertEqual(answer["work"]["requested"], dict(file=path, revision="v2"))
        route, = answer["work"]["routes"]
        self.assertEqual(route["direct"], [dict(receipt=self.rid, revision="v1", withdrawn=False)])
        for changed in (dict(selector=dict(source="--backend")), dict(pin=self.pin[:-1]+"2"),
                        dict(project="other"), dict(after=1), dict(next_after=0)):
            self.host.native.return_value = dict(page, **changed)
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                self.work(file=path, revision="v2")

    def test_configured_pages_and_literal_locator(self):
        first = self.call(op="consult", question="Repair the job?")
        self.assertEqual(first["total"], 7)
        more = self.call(**first["reads"][-2])
        self.assertEqual(more["sources"][0]["words"], "g")
        result = self.call(op="locate", source="purpose")
        self.assertEqual(result["matches"][0]["receipt"], self.rid)
        self.assertEqual(self.host.read.call_args.args[1], {"source:purpose", "term:upkeep:source:purpose"})
        self.host.find.assert_not_called()
        result = self.call(op="locate", source="/any/path")
        self.assertTrue(result["gaps"])
        self.assertFalse(result["matches"])

    def test_saved_names_separate_and_incomplete_direct_search(self):
        self.host.read.side_effect = ValueError()
        self.host.find.return_value = dict(questions=[dict(name="guide", matched=["job"],
                                                          read=dict(op="ask", name="guide", at=self.pin))])
        result = self.call(op="search", words="job")
        self.assertEqual(result["saved"][0]["saved_name"], "guide")
        self.assertEqual(result["reads"][0]["name"], "guide")
        self.assertIsNone(result["total"])
        self.assertTrue(result["gaps"])

    def test_wrong_audience_generation_version_pin_payload_or_extra_input(self):
        ref = self.call(op="reference", at=self.pin, receipts=[self.rid])["reference"]
        for changes in (dict(audience="other"), dict(generation="other"), dict(format="unknown"),
                        dict(at="at:other:0:1"), dict(query="private"), dict(inputs=ref["inputs"] * 2)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.call(op="recheck", reference=dict(ref, **changes))
        self.row["finding"]["note"] = "Changed payload."
        with self.assertRaises(ValueError):
            self.call(op="recheck", reference=ref)
        with self.assertRaises(ValueError):
            self.call(op="reference", at=self.pin, receipts=[str(uuid.uuid4())])


class Planning(unittest.TestCase):
    def setUp(self):
        import basis
        import design_scan
        import upkeep

        self.pin = "at:" + str(uuid.uuid4()) + ":0:17"
        self.rows = []
        project = self.pin.split(":")[1]

        def add(n, note):
            self.rows.append(dict(receipt=str(uuid.uuid4()), project=project, event=n, actor="maintainer",
                                  finding=note, kind="receipt"))

        for n in range(1, 14):
            word = {1: "ferryman", 13: "turnstile"}.get(n, "other")
            add(n, upkeep.finding(dict(kind="observation", subjects=["design/1", "idea:line" + str(n)],
                                       source="line/" + str(n), revision="v1",
                                       passage="Preserve " + word + " operations.")))
        add(14, basis.plain("The ferryman retries.", "route/1", "v1"))
        add(15, basis.plain("The turnstile stays shut.", "route/2", "v1"))
        add(16, basis.plain("A separate engine.", "route/3", "v1"))
        add(17, basis.plain("The word is zebra000.", "route/4", "v1"))
        self.host = design_scan.Prefix(Mock(project=project), self.pin, self.rows)
        self.guard = SimpleNamespace(profile={}, host=self.host)
        self.decision = dict(question="What could go wrong?", beliefs=["engine"])

    def read(self, **extra):
        import planning
        return planning.inspect(self.guard, self.host, self.pin, dict(extra, route="planning"), self.decision)

    def test_next_reaches_later_purposes_and_word_batches_without_belief(self):
        self.decision["facts"] = [" ".join("zebra%03d" % i for i in range(40))]
        result, _ = self.read(limit=4)
        by_batch = {}
        while True:
            for item in result["items"]:
                by_batch[item["event"]] = result["batch"]
            if not result["next"]:
                break
            result, _ = self.read(**result["next"])
        self.assertEqual((by_batch[14], by_batch[15]), (0, 1))
        self.assertNotIn(16, by_batch)
        self.assertIn(17, by_batch)
        from planning import offline
        self.assertTrue(offline(self.decision)["more_choices"])

    def test_failed_borrowed_query_supplies_literal_narrow_reads_and_remains_a_gap(self):
        read = self.host.read

        def bounded(at, keys):
            if "word:preserve" in keys:
                raise ValueError("too many hits")
            return read(at, keys)

        with patch.object(self.host, "read", side_effect=bounded):
            page, record = self.read()
        self.assertEqual(page["gaps"], record["gaps"])
        self.assertTrue(page["gaps"])
        lookup = page["searched"]["from_purposes"]
        self.assertIsNone(lookup["matches"])
        self.assertIn(dict(route="clue", value="ferryman"), lookup["narrow"])

    def test_refresh_rechecks_the_later_batch_even_after_an_empty_match(self):
        import basis
        import decision_account
        import design_scan
        self.rows[14]["finding"] = basis.plain("No match.", "separate", "v1")
        self.host = design_scan.Prefix(self.host.host, self.pin, self.rows)
        first = dict(route="planning")
        _, a = self.read()
        later = dict(first, batch=1)
        _, b = self.read(batch=1)
        journal = dict(self.decision, at=self.pin, trace=[dict(a, read=first), dict(b, read=later)])
        new = dict(self.rows[14], event=18, receipt=str(uuid.uuid4()),
                   finding=basis.plain("Turnstile shut.", "late", "v1"))
        head = self.pin[:-2] + "18"
        host = design_scan.Prefix(self.host.host, head, self.rows + [new])
        changed, _ = decision_account.refresh(self.guard, host, head, journal)
        self.assertEqual(changed["changed_routes"], [later])

    def test_retire_obsolete_batch_only_after_a_complete_replacement_walk(self):
        import decision_account as account
        import design_scan
        import planning
        host = self.host
        journal = dict(self.decision, at=self.pin, configured_amendments=False, trace=[])

        def inspect(spec):
            page, record = planning.inspect(self.guard, host, journal["at"], spec, journal)
            journal["trace"].append(dict(record, at=journal["at"], read=spec))
            return page["next"]

        start = dict(route="planning")
        page = inspect(start)
        while page:
            page = inspect(page)
        new = dict(self.rows[1], event=18, receipt=str(uuid.uuid4()))
        head = self.pin[:-2] + "18"
        host = design_scan.Prefix(host.host, head, self.rows + [new])
        _, check = account.refresh(self.guard, host, head, journal)
        journal["trace"].append(check)
        obsolete = dict(route="planning", batch=1)
        self.assertIn(obsolete, account.coverage(journal)["unresolved_routes"])
        more = inspect(start)
        self.assertIn(obsolete, account.coverage(journal)["unresolved_routes"])
        with patch.object(host, "read", side_effect=ValueError("interrupted")):
            inspect(more)
        self.assertTrue(account.coverage(journal)["gaps"])
        # A new walk clears the old position without discarding the failed attempt.
        page = inspect(start)
        while page:
            page = inspect(page)
        self.assertFalse(account.coverage(journal)["gaps"])
        self.assertTrue(check["gaps"])
        self.assertEqual(journal["trace"][-1]["retired_batches"], [1])
        _, again = account.refresh(self.guard, host, head, journal)
        self.assertFalse(again["gaps"])

    def test_offline_rejects_unpinned_or_mixed_pages_and_never_copies_commands(self):
        import planning
        page = dict(pin=self.pin, next_after=None, unmatched=[], guide=dict(reads=[dict(args=["unsafe"])]),
                    items=[dict(event=1, matched_terms=["test"], exact=[], thread_disputed=True, withdrawn=False,
                                via=[], excerpt="Check the test.", latest_reply=7)])
        result = planning.offline(dict(self.decision, page=page, at=self.pin))
        self.assertNotIn("unsafe", str(result))
        self.assertEqual(result["leads"][0]["later_reply"], 7)
        for change in (dict(page=page), dict(page=page, at=self.pin[:-1] + "8"), dict(project="another"),
                       dict(client="/path"), dict(facts="wrong"), dict(scope=["unbounded"])):
            with self.assertRaises(ValueError):
                planning.offline(dict(self.decision, **change))
