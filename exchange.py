"""A bounded, declarative exchange. The trusted host supplies the stream and role.
No file lookup, transport, code loading or automatic local adoption.
"""

from datetime import date
import re
import subprocess

from compare import fields, require, text
from investigate import digest, encode


FORMAT = "basis-exchange/1"
STREAM = "origin audience topic"
COMMON = "format kind " + STREAM + " edition request"
DESCRIPTION = "question purpose revision cutoff scope limits"
ACCOUNT = "id by use artifact revision date decision reason remaining"
LIMIT = 256 * 1024


def strings(obj, keys):
    for key in keys.split():
        text(obj[key])


def sequence(value, empty=False):
    require(isinstance(value, list) and (empty or value), "expected a list")
    return value


def key(value):
    require(re.fullmatch("[A-Za-z0-9_-]{1,64}", text(value)), "invalid shared key")
    return value


def account(data):
    strings(data, ACCOUNT)
    require(date.fromisoformat(data["date"]).isoformat() == data["date"], "use YYYY-MM-DD")
    require(data["decision"] in ("relied", "rejected", "open", "corrected", "unchanged"),
            "unknown decision")


def check_stream(stream):
    fields(stream, STREAM)
    strings(stream, STREAM)
    require(stream["origin"] != stream["audience"], "need two operators")


def inspect(packet):
    """Reproduce the complete signed alternatives without a sender verdict."""
    require(len(encode(packet)) <= LIMIT, "split this exchange")
    require(isinstance(packet, dict) and packet.get("format") == FORMAT, "unsupported exchange")
    strings(packet, COMMON)
    check_stream({k: packet[k] for k in STREAM.split()})
    if packet["kind"] == "reply":
        fields(packet, COMMON + " " + ACCOUNT)
        account(packet)
        return dict(report=packet["decision"], reviewed=False)
    require(packet["kind"] == "offer", "unknown message")
    fields(packet, COMMON + " " + DESCRIPTION + " previous facts rules")
    strings(packet, DESCRIPTION)
    if packet["previous"] is not None:
        require(text(packet["previous"]) != packet["edition"], "self predecessor")
    states, seen = {}, set()
    facts, rules = packet["facts"], packet["rules"]
    require(isinstance(facts, dict) and isinstance(rules, dict) and facts and rules, "missing facts or rules")
    for name, fact in facts.items():
        key(name)
        fields(fact, "observation meaning yes no open")
        pair = text(fact["observation"]), text(fact["meaning"])
        require(pair not in seen, "duplicate observation and meaning")
        seen.add(pair)
        for group in ("yes", "no", "open"):
            for ground in sequence(fact[group], empty=True):
                text(ground)
        yes, no = bool(fact["yes"]), bool(fact["no"])
        unknown = fact["open"] or yes == no
        for literal, supports in ((name, yes), ("!" + name, no)):
            states[literal] = "open" if unknown else "supported" if supports else "excluded"
    results = {}
    for name, rule in rules.items():
        key(name)
        fields(rule, "meaning imports routes")
        text(rule["meaning"])
        for ref in sequence(rule["imports"], empty=True):
            text(ref)
        routes = []
        for route in sequence(rule["routes"]):
            require(all(text(lit) in states for lit in sequence(route)), "unresolved literal")
            values = {states[lit] for lit in route}
            routes.append("excluded" if "excluded" in values else "open" if "open" in values else "supported")
        state = "supported" if "supported" in routes else "open" if "open" in routes else "excluded"
        results[name] = dict(state=state, routes=routes)
    return dict(rules=results, literals=states)


def compare(before, after):
    """Even if a verdict survives, show changed grounds and competing definitions."""
    left, right = inspect(before)["rules"], inspect(after)["rules"]
    def delta(group):
        a, b = before[group], after[group]
        return sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    return dict(previous=before["edition"], facts=delta("facts"), rules=delta("rules"),
                states={k: [left.get(k, {}).get("state"), right.get(k, {}).get("state")]
                        for k in sorted(left.keys() | right.keys())})


class Projection:
    """Compile only the selected, finite goal. No policy or local verdict crosses.
    Work on the explanation tree, including unsuccessful and opposing witnesses.
    """

    def __init__(self, result, observations, sources, allow_gaps):
        self.inputs = result["inputs"]
        self.observations = observations
        self.allow_gaps = allow_gaps
        require(isinstance(allow_gaps, bool), "specify omission permission")
        self.sources = {text(s) for s in sequence(sources, empty=True)}
        require(self.sources <= self.inputs["evidence"]["sources"].keys(), "invalid source grant")
        require(isinstance(observations, dict) and
                len(set(observations.values())) == len(observations), "need distinct observation aliases")
        self.facts = {}
        self.names = {}
        self.remaining = 4096

    def literal(self, node):
        literal, observation = node["literal"], node["observation"]
        atom = literal.removeprefix("!")
        require(observation in self.observations, "decline: need authorized observation aliases")
        yes, no = node["supporting"], node["opposing"]
        if literal.startswith("!"):
            yes, no = no, yes
        missing = (set(yes) | set(no)) - self.sources
        issues = []
        if missing or node["challenges"] or node["gap"]:
            require(self.allow_gaps, "decline: disclosure permission required")
            if missing:
                issues.append("Incomplete grounds")
            if node["challenges"]:
                issues.append("Unresolved objection")
            if node["gap"]:
                issues.append("Evidence gap")

        def grounds(items):
            return [self.inputs["evidence"]["sources"][s] for s in items if s in self.sources]

        name = self.names.setdefault((observation, atom), "p" + str(len(self.names) + 1))
        self.facts[name] = dict(observation=text(self.observations[observation]),
                                meaning=self.inputs["libraries"][0]["atoms"][atom],
                                yes=grounds(yes), no=grounds(no), open=issues)
        return ("!" if literal.startswith("!") else "") + name

    def expand(self, node):
        if "literal" in node:
            return [[self.literal(node)]]
        if "rule" in node:
            return self.expand(node["because"][0])
        if "selected" in node:  # Static identity filter in a finite domain.
            return [[]] if node["state"] == "supported" else []
        op = node.get("op")
        require(op in ("all", "any"), "unsupported import, join or open domain")
        result = [[]] if op == "all" else []
        for child in node["because"]:
            rows = self.expand(child)
            if op == "any":
                result.extend(rows)
            else:
                joined = []
                for left in result:
                    for right in rows:
                        self.remaining -= 1 + len(left) + len(right)
                        require(self.remaining >= 0, "split alternatives")
                        joined.append(list(dict.fromkeys(left + right)))
                result = joined
        return result

    def rule(self, item):
        require(item["use"] and not item["requires"] and item["citation"] is None,
                "select a self-contained goal without extra obligations")
        routes = self.expand(item["goal"])
        require(routes and all(routes), "need explicit grounds")
        definitions = self.inputs["libraries"][0]["definitions"]
        return dict(meaning=definitions[item["use"]["goal"]]["why"],
                    imports=[name + " — " + definitions[name]["why"] for name in sorted(item["rules"])],
                    routes=routes)

def project(host, stream, at, name, checks, description, edition, request, previous,
            observations, sources, allow_gaps, holds):
    """A private preview always comes before a disclosure decision."""
    fields(description, DESCRIPTION)
    result = host.evaluate(name, at)
    require(not result["workstream"]["invalid"], "repair invalid work before transfer")
    compiler = Projection(result, observations, sources, allow_gaps)
    rules = {key(k): compiler.rule(result["checks"][k]) for k in sequence(checks)}
    # An identity filter can leave unused premises. Never serialize them.
    used = {lit.removeprefix("!") for rule in rules.values() for row in rule["routes"] for lit in row}
    facts = {k: compiler.facts[k] for k in used}
    for name_key, reason in holds.items():
        require(allow_gaps and name_key in facts, "unapproved or unknown held premise")
        facts[name_key]["open"].append(text(reason))
    packet = dict(stream, **description, format=FORMAT, kind="offer", previous=previous,
                  edition=edition, request=request, rules=rules, facts=facts)
    # Surface prose, including challenges with no mapping, for a local decision.
    review = dict(selection=result["selection"], at=at, name=name, checks=checks,
                  leads=[r["receipt"] for r in result["leads"]],
                  replies=[r["receipt"] for r in result["linked_replies"]],
                  signals={k: result["checks"][k]["signals"] for k in checks})
    return packet, review


class History:
    """Replay one stream at a fixed pin. Concurrent conflicts stop further use."""

    def __init__(self, host, stream, at):
        self.stream = stream
        self.at = at
        self.label = "exchange-" + digest(stream)
        self.latest = None
        self.offers = {}
        self.replies = {}
        self.records = []
        for row, value in host.exchange_entries(at, self.label):
            msg = value["packet"]
            inspect(msg)
            if not self.existing(msg):
                item = dict(value, receipt=row["receipt"], event=row["event"], actor=row["actor"])
                self.records.append(item)
                if msg["kind"] == "offer":
                    self.offers[msg["edition"]] = item
                    self.latest = msg["edition"]
                else:
                    self.replies[msg["id"]] = item

    def existing(self, msg):
        require(all(msg[k] == v for k, v in self.stream.items()), "wrong exchange stream")
        edition = msg["edition"]
        if msg["kind"] == "offer":
            old = self.offers.get(edition)
            if not old:
                require(msg["previous"] == self.latest, "missing predecessor or competing edition")
                require(all(r["packet"]["request"] != msg["request"] for r in self.offers.values()),
                        "request already used")
        else:
            require(edition in self.offers and self.offers[edition]["packet"]["request"] == msg["request"],
                    "unmatched request or edition")
            old = self.replies.get(msg["id"])
        if old:
            require(msg == old["packet"], "conflicting identity, suspend reliance")
        return old

    def read(self, current=None, edition=None):
        latest = self.latest
        require(edition is None or edition in self.offers, "edition unavailable")
        if current is not None:
            fields(current, "edition request")
            strings(current, "edition request")
        currency = "unverified"
        if current and latest:
            currency = "matches pointer" if all(
                self.offers[latest]["packet"][k] == v for k, v in current.items()) else "mismatch"
        output = dict(at=self.at, latest=latest, currency=currency, reviewed=False,
                      records=[dict(event=r["event"], receipt=r["receipt"], actor=r["actor"],
                                    direction=r["direction"], edition=r["packet"]["edition"],
                                    request=r["packet"]["request"], use=r["packet"].get("use"),
                                    artifact=r["packet"].get("artifact"), revision=r["packet"]["revision"],
                                    decision=r["packet"].get("decision"),
                                    historical=r["packet"]["edition"] != latest) for r in self.records])
        if edition:
            item = self.offers[edition]
            packet = item["packet"]
            output.update(offer=item, historical=edition != latest, calculation=inspect(packet),
                          reports=[r for r in self.replies.values() if r["packet"]["edition"] == edition])
            if packet["previous"]:
                output["changes"] = compare(self.offers[packet["previous"]]["packet"], packet)
        return output


def handle(host, op, *, packet=None, stream=None, operator=None, at=None, approve=None, **kwargs):
    """Inspect without recording. Require an explicit recipient or author for every write."""
    if op == "inspect":
        return inspect(packet)
    if op == "exchanges" and stream is None:
        return host.find_exchanges(at=host.head(at)["pin"], **kwargs)
    check_stream(stream)
    if op == "exchanges":
        return History(host, stream, host.head(at)["pin"]).read(**kwargs)
    require(operator in (stream["origin"], stream["audience"]), "wrong local party")
    pin = host.head()["pin"]
    require(at is None or pin == at, "new arrivals, preview again")
    log = History(host, stream, pin)
    if log.latest:
        authored = log.offers[log.latest]["direction"] == "out"
        require(authored == (operator == stream["origin"]), "use a separate project for each operator")
    local = {}
    if op == "receive":
        require(not kwargs and approve is None, "unexpected receive option")
        calculation = inspect(packet)
        recipient = "origin" if packet["kind"] == "reply" else "audience"
        require(operator == stream[recipient], "wrong recipient")
        direction = "in"
    else:
        require(packet is None, "generate from local inputs")
        direction = "local" if op == "rely" else "out"
        if op == "offer":
            require(operator == stream["origin"], "wrong origin")
            packet, local = project(host, stream, pin, **kwargs)
        else:
            require(op == "rely" or op == "reply" and operator == stream["audience"], "wrong author")
            fields(kwargs, ACCOUNT + " edition request")
            packet = dict(stream, **kwargs, format=FORMAT, kind="reply")
        calculation = inspect(packet)
    existing = log.existing(packet)
    if existing:
        require(existing["direction"] == direction, "direction conflict")
        if direction != "out":
            return dict(delivery="duplicate", receipt=existing["receipt"], at=pin)
        require(log.latest == packet["edition"], "inspect historical messages at their own cutoff")
        if op == "offer":
            require(all(local[k] == existing["local"][k] for k in ("name", "selection", "checks")),
                    "different selection, use a new edition")
    if packet["kind"] == "reply":
        original = log.offers[packet["edition"]]
        if direction == "in":
            require(original["direction"] == "out", "wrong original sender")
            local = dict(name=original["local"]["name"], selection=original["local"]["selection"])
        if direction == "out":
            require(original["direction"] == "in", "wrong original recipient")
    value = dict(packet=packet, direction=direction, local=local)
    if direction == "out":
        approval = digest([pin, value])
        if approve is None:
            return dict(preview=packet, at=pin, local=local, digest=approval, calculation=calculation,
                        recorded=existing["receipt"] if existing else None)
        require(at and approve == approval, "preview required for these exact inputs")
        if existing:
            require(host.head()["pin"] == pin, "new arrivals, preview again")
            return dict(delivery="duplicate", receipt=existing["receipt"], at=pin, reviewed=False, packet=packet)
    # Store unreviewed evidence only. No publication, acknowledgment of remote
    # delivery, or installation of imported rules as local policy.
    result = host.record_exchange(log.label, value)
    if result["delivery"] != "received":
        return result
    try:
        after = History(host, stream, host.head()["pin"])
        record = after.existing(packet)
        require(record and record["direction"] == direction, "verify committed delivery")
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError):
        # The write committed. A conflicting concurrent arrival or a failed
        # readback must not be reported as no dispatch.
        return dict(result, reviewed=False, hold="Inspect committed exchange history before further use")
    result.update(at=after.at, reviewed=False, latest=after.latest, historical=packet["edition"] != after.latest)
    if direction == "out":
        prefix, event = pin.rsplit(":", 1)
        if result["event"] != int(event) + 1 or after.at != prefix + ":" + str(result["event"]):
            return dict(result, hold="Concurrent arrival. Inspect the recorded message and preview again.")
        result["packet"] = packet
    return result
