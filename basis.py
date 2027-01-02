"""Opt-in host operations for the CommonBasis specialist. All paths and
permissions come from the trusted host. Project material is declarative data.
"""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import uuid
import zipfile

from compare import require, unique
from geometry import project
from investigate import digest, encode


MARK = "commonbasis:knowledge:v1\n"
ENGINE = "ws2/geometry-1"
CAP = 8 * 1024 * 1024


def pack(path):
    with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED) as archive:
        for name in ("basis", "compare", "exchange", "geometry", "relations", "investigate", "maintain_subjects",
                     "projection", "inquiry", "query_worker", "support", "upkeep",
                     "focus", "focus_brief", "stewardship", "application", "reference",
                     "participate", "participate_guard", "participant_setup", "participant_stdio", "consultation",
                     "work_context",
                     "decision_account", "decision_choice", "decision_sources", "decision_cost", "planning",
                     "design", "design_scan", "resume", "evidence", "owner_evidence"):
            archive.write(Path(__file__).with_name(name + ".py"),
                          ("__main__" if name == "basis" else name) + ".py")


def strict(raw):
    require(len(raw) <= CAP, "incomplete: split the investigation")
    return json.loads(raw, object_pairs_hook=unique)


def identifier(name):
    require(isinstance(name, str) and re.fullmatch(r"[a-z][a-z0-9-]{0,48}", name), "invalid question name")
    return "question-" + name


def finding(text, source=None, revision=None):
    require(isinstance(text, str) and text.strip() and len(text.encode()) <= CAP, "invalid text")
    for field in (source, revision):
        require(field is None or isinstance(field, str) and field.strip(), "invalid locator")
    require(revision is None or source is not None, "revision requires source")
    return dict(note=text, source=source, source_revision=revision, relation=None)


def plain(words, source=None, revision=None):
    import upkeep
    note = finding(words, source, revision)
    require(source != upkeep.SOURCE and not words.startswith("commonbasis:") and
            not (source or "").startswith("commonbasis:"),
            "reserved project marker")
    return note


def receipt_result(row, ticket):
    if (row["project"], row["actor"], row["request"], row["finding"]) != (
            ticket["project"], ticket["actor"], ticket["request"], ticket["finding"]):
        return dict(delivery="conflict", request=ticket["request"])
    return dict(delivery="received", receipt=row["receipt"], event=row["event"],
                actor=row["actor"], reporter=row["run"], request=row["request"])


class NativeError(ValueError):
    pass


class OversizedResponse(ValueError):
    pass


class Host:
    """One configured endpoint. A delegate gets access to handle(), never this object."""

    def __init__(self, client, backend, project_id, destination, *, journal=None,
                 reporter="anonymous", unattended=False, view=None, use_id=None, stewardship=None):
        require(Path(client).is_absolute() and str(uuid.UUID(project_id)) == project_id,
                "supply a trusted client and project UUID")
        self.base = [str(client), "--backend", backend, "--project", project_id,
                     "--expect-destination", destination]
        if unattended:
            self.base.append("--unattended-keychain")
        self.project = project_id
        self.destination = destination
        self.journal = journal
        self.view = view
        self.use_id = use_id
        self.stewardship = stewardship
        self.reporter = reporter
        self.cost = dict(calls=0, bytes=0, hits=0, loaded=0, scanned=0, keys=0)

    def native(self, *args, data=None):
        raw = encode(data) if data is not None else b""
        require(len(raw) <= CAP, "oversized request")
        call = subprocess.run([*self.base, *args], input=raw, capture_output=True, timeout=90,
                              env=dict(os.environ, COMMONBASIS_ACTIVITY="off"))
        self.cost["calls"] += 1
        self.cost["bytes"] += len(call.stdout)
        expected = args[0] in ("leave", "publish") and re.fullmatch(
            rb"project=[a-f0-9-]+ request=[a-f0-9-]+\s*", call.stderr)
        if call.returncode or (call.stderr and not expected):
            raise NativeError(call.stderr.decode("utf-8", "replace")[:500] or "client failed")
        if len(call.stdout) > CAP:
            raise OversizedResponse("split the native read")
        out = strict(call.stdout)
        require(out.pop("format") == 1, "wrong client format")
        return out

    def head(self, at=None):
        return self.native("catalog", data=dict(at=at))

    def fresh(self, request, at, *, before=None, save=False):
        """Rerun a host-approved question, even if the last match set was empty."""
        import inquiry
        return inquiry.fresh(self, request, at, before=before, save=save)

    def read(self, at, keys=(), *, follow=False, replies=False, select=None, proposal=None, projection=None):
        require(keys or proposal or select, "empty lookup")
        request = dict(at=at, keys=sorted(set(keys)), follow=follow, replies=replies,
                       select=select, proposal=proposal)
        if any(k.startswith("mention:") for k in request["keys"]):
            request["expect_mentions"] = True
        if projection is None:
            page = self.native("catalog", data=request)
        else:
            with TemporaryDirectory() as d:
                path = Path(d) / "projection.json"
                path.write_bytes(encode(projection))
                page = self.native("catalog", "--projection", str(path), data=request)
                require(page["result"]["plan"] == projection, "altered projection")
        require(page["pin"] == at, "wrong reading cutoff")
        for key in ("hits", "loaded", "scanned", "keys"):
            self.cost[key] += page["cost"][key]
        return page["result"]

    def ticket(self, note, actor=None):
        return dict(project=self.project, destination=self.destination, actor=actor or self.head()["actor"],
                    request=str(uuid.uuid4()), finding=note, reporter=self.reporter)

    def send(self, ticket):
        # There is no failover. Leave also checks actor at submission time.
        require(ticket["project"] == self.project and ticket["destination"] == self.destination,
                "wrong retry destination")
        try:
            row = self.native("leave", "--actor", ticket["actor"], "--request", ticket["request"],
                              "--run", ticket["reporter"], data=ticket["finding"])
            return receipt_result(row, ticket)
        except (OSError, ValueError, subprocess.SubprocessError, KeyError, TypeError):
            return dict(delivery="unknown", request=ticket["request"])

    def leave(self, words, source=None, revision=None):
        return self.dispatch(plain(words, source, revision))

    def dispatch(self, note, *, actor=None):
        # The journal is a private host outbox. It is never an input to an investigation.
        try:
            ticket = self.ticket(note, actor)
            require(self.journal is not None, "submission requires a host outbox")
            path = self.journal / ticket["request"]
            with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as out:
                out.write(encode(ticket))
                out.flush()
                os.fsync(out)
        except (OSError, ValueError, subprocess.SubprocessError):
            return dict(delivery="failed", reason="no dispatch: check destination, actor and outbox")
        return self.send(ticket)

    def recover(self, request, *, retry=False):
        require(str(uuid.UUID(request)) == request and self.journal is not None, "expected host request ID")
        ticket = strict((self.journal / request).read_bytes())
        unknown = dict(delivery="unknown", request=request)
        if (ticket["request"], ticket["project"], ticket["destination"], ticket["reporter"]) != (
                request, self.project, self.destination, self.reporter):
            return unknown
        try:
            if ticket["actor"] != self.head()["actor"]:
                return unknown
            try:
                row = self.native("receipt", "--request", request)
            except NativeError as err:
                if retry and "request not found for this actor and project" in str(err):
                    return self.send(ticket)
                return unknown
            return receipt_result(row, ticket)
        except (OSError, ValueError, subprocess.SubprocessError, KeyError, TypeError):
            return unknown

    def put(self, kind, value, keys, previous=None, actor=None):
        obj = dict(kind=kind, keys=sorted(set(keys)), value=value, previous=previous)
        version = digest(obj)
        note = finding(MARK + encode(obj).decode(), "knowledge/" + kind, version)
        result = self.send(self.ticket(note, actor))
        require(result["delivery"] == "received", "knowledge write uncertain, reconcile request " + result["request"])
        return dict(receipt=result["receipt"], sha256=version)

    def record_exchange(self, label, value):
        keys = [label]
        packet = value["packet"]
        labels = [packet[k] for k in ("origin", "audience", "topic", "question", "use", "artifact") if k in packet]
        if value["local"].get("name"):
            labels.append(value["local"]["name"])
        keys.extend(sorted({"exchange-word:" + w for s in labels for w in tokens(s)}))
        require(len(keys) <= 256, "narrow the exchange labels")
        if value["direction"] == "in" and value["packet"]["kind"] == "reply":
            keys.append("returned:" + value["local"]["name"])
        if value["direction"] == "out" and packet["kind"] == "offer":
            keys.append("offered:" + value["local"]["name"])
        obj = dict(kind="exchange", keys=keys, value=value, previous=None)
        return self.dispatch(finding(MARK + encode(obj).decode(), "knowledge/exchange", digest(obj)))

    def find_exchanges(self, clue, at):
        terms = {"term:exchange-word:" + t for t in tokens(clue)}
        require(terms, "give an exchange clue")
        matches = {}
        for row in self.read(at, terms)["reports"]:
            obj = unpack(row)
            require(obj["kind"] == "exchange", "unexpected exchange input")
            packet = obj["value"]["packet"]
            stream = {k: packet[k] for k in ("origin", "audience", "topic")}
            matches[digest(stream)] = dict(op="exchanges", stream=stream, at=at)
        require(len(encode(matches)) <= 8000, "narrow the exchange clue")
        return dict(at=at, reads=list(matches.values()), scope="Candidate streams at this cutoff only")

    def exchange_entries(self, at, label):
        page = self.read(at, ["term:" + label])
        for row in sorted(page["reports"], key=lambda r: r["event"]):
            obj = unpack(row)
            require(obj["kind"] == "exchange" and obj["keys"][0] == label, "unexpected exchange input")
            yield row, obj["value"]

    def objects(self, at, refs, *, follow=False):
        page = self.read(at, ["receipt:" + r["receipt"] for r in refs.values()], replies=follow)
        rows = {r["receipt"]: r for r in page["reports"]}
        found = {}
        for key, ref in refs.items():
            row = rows.get(ref["receipt"])
            require(row, "unavailable input " + key)
            obj = unpack(row)
            require(obj["kind"] == key and digest(obj) == ref["sha256"], "wrong version " + key)
            found[key] = obj["value"]
        return found, page

    def selected(self, name, at, draft=None):
        selection = self.read(at, select=identifier(name))
        if draft is None:
            draft = selection["selected"]
            require(draft, "no reviewed question here, use find with a source clue and check its name and status")
        page = self.read(at, ["receipt:" + draft], replies=True)
        page["challenges"] = selection["challenges"]
        root, = [r for r in page["reports"] if r["receipt"] == draft]
        obj = unpack(root)
        m = obj["value"]
        require(obj["kind"] == "manifest" and m["name"] == name and m["engine"] == ENGINE,
                "different question or unsupported evaluator")
        return m, root, page

    def find(self, clue, at=None):
        at = self.head(at)["pin"]
        terms = {"term:" + w for w in tokens(clue)}
        require(terms, "give a source or a word")
        page = self.read(at, terms)
        hits = {}
        for row in page["reports"]:
            obj = unpack(row)
            if obj["kind"] == "manifest":
                name = obj["value"]["name"]
                hits.setdefault(name, set()).update(set(obj["keys"]) & {t[5:] for t in terms})
        hits = {name: sorted(words) for name, words in hits.items()}
        if len(encode(hits)) > 6000:
            return dict(at=at, incomplete=True, next="Narrow the clue to a distinctive word.")
        if len(hits) > 16:
            return dict(at=at, candidates=hits, incomplete=True, next="Narrow the clue for selection status.")
        questions = []
        for name, words in sorted(hits.items()):
            receipt = self.read(at, select=identifier(name))["selected"]
            item = dict(name=name, matched=words, status="draft only")
            if receipt:
                try:
                    manifest, _, _ = self.selected(name, at)
                except NativeError:
                    raise
                except ValueError:
                    item["status"] = "unsupported selection"
                else:
                    current = {w for label in manifest.get("sources", manifest["aliases"] + [name]) for w in tokens(label)}
                    matched = sorted(current.intersection(words))
                    item.update(status="selected" if matched else "past or draft match", matched=matched,
                                other_matches=sorted(set(words) - current),
                                read=dict(op="ask", name=name, at=at))
            questions.append(item)
        return dict(at=at, candidates=hits, questions=questions,
                    scope="Use name, never a matched word. An empty search can miss other wording.")


    def save(self, name, proposal, receipt, parts, *, aliases, words, previous=None, imports=None):
        """Stage independently addressable inputs. Unchanged parts keep their receipts."""
        identifier(name)
        info = self.head()
        at = info["pin"]
        page = self.read(at, proposal=proposal)
        work = exact(page, proposal, receipt)
        require(parts.keys() >= {"model", "evidence", "policy", "actions"}, "incomplete inputs")
        validate(work, parts)
        old = {}
        if previous:
            prior, _, _ = self.selected(name, at, previous)
            require((prior["proposal"], prior["receipt"]) == (proposal, receipt), "wrong parent")
            old = prior["parts"]
        refs = {}
        if imports:
            selected, _ = self.objects(at, imports)
            require(all(parts[k] == v for k, v in selected.items()), "changed import")
            refs.update(imports)
        for key, value in parts.items():
            if key not in refs:
                if key in old and digest(value) == old[key]["value"]:
                    refs[key] = old[key]
                else:
                    ids = [key]
                    if key.startswith("use:"):
                        ids.extend([value["source"], value["goal"]])
                    ref = self.put(key, value, ids, previous=old.get(key, {}).get("receipt"),
                                   actor=info["actor"])
                    refs[key] = dict(ref, value=digest(value))
        labels = sorted(set(aliases + [name] + list(parts["actions"]) +
                            [v["source"] for k, v in parts.items() if k.startswith("use:")]))
        metadata = dict(name=name, proposal=proposal, receipt=receipt, engine=ENGINE,
                        aliases=aliases, words=words, parts=refs, sources=labels)
        keys = labels + [w for label in labels for w in tokens(label)]
        keys.extend("uses:" + r["receipt"] for r in refs.values())
        return self.put("manifest", metadata, keys, previous=previous, actor=info["actor"])

    def review(self, name, receipt, reason, *, use=None, revision=None, base=None, approve=None):
        # The approval digest is returned by a separate preview call. No
        # implicit selection when records arrive or when an answer is requested.
        claim = identifier(name)
        head = self.head()["pin"]
        reviewed = int(head.split(":")[2]) if base is None else base
        selected = [receipt]
        if use is None:
            manifest, row, _ = self.selected(name, head, receipt)
            self.evaluate(name, head, draft=receipt)
            selected.extend(part["receipt"] for part in manifest["parts"].values())
            statement = "Selected investigation " + name + " at " + row["finding"]["source_revision"]
            disposition = "incorporated"
            scope = "Conditional reading under the exact versions listed in " + receipt
            prior = unpack(row)["previous"]
            old = self.read(head, select=claim)["selected"]
            require(old == prior,
                    "competing selection, inspect and rebase first")
            revision = row["finding"]["source_revision"]
        else:
            require(use and revision, "give the use and reviewed revision")
            claim = disposition_id(name, use, receipt)
            scope = name + " / " + use + " at " + revision
            statement = "No change to " + scope
            disposition = "no_change"
        change = dict(project=self.project, base=reviewed, claim=dict(id=claim, text=statement, scope=scope),
                      holds=scope, reason=reason, unknown="Other versions, effects and owner decisions.",
                      next="Inspect challenges and rerun on change.",
                      inputs=[dict(receipt=key, disposition=disposition, reason=reason)
                              for key in dict.fromkeys(selected)],
                      evidence=[dict(source="receipt:" + receipt, revision=revision,
                                     passage=statement, sha256="auto")])
        with TemporaryDirectory() as d:
            path = Path(d) / "change.json"
            path.write_bytes(encode(change))
            if approve is None:
                preview = self.native("preview", str(path))
                return dict(digest=preview["digest"], base=reviewed, change=preview["candidate"],
                            challenges=preview["challenges"])
            require(base is not None, "require base from preview")
            return self.native("publish", str(path), "--digest", approve)

    def evaluate(self, name, at, *, draft=None, check=None, changes=None, remove=None, previous=None):
        manifest, row, trail = self.selected(name, at, draft)
        event = manifest["proposal"]
        page = self.read(at, proposal=event)
        action = exact(page, event, manifest["receipt"])
        wanted = prerequisites(action, check)
        action["checks"] = [c for c in action["checks"] if c["id"] in wanted]
        refs = {k: v for k, v in manifest["parts"].items()
                if not k.startswith("use:") or k[4:] in wanted}
        # Start with use bindings. Follow actual rule imports, including
        # when the caller previews a different goal. Keep the entire declared
        # observation domain so a formerly excluded witness can become decisive.
        data, related = self.objects(at, {k: v for k, v in refs.items()
                                          if not k.startswith("rule:")}, follow=True)
        changed = changes or {}
        for k in changed:
            require(k in refs, "unknown input or outside selected use")
        rules = {spec[key] for k, value in data.items() if k.startswith("use:")
                 for spec in [changed.get(k, value)] for key in ("goal", "citation") if key in spec}
        rules.update(k[5:] for k in changed if k.startswith("rule:"))
        if not rules:
            rules.update(k[5:] for k in refs if k.startswith("rule:"))
        pending = {"rule:" + k for k in rules}
        while pending:
            group = {k: refs[k] for k in pending if k in refs and k not in data}
            if not group:
                break
            definitions, trail_rules = self.objects(at, group, follow=True)
            data.update(definitions)
            related["reports"].extend(trail_rules["reports"])
            pending = {"rule:" + name for k, rule in definitions.items()
                       for name in imports_of(changed.get(k, rule)["test"])}
        require(any(k.startswith("rule:") for k in data), "missing selected definitions")
        for key, value in (changes or {}).items():
            require(key in data, "unknown input or outside selected use")
            data[key] = value
        inputs = combine(data)
        model, evidence, libraries, policy = (inputs[k] for k in ("model", "evidence", "libraries", "policy"))
        omission = []
        if remove is not None:
            producer = data["actions"].get(remove)
            require(producer and producer["target"] == model["target"] and producer["why"].strip(),
                    "unknown producer or scope, use a listed removal action for this target")
            omission = producer["members"]
            require(omission and all(evidence["inventory"].get(x) == model["target"] for x in omission),
                    "missing producer membership")
        checks, plan = project(page, event, model, evidence, libraries, policy=policy,
                               previous=previous, exclude=omission)
        comparison = self.read(at, proposal=event, projection=plan)
        require(comparison["pin"] == page["pin"] == at, "inconsistent cutoff")
        for key, item in checks.items():
            owed = comparison["consumers"][key]["unproven"]
            require((not owed) == (item["route"]["state"] == "supported"), "obligations disagree")
            item["owed"] = owed
        # A selected reference or component may itself have been challenged.
        # Keep a native challenge to an earlier version visible after a move.
        # Its reach is a judgment. Never discard the independent proofs.
        notes = {c["report"]["receipt"]: c["report"] for c in trail["challenges"]}
        for group in (trail, related):
            for report in group["reports"]:
                if report["finding"]["relation"]:
                    notes[report["receipt"]] = report
        leads = self.leads(name, manifest, at, check)
        return dict(name=name, at=at, selection=row["receipt"], engine=ENGINE, draft=draft is not None,
                    remove=remove, excluded=omission, proposed=changes or {}, check=check, checks=checks,
                    manifest=manifest, inputs=inputs, workstream=page, reconciliation=comparison,
                    leads=leads, linked_replies=list(notes.values()), actions=data["actions"],
                    challenges=[dict(receipt=c["report"]["receipt"], target=c["target"], input=c["input"])
                                for c in trail["challenges"]])

    def leads(self, name, manifest, at, check):
        # Use the same native tokenization on both sides of prose lookup.
        keys = ["text:" + label for label in manifest["words"]] + ["source:" + s for s in manifest.get("sources", manifest["aliases"])]
        keys.extend(["term:returned:" + name, "term:offered:" + name])
        records = self.read(at, keys, follow=True)
        leads = []
        for row in records["reports"]:
            f = row["finding"]
            if f["note"].startswith(MARK):
                obj = unpack(row)
                # Following a challenge also reaches its parent. Only a
                # return indexed for this question becomes a reported lead.
                if obj["kind"] == "exchange" and "returned:" + name in obj["keys"]:
                    value = obj["value"]
                    packet = value["packet"]
                    require(value["direction"] == "in" and value["local"]["name"] == name
                            and packet["kind"] == "reply", "unexpected return")
                    f = dict(f, note="Unreviewed return for " + packet["edition"] + " / " + packet["use"]
                             + " from " + packet["by"] + ": " + packet["reason"] + " " + packet["remaining"],
                             source=packet["artifact"], source_revision=packet["revision"])
            if f["note"].startswith(("commonbasis:workstream:", MARK)):
                continue
            history = [h for h in records["history"]
                       if any(i["receipt"] == row["receipt"] for i in h["change"]["inputs"])]
            evaluations = []
            for h in history:
                for i in h["change"]["inputs"]:
                    if i["receipt"] == row["receipt"]:
                        evaluations.append(dict(revision=h["revision"], claim=h["change"]["claim"]["id"],
                                                scope=h["change"]["claim"]["scope"],
                                                disposition=i["disposition"], reason=i["reason"]))
            leads.append(dict(receipt=row["receipt"], event=row["event"], words=f["note"],
                              relation=f["relation"], source=f["source"], revision=f["source_revision"],
                              reporter=row["run"], actor=row["actor"], evaluations=evaluations))
        return leads

    def inputs(self, name, at=None, draft=None):
        at = self.head(at)["pin"]
        m, root, _ = self.selected(name, at, draft)
        values, _ = self.objects(at, m["parts"])
        return dict(at=at, manifest=m, version=root["receipt"], parts=values)

    def amend(self, name, changes, parent):
        data = self.inputs(name, draft=parent)
        m, parts = data["manifest"], data["parts"]
        require(changes and changes.keys() <= parts.keys(), "amendment must name existing inputs")
        parts.update(changes)
        return self.save(name, m["proposal"], m["receipt"], parts, aliases=m["aliases"],
                         words=m["words"], previous=parent)

    def consumers(self, receipt, at=None):
        at = self.head(at)["pin"]
        hits = self.read(at, ["term:uses:" + receipt])["reports"]
        return [dict(name=unpack(r)["value"]["name"], version=r["receipt"]) for r in hits
                if unpack(r)["kind"] == "manifest"]

    def why(self, name, at, check, remove=None, before=None):
        """Expand one check at the same pin. Keep a large proof with the host."""
        require(at and check, "specify a reading cutoff and check")
        result = self.ask(name, at=at, check=check, remove=remove, before=before, explain=True)["explanation"]
        item = result["checks"][check]
        sources = result["inputs"]["evidence"]["sources"]
        alerts = native_alerts(result["reconciliation"])
        affected = {key for alert in alerts.values() for names in alert.values() for key in names}
        detail = dict(at=at, name=name, check=check, selection=result["selection"],
                      inputs={k: sources[k] for k in item["inputs"] if k in sources},
                      rules=item["rules"], proofs=item["route"]["proofs"],
                      prerequisites=item["requires"], work=item["owed"],
                      producer=result["actions"].get(remove), leads=result["leads"],
                      replies=result["linked_replies"], challenges=result["challenges"], priority=item["priority"],
                      before=before, changes=item["changes"], signals=item["signals"],
                      invalid=result["workstream"]["invalid"], alerts=alerts,
                      records={k: result["reconciliation"]["records"][k] for k in affected})
        if len(encode(detail)) > 16000:
            return dict(at=at, name=name, incomplete=True, next="Have the maintainer inspect the full explanation.")
        return detail

    def ask(self, name, at=None, *, before=None, explain=False, **params):
        start = self.cost.copy()
        at = self.head(at)["pin"]
        prior = None
        if before is not None:
            require(isinstance(before, str) and before, "expected an earlier cutoff")
            prior = self.evaluate(name, self.head(before)["pin"], check=params.get("check"))
        result = self.evaluate(name, at, previous=prior["checks"] if prior else None, **params)
        out = brief(result)
        if prior:
            out["changes"] = differences(prior, result)
            if len(encode(out)) > 7600:
                out = dict(question=name, at=at, before=before, incomplete=True,
                           next="Compare a single check or ask for a maintainer explanation.")
        out["cost"] = {k: self.cost[k] - start[k] for k in self.cost}
        if explain:
            out["explanation"] = result
        return out



def imports_of(expr):
    if isinstance(expr, list) and expr:
        if expr[0] == "use":
            yield expr[1]
        for child in expr[1:]:
            yield from imports_of(child)


def unpack(row):
    note = row["finding"]["note"]
    require(note.startswith(MARK), "not a knowledge receipt")
    obj = strict(note[len(MARK):])
    require(digest(obj) == row["finding"]["source_revision"], "invalid knowledge digest")
    return obj


def tokens(label):
    return [t.lower() for t in re.findall(r"[^\W_]+", label)]


def disposition_id(name, use, receipt):
    return "effect-" + digest([name, use, receipt])[:32]


def exact(page, event, receipt):
    row, = [r for r in page["entries"] if r["event"] == event]
    a = row["entry"]["action"]
    require(a["kind"] == "proposal" and receipt == row["receipt"], "wrong proposal identity")
    return a


def prerequisites(action, check):
    checks = {c["id"]: c for c in action["checks"]}
    require(not check or check in checks, "unknown check")
    wanted = {check} if check else set(checks)
    for k, c in reversed(list(checks.items())):
        if k in wanted:
            wanted.update(c.get("requires", []))
    return wanted


def split(model, evidence, libraries, policy=None, actions=None):
    """Existing file readers and project-backed readings share one input format."""
    result = dict(model={k: v for k, v in model.items() if k != "checks"},
                  evidence={k: v for k, v in evidence.items() if k != "records"},
                  policy=policy, actions=actions or {})
    result.update({"use:" + k: v for k, v in model["checks"].items()})
    result.update({"record:" + k: v for k, v in evidence["records"].items()})
    for lib in libraries:
        require(lib["format"] == 1 and set(lib) == {"format", "atoms", "definitions"}, "bad library")
        for kind, prefix in [("atoms", "atom:"), ("definitions", "rule:")]:
            for k, v in lib[kind].items():
                key = prefix + k
                require(key not in result or kind == "atoms" and result[key] == v, "competing definitions")
                result[key] = v
    return result


def combine(data):
    def group(prefix):
        return {k[len(prefix):]: v for k, v in data.items() if k.startswith(prefix)}
    lib = dict(format=1, atoms=group("atom:"), definitions=group("rule:"))
    return dict(model=dict(data["model"], checks=group("use:")),
                evidence=dict(data["evidence"], records=group("record:")),
                libraries=[lib], policy=data["policy"])


def validate(work, parts):
    from relations import Relations
    inputs = combine(parts)
    require(inputs["model"]["checks"].keys() <= prerequisites(work, None), "use beyond proposal")
    Relations(inputs["evidence"], inputs["model"], inputs["libraries"])
    for producer in parts["actions"].values():
        require(producer["members"] and producer["why"].strip()
                and all(inputs["evidence"]["inventory"].get(x) == producer["target"]
                        for x in producer["members"]), "invalid action binding")


def differences(old, new):
    def owed(answer):
        return {k for row in answer["checks"].values() for k in row["owed"]}
    prior, now = owed(old), owed(new)
    changes = {}
    for key, item in new["checks"].items():
        prev = old["checks"].get(key, {})
        altered = [k for k in ("use", "goal", "citation", "route", "rules", "attribution",
                               "priority", "coverage", "target", "reports") if prev.get(k) != item[k]]
        if altered:
            changes[key] = altered
    return dict(before=old["at"], now_owed=sorted(now - prior), spared=sorted(prior - now),
                changed=changes, removed=sorted(old["checks"].keys() - new["checks"].keys()))


def native_alerts(comparison):
    return {k: dict(reconsider=c["reconsider"], unmapped=c["unmapped_dependencies"])
            for k, c in comparison["consumers"].items() if c["reconsider"] or c["unmapped_dependencies"]}


def brief(r):
    checks = {}
    for key, item in r["checks"].items():
        use = item["use"] or {}
        checks[key] = dict(goal=item["goal"]["state"], route=item["route"]["state"],
                           citation=item["citation"]["state"] if item["citation"] else None,
                           owed=item["owed"], signals=item["signals"], next=item["draft"]["next"],
                           source=use.get("source"), witness=use.get("cite"),
                           attention=item["priority"]["attention"],
                           support=item["route"]["proofs"][:1])
    alerts = native_alerts(r["reconciliation"])
    # Keep the newest reports visible in a bounded brief, including late
    # returns after earlier reports have already received a disposition.
    leads = sorted(r["leads"], key=lambda row: row["event"], reverse=True)
    notices = [dict(receipt=x["receipt"], words=x["words"][:240], source=x["source"],
                    event=x["event"], evaluations=x["evaluations"][:2]) for x in leads[:4]]
    replies = [x["receipt"] for x in r["linked_replies"]]
    invalid = r["workstream"]["invalid"]
    truncated = any(len(x["words"]) > 240 or len(x["evaluations"]) > 2 for x in leads)
    limited = bool(invalid or replies or truncated or len(leads) > len(notices))
    producer = r["actions"].get(r["remove"])
    answer = dict(question=r["name"], at=r["at"], selection=r["selection"], engine=r["engine"],
                  draft=r["draft"], proposed=bool(r["proposed"]), target=r["inputs"]["model"]["target"],
                  removal=r["remove"], producer=producer, excluded=r["excluded"], checks=checks, alerts=alerts,
                  actions=list(r["actions"]), remove_by="action name, never a past witness ID",
                  leads=notices, lead_count=len(leads), replies=replies[:4], incomplete=limited,
                  challenges=r["challenges"][:4], invalid=invalid[:4], invalid_count=len(invalid),
                  attention="Inspect malformed workstream events at this pin" if invalid else
                            "Check linked replies first" if replies else
                            "Check native dependencies and objections" if alerts else
                            "Check report scope and disposition" if leads else "No matching leads in this search",
                  scope="Conditional on selected inputs. Inspect leads and exceptions before reliance. "
                        "Search covers declared words and sources only. No owner decision inferred.")
    if limited:
        answer["next"] = "Inspect why for the relevant check, then verify outstanding reports with the maintainer."
    if len(encode(answer)) > 7000:
        return dict(question=r["name"], at=r["at"], incomplete=True,
                    next="Select one check or request the full explanation at this cutoff.")
    return answer


def handle(host, role, command):
    """Only the trusted host supplies role, identity, outbox and executable."""
    request = dict(command)
    op = request.pop("op")
    if role == "read" and op in ("query", "replay", "inspect-event"):
        import inquiry
        return inquiry.handle(host, op, request)
    if role == "read" and op in ("resume", "expand-return"):
        import resume
        return resume.read(host, op, request)
    if role == "read" and op in ("orient", "focus", "expand", "refresh-focus"):
        import focus
        return focus.handle(host, op, request)
    if op == "checked-baseline" and role in ("use", "read"):
        import application
        return application.baseline(host, **request)
    if op == "apply-review" and role in ("use", "read"):
        import application
        return application.apply(host, **request)
    if op == "verify-reference" and role == "read":
        import reference
        return reference.verify(host, **request)
    import stewardship
    if op in stewardship.OPS:
        return stewardship.handle(host, role, command)
    import upkeep
    if op in upkeep.OPS:
        return upkeep.handle(host, role, command)
    if (role == "submit" and op in ("leave", "recover")) or (
            role in ("contribute", "use") and op == "recover"):
        require("retry" not in request, "no delegated resubmission")
        return getattr(host, op)(**request)
    if role == "read":
        if op in ("find", "why"):
            return getattr(host, op)(**request)
        if op == "ask":
            require(request.keys() <= {"name", "at", "before", "check", "remove"}, "unsupported read")
            return host.ask(**request)
    if role == "maintain":
        if op in ("offer", "inspect", "receive", "reply", "exchanges", "rely"):
            import exchange
            return exchange.handle(host, op, **request)
        if op == "index":
            return host.native("rebuild-catalog")
        if op == "export":
            data = host.inputs(**request)
            return dict(**combine(data["parts"]), actions=data["parts"]["actions"])
        if op in ("save", "amend", "review", "consumers", "inputs", "recover", "ask", "find"):
            return getattr(host, op)(**request)
    raise ValueError("operation not permitted")


def main():
    if sys.argv[1:2] in (["participate"], ["participant-setup"], ["planning"]):
        # The archive installs this module as __main__. Share its Host class.
        sys.modules.setdefault("basis", sys.modules[__name__])
        if sys.argv[1] == "planning":
            require(len(sys.argv) == 2, "pass one question on stdin")
            import planning
            return planning.main()
        if sys.argv[1] == "participant-setup":
            import participant_setup
            return participant_setup.main(sys.argv[2:])
        import participate
        return participate.main(sys.argv[2:])
    if len(sys.argv) == 3 and sys.argv[1] == "pack":
        pack(sys.argv[2])
        return
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("role", choices=["read", "submit", "maintain", "contribute", "use"])
    for option in ("client", "project", "backend", "expect-destination"):
        p.add_argument("--" + option, required=True)
    p.add_argument("--journal", type=Path)
    p.add_argument("--view-config", type=Path)
    p.add_argument("--stewardship-config", type=Path)
    p.add_argument("--use-id")
    p.add_argument("--reporter", default="anonymous")
    p.add_argument("--unattended-keychain", action="store_true")
    args = p.parse_args()
    try:
        host = Host(args.client, args.backend, args.project, args.expect_destination,
                    reporter=args.reporter, journal=args.journal, unattended=args.unattended_keychain,
                    stewardship=strict(args.stewardship_config.read_bytes()) if args.stewardship_config else None,
                    view=strict(args.view_config.read_bytes()) if args.view_config else None,
                    use_id=args.use_id)
        result = handle(host, args.role, strict(sys.stdin.buffer.read(CAP + 1)))
        sys.stdout.buffer.write(encode(result) + b"\n")
    except (ValueError, TypeError, OSError, KeyError, subprocess.SubprocessError, IndexError,
            RecursionError, OverflowError, AttributeError) as exc:
        p.exit(1, f"Incomplete operation: {exc}\n")


if __name__ == "__main__":
    main()
