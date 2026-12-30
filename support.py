"""Conditional support over a host-declared population and a verified, pinned view.

This reader takes no investigator SQL or SQL results. Definitions and classifications
are host inputs. A project record can raise a question, never supply executable rules.
"""

from collections import defaultdict
from heapq import heapify, heappop, heappush
import json

from compare import fields, index, inventory, require, text
from geometry import walk
from investigate import digest, encode
from relations import Relations, combine, identifiers, leaf, sequence
from upkeep import execution_id

EVALUATOR = "relations/support-4"


def span(body, part):
    if part is None:
        return 0, len(body)
    start = body.find(text(part))
    require(start >= 0 and start == body.rfind(part), "expected a unique original excerpt")
    return start, start + len(part)


class Candidates:
    """Indexed point and reverse lookups only. Bound large connected components."""

    def __init__(self, db):
        self.db = db
        self.visits = 0
        self.matches = defaultdict(set)
        self.selections = []
        self.gaps = set()
        # Keep typed identities inside the host. Legacy replies and replay
        # digests retain their original wording and shape.
        self.reviewable = {}
        self.pending = defaultdict(set)
        self.known = set()
        self.whole = set()
        self.settled = defaultdict(set)
        self.receipts = {}
        self.origins = defaultdict(set)
        self.references = defaultdict(set)
        self.attempts = defaultdict(set)
        self.outside = {}

    def review_gap(self, kind, event, message):
        self.gaps.add(message)
        self.reviewable[kind, event] = message

    def rows(self, sql, *params):
        for row in self.db.execute(sql, params):
            self.visits += 1
            require(self.visits <= 10000, "incomplete support, narrow the candidate domain")
            yield row

    def receipt(self, key):
        rows = list(self.rows("SELECT event FROM main.events WHERE receipt=?", text(key)))
        require(len(rows) <= 1, "ambiguous receipt")
        if not rows:
            self.gaps.add("missing origin " + key)
            return None
        return rows[0][0]

    def origin(self, name, spec, source=None):
        """Mirror native claim_inputs and Related::challenges in src/store/review.rs."""
        watched = defaultdict(list)
        if "receipt" in spec:
            fields(spec, "receipt", ["part"])
            n = self.receipt(spec["receipt"])
            if n is None:
                return
            watched[n].append(spec.get("part"))
        else:
            fields(spec, "claim review")
            claim, revision = text(spec["claim"]), spec["review"]
            require(type(revision) is int and revision > 0, "invalid review")
            latest = None
            for n, latest in self.rows(
                    "SELECT event,revision FROM main.reviews WHERE claim=? ORDER BY event", claim):
                self.matches[n].add(name)
                self.known.add(n)
                for target, part, disposition in self.rows(
                        "SELECT target,part,disposition FROM main.inputs WHERE event=? ORDER BY target", n):
                    watched[target].append(part)
                    self.selections.append(dict(event=n, claim=claim, revision=latest, target=target,
                                                part=part, disposition=disposition))
            if latest != revision:
                self.gaps.add("changed or missing claim " + claim)
        for n in watched:
            if None in watched[n]:
                self.whole.add(n)
            if source:
                self.origins[n].add(source)
            self.matches[n].add(name)
            self.known.add(n)
        self.replies(name, watched, source if "claim" in spec else None)

    def replies(self, name, watched, reviewed_source=None):
        # Parents always precede children. A selected reply reached through a
        # parent admits all descendants, even outside its own selected part.
        queue = list(watched)
        heapify(queue)
        reached = set()
        while queue:
            n = heappop(queue)
            spans = None
            if n in watched and n not in reached and None not in watched[n]:
                (body,), = self.rows("SELECT body FROM main.events WHERE event=?", n)
                spans = [span(body, part) for part in watched[n]]
            for child, relation, part in self.rows(
                    "SELECT event,relation,part FROM main.replies WHERE target=?", n):
                require(child > n and relation in ("challenges", "corrects", "withdraws", "corroborates"),
                        "invalid reply")
                if spans is not None and part is not None:
                    start, end = span(body, part)
                    if not any(a < end and start < b for a, b in spans):
                        continue
                if child in reached:
                    continue
                reached.add(child)
                self.matches[child].add("reply to " + name)
                if child not in watched:
                    heappush(queue, child)
                if relation != "corroborates":
                    if None not in watched.get(child, ()):
                        self.pending[child].add(name)
                    elif reviewed_source is not None:
                        self.settled[child].add(reviewed_source)
        return reached

    def coverage(self, scope):
        # A malformed envelope may have hidden its identity. Only the host
        # can exclude that exact finding from the current proof domain.
        excluded = index(scope.get("outside", {}), True)
        unresolved = 0
        for n, reason in self.rows("SELECT event,reason FROM main.gaps ORDER BY event LIMIT ?",
                                   33 + len(excluded)):
            if unresolved >= 32:
                self.gaps.add("further gaps, inspect the gaps relation")
                break
            if excluded and n not in self.matches:
                (receipt, raw), = self.rows("SELECT receipt,raw FROM main.events WHERE event=?", n)
                if receipt in excluded:
                    item = excluded[receipt]
                    fields(item, "finding reason")
                    require(item["finding"] == digest(json.loads(raw)["finding"]), "different finding")
                    self.outside[receipt] = dict(event=n, gap=reason, reason=text(item["reason"]))
                    continue
            unresolved += 1
            self.gaps.add(f"event {n}: {reason}")
        for missing in excluded.keys() - self.outside.keys():
            self.gaps.add("unconfirmed or relevant exclusion " + missing)

    def collect(self, scope):
        evidence = scope["evidence"]
        for source, spec in sorted(index(scope.get("origins", {}), True).items()):
            require(source in evidence["sources"], "unrecognized source origin")
            self.origin("source " + source, spec, source)
        for name, use in sorted(scope["population"].items()):
            if "receipt" in use:
                self.origin("use " + name, dict(receipt=use["receipt"]))

        # Reports sharing an execution don't create new observations. Multiple
        # opportunities within the same execution require distinct selectors.
        executions = index(scope["executions"], True)
        parts = index(scope.get("parts", {}), True)
        require(parts.keys() <= executions.keys() <= evidence["inventory"].keys(), "unknown execution")
        for key, target in evidence["inventory"].items():
            if target != scope["target"]:
                continue
            if key not in executions:
                self.gaps.add("unresolved execution identity " + key)
            elif executions[key] is not None:
                self.attempts[execution_id(executions[key])].add(key)
        for identity, keys in sorted(self.attempts.items()):
            if len(keys) > 1:
                require(len({text(parts.get(k)) for k in keys}) == len(keys), "duplicate opportunity")
            for sql in ("SELECT event FROM main.knowledge WHERE execution_id=?",
                        "SELECT event FROM main.mentions WHERE identity=?"):
                for n, in self.rows(sql, identity):
                    self.matches[n].add("execution " + identity)
        for condition in sorted(scope.get("conditions", {})):
            for n, in self.rows("SELECT event FROM main.conditions WHERE condition=?", text(condition)):
                self.matches[n].add("condition " + condition)

        # Follow exact incoming receipt references and native replies even for
        # new reports with unfamiliar names. Never use actor/run as evidence ID.
        queue = list(self.matches)
        seen = set(queue)
        for n in queue:
            (receipt, actor, source, revision, kind), = self.rows(
                "SELECT receipt,actor,source,source_revision,kind FROM main.events WHERE event=?", n)
            self.receipts[n] = dict(event=n, receipt=receipt, actor=actor, source=source,
                                    source_revision=revision, kind=kind)
            if not receipt:
                continue
            for parent, in self.rows("SELECT prior FROM main.successors WHERE event=?", n):
                self.matches[parent].add("earlier account of " + receipt)
                if parent not in seen:
                    queue.append(parent)
                    seen.add(parent)
            children = list(self.rows("SELECT event FROM main.successors WHERE prior=? LIMIT 2", n))
            if len(children) == 2:
                self.review_gap("fork", n, f"competing successors of event {n}")
            for child, in self.rows("SELECT event FROM main.refs WHERE target=?", receipt):
                self.matches[child].add("reference " + receipt)
                self.references[child].update(self.origins[n])
                if child not in seen:
                    queue.append(child)
                    seen.add(child)
            if n not in self.known and not any(m.startswith("reply to ") for m in self.matches[n]):
                for child in self.replies(receipt, {n: [None]}) - seen:
                    queue.append(child)
                    seen.add(child)
        self.coverage(scope)

    def classify(self, scope):
        # Bind a condition to the actual assertions of that source within
        # this target. Even a known execution may bear on a different claim.
        assertions = defaultdict(set)
        evidence = scope["evidence"]
        for observation, record in evidence["records"].items():
            if evidence["inventory"][observation] != scope["target"]:
                continue
            for source, literals in record["claims"].items():
                for literal in literals:
                    assertions[literal.removeprefix("!")].add((observation, source))

        def claims(target):
            fields(target, "atom", ["source", "observation", "unknown"])
            return {(obs, src) for obs, src in assertions[target["atom"]]
                    if target.get("source", src) == src and target.get("observation", obs) == obs}

        mapped = index(scope.get("objections", {}), True)
        conditions = scope.get("conditions", {})
        addresses = index(scope.get("accounted", {}), True)
        issues = list(sequence(scope.get("challenges", [])))
        leads = []
        for n, ref in sorted(self.receipts.items()):
            why = sorted(self.matches[n])
            receipt = ref["receipt"]
            identity = None
            for kind, identity, locator, revision in self.rows(
                    "SELECT kind,execution_id,source,revision FROM main.knowledge WHERE event=?", n):
                ref.update(kind=kind, execution_id=identity, locator=locator, revision=revision)
            for relation, target, part in self.rows(
                    "SELECT relation,target,part FROM main.replies WHERE event=?", n):
                ref["reply"] = dict(relation=relation, target=target, part=part)
            kind = ref["kind"]
            lead = dict(ref, matches=why, open_for=sorted(self.pending[n]))
            leads.append(lead)
            targets = []
            # An excerpt doesn't account for a separate hit elsewhere in
            # the same receipt. Keep that lead until someone checks it.
            unclassified = n not in self.known or (n not in self.whole and any(
                m.startswith(("execution ", "condition ", "reference ")) for m in why))
            # A use or source can also be an explicitly mapped objection.
            # A whole input for this claim settles its native reply only.
            if receipt in mapped:
                targets = sequence(mapped[receipt])
                require(targets, "empty objection mapping")
                if self.settled[n] and not self.pending[n] and not any(
                        m.startswith(("execution ", "condition ", "reference ")) for m in why):
                    targets = [item for item in targets if item.get("source") not in self.settled[n]]
            elif kind == "objection":
                # A condition label alone does not establish applicability.
                keys = [key for key, in self.rows(
                    "SELECT condition FROM main.conditions WHERE event=? ORDER BY condition", n)]
                for key in keys:
                    group = sequence(conditions.get(key, []))
                    applicable = False
                    for target in group:
                        for observation, source in claims(target):
                            if identity is not None:
                                applicable |= observation in self.attempts[identity]
                            else:
                                applicable |= source in self.references[n]
                    if applicable:
                        targets.extend(group)
                    else:
                        self.gaps.add(f"unmapped objection at event {n}")
            if targets:
                lead["withhold"] = targets
                for target in targets:
                    if claims(target):
                        issues.append(dict(target, reason=f"event {n}, receipt {receipt}"))
                    else:
                        self.gaps.add(f"unmapped premise at event {n}")
            elif self.pending[n] or kind == "objection":
                self.gaps.add(f"unmapped objection at event {n}")
            elif unclassified and kind in ("receipt", "observation", "interpretation", "refinement"):
                if receipt in addresses:
                    lead["accounted"] = text(addresses[receipt])
                elif not all(m.startswith("reply to ") for m in why):
                    self.review_gap("account", n, f"unclassified report at event {n}")
        for missing in mapped.keys() - {r["receipt"] for r in leads}:
            self.gaps.add("objection outside recovered scope " + missing)
        return leads, issues


def possible(node):
    """Can a route remain after withholding? Unknown alternatives stay open."""
    state = node["state"]
    if state in ("supported", "excluded"):
        return state == "supported"
    if "because" in node:
        reduce = any if node.get("op") == "any" else all
        return reduce(possible(child) for child in node["because"])
    # A challenged positive is unavailable, not false. Missing links,
    # contested exclusions and unresolved scope may still supply a route.
    return state != "conditional"


def compare(stated, withheld, closed, gaps, *, could=None):
    possible_route = possible(withheld) if could is None else could
    impact = "unknown"
    if not gaps:
        if withheld["state"] == "supported":
            impact = "survives"
        elif closed and stated["state"] == "supported" and not possible_route:
            impact = "lost_last"
    return dict(stated=stated, withheld=withheld, impact=impact, possible=possible_route)


def derive(scope, issues, gaps):
    population = index(scope["population"])
    checks = index(scope["checks"], True)
    require(checks.keys() <= population.keys() and len(population) <= 256, "unexpected or excessive uses")
    evidence = scope["evidence"]
    model = dict(format=1, target=text(scope["target"]), checks=checks)
    libraries = sequence(scope["libraries"])
    if libraries:
        before = Relations(evidence, model, libraries)
        after = Relations(evidence, dict(model, challenges=issues), libraries)
        closed = before.closed
    else:
        require(not checks, "rules need a library")
        inventory({k: v for k, v in evidence.items() if k in
                   ("scope", "through", "inventory", "sources", "records", "gaps")}, {})
        before = after = None
        closed = False

    evaluated = 0

    def evaluate(name, *values):
        nonlocal evaluated
        if not name or (values and values[0] not in before.domain):
            reason = "missing rule" if not name else "citation outside target"
            empty = leaf("unknown", "", gap=reason)
            return compare(empty, empty, False, gaps)
        trees = before.rule(text(name), *values), after.rule(name, *values)
        # Count actual bindings, including repeated and nested quantifiers
        # and the fixed citation attempted in each of the two readings.
        evaluated += 2 * len(values) + sum(1 for tree in trees for node in walk(tree) if "binding" in node)
        return compare(*trees, closed, gaps)

    uses = {}

    def visit(key, stack):
        if key in uses:
            return
        require(key in population and key not in stack, "unknown or cyclic prerequisite")
        use = population[key]
        fields(use, "source revision next cites requires", ["receipt"])
        for k in ("source", "revision", "next"):
            text(use[k])
        citations = identifiers(use["cites"])
        required = identifiers(use["requires"])
        for parent in required:
            visit(parent, stack | {key})
        check = checks.get(key, {})
        fields(check, "", ["goal", "citations"])
        rules = index(check.get("citations", {}), True)
        require(rules.keys() <= set(citations), "citation rule outside use")
        goal = evaluate(check.get("goal"))
        cites = {item: evaluate(rules.get(item), item) for item in citations}
        parts = [goal, *cites.values(), *(uses[p]["route"] for p in required)]

        def joint(engine, name):
            if not engine:
                return leaf("unknown", "", gap="missing rules")
            answer = combine("all", [part[name] for part in parts], engine.spend)
            # Preserve the DAG. Direct trees and prerequisites are already named.
            return dict(state=answer["state"], proofs=answer["proofs"])

        route = compare(joint(before, "stated"), joint(after, "withheld"), closed, gaps,
                        could=all(p["possible"] for p in parts))
        uses[key] = dict(use=use, goal=goal, citations=cites, requires=required, route=route)

    for key in sorted(population):
        visit(key, set())
    return uses, evaluated


def check(db, scope, through, *, reviewable=None):
    """Read the host's complete physical prefix at through, never a later view."""
    fields(scope, "format target evidence libraries population checks executions",
           ["conditions", "origins", "parts", "challenges", "objections", "accounted", "outside"])
    require(type(scope["format"]) is int and scope["format"] == 1, "unsupported proof declaration")
    require(len(encode(scope)) <= 1_000_000, "split the investigation")
    reader = Candidates(db)
    require(list(map(tuple, reader.rows("SELECT pin FROM main._state"))) == [(text(through),)],
            "support cutoff differs from physical prefix")
    reader.collect(scope)
    leads, issues = reader.classify(scope)
    if reviewable is not None:
        reviewable.update(reader.reviewable)
    gaps = sorted(reader.gaps)
    uses, evaluated = derive(scope, issues, gaps)
    evidence = scope["evidence"]
    target = scope["target"]
    coverage = dict(scope=evidence["scope"], through=evidence["through"], target=target,
                    members=sorted(k for k, t in evidence["inventory"].items() if t == target),
                    complete=evidence.get("complete", {}).get(target))
    answer = dict(format=1, evaluator=EVALUATOR, through=through, definition=digest(scope), coverage=coverage,
                  candidates=reader.visits + evaluated, projection_rows=reader.visits, evaluated=evaluated,
                  decoded=len(reader.outside), gaps=gaps, leads=leads,
                  selections=reader.selections, challenges=issues, uses=uses)
    if reader.outside:
        answer["outside"] = reader.outside
    require(len(encode(answer)) <= 8_000_000, "incomplete support, split the investigation")
    return answer
