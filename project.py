"""Read scoped observations and derive advisory work. Never accept changed evidence."""
from functools import lru_cache
from hashlib import sha256
import json
import os
from pathlib import Path
import posixpath
import re
import subprocess


def _headings(text):
    """Skip top-level fenced examples without changing offsets into the source."""
    fence = None
    for token in re.finditer(r"^(?:(#{1,6}) +(.+)| {0,3}(`{3,}|~{3,})(.*))$", text, re.M):
        if fence:
            if token[3] and token[3].startswith(fence) and not token[4].strip(" \t"):
                fence = None
        elif token[1]:
            yield token
        elif token[3][0] == "~" or "`" not in token[4]:
            fence = token[3]


def _section(text, anchor):
    """Use the same boundaries for hashing and for finding overlapping sections."""
    headings = list(_headings(text))
    matches = [h for h in headings if re.sub(r"[^\w -]", "", h[2].lower()).strip().replace(" ", "-") == anchor]
    if len(matches) != 1:
        return None
    start = matches[0]
    stop = next((h.start() for h in headings if h.start() > start.start()
                 and len(h[1]) <= len(start[1])), len(text))
    return start.start(), stop


def git_reader(root, revision):
    """Read local Git objects as data. Never execute code from another revision."""
    if not revision.strip():
        raise ValueError("Choose a Git revision")
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1")

    sha = subprocess.check_output(["git", "rev-parse", "--verify", "--end-of-options", revision + "^{commit}"],
                                  cwd=root, env=env).decode().strip()

    @lru_cache(maxsize=None)
    def read_base(name):
        # Git prints canonical tree names even for a citation like ./README.md.
        path = Path(name)
        if path.anchor or not path.parts or ".." in path.parts or ".git" in path.parts:
            raise ValueError("Invalid Git path " + name)
        name = path.as_posix()
        # A symlink is itself a blob. Never present its target path as the document.
        entry = subprocess.check_output(["git", "--literal-pathspecs", "ls-tree", "--full-tree",
                                         "-z", sha, "--", name], cwd=root, env=env)
        header, _, path = entry.partition(b"\t")
        if path != name.encode("utf-8") + b"\0" or not header.startswith((b"100644 ", b"100755 ")):
            return None
        oid = header.split()[2].decode("ascii")
        return subprocess.check_output(["git", "cat-file", "blob", oid], cwd=root, env=env).decode("utf-8")

    return sha, read_base


def source_text(root, source, read=None):
    """Read one recorded text file or uniquely named Markdown section."""
    name, _, anchor = source.partition("#")
    relative = Path(name)
    if (relative.anchor or not relative.parts or ".." in relative.parts or ".git" in relative.parts
            or relative.as_posix() in ("NEXT.md", "simplex.html", "project.json", "work.json")):
        raise ValueError(f"Invalid project source {source}")
    if read is None:
        # A Git reader must be independent of the working tree, including local links.
        path = (root / name).resolve()
        if root.resolve() not in path.parents:
            raise ValueError(f"Invalid project source {source}")
        if not path.is_file():
            return None
        text = path.read_text(encoding="utf-8")
    else:
        text = read(name)
    if text is None:
        return None
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if anchor:
        if not name.endswith(".md") or not re.fullmatch("[a-z0-9-]+", anchor):
            raise ValueError(f"Use a plain Markdown heading in {source}")
        span = _section(text, anchor)
        if span is None:
            return None
        text = text[span[0]:span[1]].rstrip()
    return text


def evidence_warning(root, task):
    """Describe an unavailable result citation without changing its recorded outcome."""
    ref = task.get("evidence")
    if not ref or ref.startswith("https://"):
        return None
    name, _, anchor = ref.partition("#")
    destination = f'for {task["id"]}: {ref}'
    if not (root / name).is_file():
        return f"Missing evidence file {destination}"
    if anchor and name.endswith(".md"):
        try:
            if source_text(root, ref) is None:
                return f"Missing or ambiguous evidence section {destination}"
        except (OSError, ValueError) as exc:
            return f"Cannot read evidence section {destination} ({exc})"
    return None


def fingerprint(root, source, read=None):
    text = source_text(root, source, read)
    return None if text is None else sha256(text.encode()).hexdigest()


def require(entry, *keys):
    for key in keys:
        if not isinstance(entry.get(key), str) or not entry[key].strip():
            raise ValueError(f"Expected project text for {key}")


def observations(root, state, *, read=None):
    facts = {}
    for key, fact in state["facts"].items():
        require(fact, "source", "observed", "sha256")
        if not re.fullmatch("[0-9a-f]{64}", fact["sha256"]):
            raise ValueError(f"Invalid reviewed digest for {key}")
        actual = fingerprint(root, fact["source"], read=read)
        status = "missing or ambiguous" if actual is None else (
            "unchanged" if actual == fact["sha256"] else "changed")
        facts[key] = dict(fact, actual=actual, status=status)
    return facts


def load(root):
    return json.loads((root / "project.json").read_text(encoding="utf-8"))


def probe_review(entry, probe, facts):
    """Bind a specific proposed finding to the question and its scoped sources."""
    require(entry, "condition")
    require(probe, "question", "check")
    refs = probe["basis"]
    if (not isinstance(refs, list) or not refs or len(set(refs)) != len(refs)
            or set(refs) - set(entry["basis"])):
        raise ValueError("A probe needs distinct observations from its own commitment")
    inputs = {key: [facts[key][field] for field in ("source", "observed", "sha256")]
              for key in [entry["intent"], *refs]}
    if "finding" not in probe:
        return None
    finding = probe["finding"]
    if not isinstance(finding, dict):
        raise ValueError("Expected a probe finding")
    require(finding, "outcome", "evidence")
    if "reviewed" in finding:
        require(finding, "reviewed")
    if (finding["outcome"] not in ("Gap", "Answered") or finding["evidence"] not in refs
            or ("reviewed" in finding and not re.fullmatch("[0-9a-f]{64}", finding["reviewed"]))):
        raise ValueError("Invalid probe finding")
    subject = [entry["condition"], probe["question"], probe["check"],
               entry["intent"], sorted(refs), inputs, finding["outcome"], finding["evidence"]]
    return sha256(json.dumps(subject, sort_keys=True).encode()).hexdigest()


def probe_readings(entry, facts):
    """A check can be answered without establishing the full condition."""
    if "condition" in entry:
        require(entry, "condition")
    result = {}
    probes = entry.get("probes", {})
    if not isinstance(probes, dict):
        raise ValueError("Expected named probes")
    for name, probe in probes.items():
        if not name.strip() or not isinstance(probe, dict):
            raise ValueError("Expected a named probe")
        key = probe_review(entry, probe, facts)
        stale = [r for r in [entry["intent"], *probe["basis"]] if facts[r]["status"] != "unchanged"]
        status = "Recheck" if stale else "Open"
        reading = dict(question=probe["question"], check=probe["check"], basis=probe["basis"],
                       review_key=None if stale else key)
        if "finding" in probe:
            finding = probe["finding"]
            if stale or finding.get("reviewed") != key:
                status = "Recheck"
                reading["proposed"] = dict(outcome=finding["outcome"], evidence=finding["evidence"])
            else:
                status = finding["outcome"]
                reading["evidence"] = finding["evidence"]
        result[name] = dict(reading, status=status)
    return result


def derive(state, facts, items, reviews):
    """Keep human readings separate from content checks and task outcomes."""
    require(state, "milestone", "update", "record")
    if not state["commitments"] or state["record"] not in facts:
        raise ValueError("Missing commitments or progress record")
    rows, covered, used = [], set(), set()
    for key, entry in state["commitments"].items():
        require(entry, "goal", "intent", "assessment", "reopen")
        if "step" in entry:
            require(entry, "step", "gap")
        if "gap" in entry:
            require(entry, "gap", "step")
        refs = [entry["intent"], *entry["basis"]]
        tasks = entry.get("work", [])
        for ids, available in [(refs, facts), (tasks, items)]:
            if len(set(ids)) != len(ids) or set(ids) - available.keys():
                raise ValueError(f"Unknown or repeated reference in {key}")
        used.update(refs)
        covered.update(tasks)
        stale = [f for f in refs if facts[f]["status"] != "unchanged"]
        probes = probe_readings(entry, facts)
        pending = [p for p in probes.values() if p["status"] != "Answered"]
        if stale:
            reason = ", ".join(f'{facts[f]["source"]} ({facts[f]["status"]})' for f in stale)
            action = "Recheck the affected conclusion against " + reason + "."
            kind = "Review source"
        elif not entry["basis"]:
            kind, action = "Missing evidence", "Find evidence for this commitment before relying on it."
        elif pending:
            kind = "Check condition"
            action = " ".join(p["check"] for p in pending)
        elif entry.get("gap"):
            kind, action = "Open question", entry["step"]
        else:
            kind, action = "Monitor", ""
        rows.append(dict(entry, id=key, refs=refs, stale=stale, kind=kind, action=action, probes=probes))

    # A decision may depend on a narrower set of observations than its whole goal.
    # Unreviewed tasks still work. Never refresh the reviewed versions here.
    brief_reviews = {}
    for key, refs in state.get("briefs", {}).items():
        task = items.get(key, {})
        if task.get("brief", {}).get("kind") not in ("now", "later"):
            raise ValueError(f"Expected a decision brief for {key}")
        if not isinstance(refs, list) or not refs or len(set(refs)) != len(refs) or set(refs) - facts.keys():
            raise ValueError(f"Invalid observation list for brief {key}")
        used.update(refs)
        if task.get("evidence"):
            continue
        reasons = [f'{facts[k]["source"]} ({facts[k]["status"]})'
                   for k in sorted(refs) if facts[k]["status"] != "unchanged"]
        if task["source"] not in {facts[k]["source"] for k in refs}:
            reasons.append("the task points outside the reviewed sources")
        if reasons:
            brief_reviews[key] = "Recheck the decision brief against " + ", ".join(reasons) + "."
    unused = set(facts) - used
    if unused:
        raise ValueError(f"Unconnected observations: {sorted(unused)}")
    outstanding = [k for k, t in items.items() if not t.get("evidence")]
    if set(outstanding) - covered:
        raise ValueError(f"Connect outstanding work to a commitment: {sorted(set(outstanding) - covered)}")
    # A wait blocks its own task. Only an explicit, unresolved request needs the operator.
    decisions = [k for k in outstanding if items[k].get("brief", {}).get("kind") == "now"]
    recheck = {k for row in rows if row["kind"] in ("Review source", "Missing evidence", "Check condition")
               for k in row.get("work", [])}
    # Reconsider existing advice before relying on it. Preserve unaffected alternatives.
    actions = [row for row in rows if row["action"]]
    actions.sort(key=lambda row: row["kind"] == "Open question")
    return dict(milestone=state["milestone"], update=state["update"], record=state["record"],
                facts=facts, rows=rows, order=[row["id"] for row in actions],
                reviews=reviews, outstanding=outstanding, decisions=decisions,
                briefs=state.get("briefs", {}), brief_reviews=brief_reviews,
                recheck_options=[k for k in outstanding if reviews or k in recheck or k in brief_reviews])


def task_view(plan, task):
    """Share the current reading between search, the reader and a worker."""
    key = task["id"]
    view = dict(task)
    if task.get("evidence"):
        for field in ("brief", "question", "wait"):
            view.pop(field, None)
        return view
    checks = []
    for ref in plan.get("briefs", {}).get(key, []):
        fact = plan["facts"][ref]
        checks.append(dict(source=fact["source"], status=fact["status"]))
    if checks:
        view["checked_sources"] = checks
    if key in plan.get("recheck_options", []):
        reasons = [plan["brief_reviews"][key]] if key in plan.get("brief_reviews", {}) else []
        reasons.extend(row["action"] for row in plan["rows"]
                       if key in row.get("work", []) and row["kind"] in ("Review source", "Missing evidence", "Check condition"))
        view["recheck"] = reasons + plan["reviews"]
        kind = task.get("brief", {}).get("kind")
        if kind in ("now", "later"):
            view["brief"] = dict(kind=kind)
    return view


def handoff(root, plan, items, key):
    """A local reading of one task, with the immediate paths to check."""
    task = task_view(plan, items[key])
    if warning := evidence_warning(root, task):
        task["evidence_warning"] = warning
    prerequisites = []
    for k in task.get("after", []):
        item = items[k]
        entry = {field: item[field] for field in ("id", "title", "evidence", "wait") if field in item}
        if warning := evidence_warning(root, item):
            entry["evidence_warning"] = warning
        prerequisites.append(entry)
    return dict(task=task, decision_due=key in plan["decisions"],
                goals=[row["goal"] for row in plan["rows"] if key in row.get("work", [])],
                prerequisites=prerequisites,
                scope="Local records only. Check the cited sources and current authority before acting. "
                      "This reading grants no permission.")


def _dependents(items):
    children = {}
    for key, task in items.items():
        for dependency in task.get("after", []):
            children.setdefault(dependency, set()).add(key)
    return children


def _affected(children, readers):
    """Follow even completed intermediate tasks. Reachability only suggests where to look."""
    affected, pending = set(), list(readers)
    while pending:
        key = pending.pop()
        if key not in affected:
            affected.add(key)
            pending.extend(children.get(key, ()))
    return affected


def citations(root, state, items, source, *, passage=False, read=None, with_observations=False):
    """Direct local citations only. Never widen the work or dependency graph."""
    name = source.partition("#")[0]
    if (not name.endswith(".md") or "://" in name or Path(name).is_absolute()
            or ".." in Path(name).parts or ".git" in Path(name).parts):
        raise ValueError("Choose a recorded local Markdown source")
    groups = {}

    def add(ref, entry):
        if ref.partition("#")[0] == name and (not passage or ref == source):
            groups.setdefault(ref, []).append(entry)

    if not isinstance(state["facts"], dict):
        raise ValueError("Expected project observations")
    for key, fact in state["facts"].items():
        if not isinstance(fact["source"], str):
            raise ValueError("Expected a source for " + key)
        add(fact["source"], dict(role="observation", id=key, reviewed=fact["sha256"]))
    for key, item in items.items():
        for role in ("source", "evidence"):
            if role in item:
                add(item[role], dict(role=role, id=key))

    if not groups:
        raise ValueError("No recorded citation for this " + ("exact passage" if passage else "file"))
    if read is None and any((root / part).is_symlink() for part in [Path(name), *Path(name).parents] if part.parts):
        raise ValueError("Use a recorded local file without symbolic links")
    body = source_text(root, name, read)
    digest = sha256(body.encode()).hexdigest() if body is not None else None
    rows = []
    for ref, links in groups.items():
        text = source_text(root, ref, read=lambda _: body)
        actual = sha256(text.encode()).hexdigest() if text is not None else None
        for link in links:
            prior = link.pop("reviewed", None)
            if link["role"] == "observation":
                if not isinstance(prior, str) or not re.fullmatch("[0-9a-f]{64}", prior):
                    raise ValueError("Invalid reviewed digest for " + link["id"])
                if passage:
                    link["reviewed"] = prior
                if with_observations:
                    fact = state["facts"][link["id"]]
                    require(fact, "observed")
                    link["observed"] = fact["observed"]
            if actual is None:
                link["status"] = "missing or ambiguous"
            elif prior is None:
                link["status"] = "unversioned"
            else:
                link["status"] = "unchanged" if prior == actual else "changed"
        row = dict(source=ref, citations=links, bytes=len(text.encode()) if text is not None else None)
        if passage:
            row.update(text=text, sha256=actual)
        rows.append(row)
    scope = ("Current local Markdown. " if read is None else "Markdown at the specified commit. ")
    return dict(file=name, file_sha256=digest, passages=rows,
                scope=scope + "Direct citations only. A match cannot establish what a worker saw, "
                              "whether an interpretation holds or whether work is authorized.")


def url_mentions(root, plan, items, *, read=None):
    """Read each recorded passage once for a local group of URL lookups."""
    return _mentions(root, plan, items, read=read, local=False)


def _local_target(passage, target):
    """Resolve simple relative links as names, without visiting the destination."""
    name, sep, anchor = target.partition("#")
    if name.startswith("/") or any(c in name for c in ":\\?"):
        return None
    source = passage.partition("#")[0]
    path = posixpath.normpath(posixpath.join(posixpath.dirname(source), name) if name else source)
    if path in (".", "..") or path.startswith("../") or ".git" in path.split("/"):
        return None
    return path + sep + anchor


def _mentions(root, plan, items, *, local, read=None):
    links, unread = [], []
    prefix = "" if local else "https://"
    inline = re.compile(r"(?<!!)\[([^\]\n]*)\]\((" + prefix + r"[^\s()]+)\)")
    passages = {}
    for fact in plan["facts"].values():
        if not isinstance(fact, dict):
            raise ValueError("Expected an observation with a source")
        require(fact, "source")
        # A second, more recent reading of the same passage cannot
        # settle a separate conclusion based on an older version.
        ref = fact["source"]
        status = fact.get("status", "unversioned")
        if ref not in passages or status == "changed":
            passages[ref] = status
    for task in items.values():
        for role in ("source", "evidence"):
            if role in task:
                passages.setdefault(task[role], "unversioned")
    for passage, status in passages.items():
        if passage.startswith("https://") or not passage.partition("#")[0].endswith(".md"):
            continue
        try:
            text = source_text(root, passage, read)
        except (OSError, ValueError):
            if not local:
                raise
            text = None
        if text is None:
            unread.append(passage)
            continue
        for label, target in inline.findall(text):
            if local:
                target = _local_target(passage, target)
            if target:
                links.append((target, passage, label, status))
    return links, unread


SOURCE_SCOPE = ("Local records only. Mentions are reading leads and imply no dependency or "
                "decision. A match suggests where to inspect, and an empty "
                "result cannot rule out other dependencies. Follow --task ID and check the cited "
                "evidence and current authority. This lookup grants no permission.")


def repository_key(source):
    """Compare citations across the in-place rename. Keep the cited URL for display."""
    old = "https://github.com/lossyrob/simplex/"
    if source.startswith(old):
        return "https://github.com/lossyrob/commonbasis/" + source[len(old):]
    return source


def _source_reading(row, matched, facts, readings):
    """Only follow the probe's declared inputs. Sharing a goal is insufficient."""
    def include(key):
        fact = facts[key]
        item = dict(source=fact["source"], status=fact["status"])
        if fact["status"] == "unchanged":
            item["observed"] = fact["observed"]
        readings[key] = item

    include(row["intent"])
    for key in matched:
        include(key)
    result = dict(intent=row["intent"])
    if "condition" in row:
        result["condition"] = row["condition"]
    probes = {}
    for name, probe in row["probes"].items():
        inputs = [row["intent"], *probe["basis"]]
        via = [key for key in inputs if key in matched]
        if not via:
            continue
        item = dict(via=via, question=probe["question"], status=probe["status"], check=probe["check"])
        if "evidence" in probe:
            include(probe["evidence"])
            item["evidence"] = probe["evidence"]
        stale = [key for key in inputs if facts[key]["status"] != "unchanged"]
        if stale:
            item["stale"] = stale
            for key in stale:
                include(key)
        probes[name] = item
    result["probes"] = probes
    return result


def source_work(root, plan, items, source, *, scan=None, with_observations=False):
    """Trace locally recorded references without fetching any external sources."""
    name, _, anchor = source.partition("#")
    if not name.strip():
        raise ValueError("Supply a file or URL, optionally followed by #fragment.")

    @lru_cache(maxsize=None)
    def local_text(ref):
        return source_text(root, ref)

    def citation(role, ref, **details):
        path, _, fragment = ref.partition("#")
        if repository_key(name) != repository_key(path):
            return None
        match = "exact" if anchor == fragment else ("whole" if anchor else "fragment")
        if anchor and fragment and anchor != fragment:
            # Child edits change a cited parent. Only open a recorded local
            # path and never infer containment from the spelling of an anchor.
            if role == "mention" or path.startswith("https://") or not path.endswith(".md"):
                return None
            text = local_text(path)
            if text is None:
                return None
            a, b = _section(text, anchor), _section(text, fragment)
            if not a or not b or b[0] >= a[1] or a[0] >= b[1]:
                return None
            match = "parent" if b[0] < a[0] else "child"
        return dict(role=role, source=ref, match=match, **details)

    via = {}
    views = {key: task_view(plan, task) for key, task in items.items()}
    for key, task in views.items():
        for role in ("source", "evidence"):
            if role in task and (link := citation(role, task[role])):
                via.setdefault(key, []).append(link)
        for check in task.get("checked_sources", []):
            if link := citation("decision", check["source"], status=check["status"]):
                via.setdefault(key, []).append(link)

    goals, readings = [], {}
    for row in plan["rows"]:
        links = []
        for ref in row["refs"]:
            fact = plan["facts"][ref]
            role = "intent" if ref == row["intent"] else "basis"
            if link := citation(role, fact["source"], status=fact["status"]):
                if with_observations:
                    link["observation"] = ref
                links.append(link)
        if links:
            goal = dict(id=row["id"], goal=row["goal"], via=links)
            if with_observations:
                matched = [link["observation"] for link in links]
                goal.update(_source_reading(row, matched, plan["facts"], readings))
            goals.append(goal)
            for key in row.get("work", []):
                via.setdefault(key, []).append(dict(role="goal", id=row["id"]))

    affected = _affected(_dependents(items), via)
    recorded, outstanding = [], []
    for key, view in views.items():
        if key not in affected:
            continue
        # Keep the lookup compact. Follow --task for the full reading and any current options.
        fields = ("id", "title", "source", "evidence", "question", "wait", "recheck")
        result = {field: view[field] for field in fields if field in view}
        result["via"] = via.get(key, []) + [dict(role="after", id=k)
                                            for k in view.get("after", []) if k in affected]
        if "evidence" in view:
            if warning := evidence_warning(root, view):
                result["evidence_warning"] = warning
                for link in result["via"]:
                    if link["role"] == "evidence":
                        link["status"] = "unavailable"
            recorded.append(result)
        else:
            result["decision_due"] = key in plan["decisions"]
            if view.get("brief"):
                result["attention"] = view["brief"]["kind"]
                if result["attention"] == "info":
                    result["revisit"] = view["brief"]["revisit"]
            outstanding.append(result)
    # Prose can suggest where to read. Keep it out of the dependency traversal above.
    mentions = {}
    if name.startswith("https://"):
        links, unread = url_mentions(root, plan, items) if scan is None else scan
    else:
        links, unread = _mentions(root, plan, items, local=True)
    for target, passage, label, status in links:
        if link := citation("mention", target, passage=passage, label=label, status=status):
            mentions.setdefault((passage, target), link)
    result = dict(source=source, outstanding=outstanding, recorded=recorded, goals=goals,
                  mentions=sorted(mentions.values(), key=lambda m: "#" not in m["source"]),
                  unread_passages=unread, scope=SOURCE_SCOPE)
    if with_observations:
        result["observations"] = readings
        result["scope"] += (" Recorded readings are interpretations. Verify current sources and look "
                            "beyond matched probes. Use --probes for all inputs and open questions.")
    return result


def _unordered(record, *fields):
    """Only membership matters in these lists. Leave other fields intact."""
    return dict(record, **{field: frozenset(record.get(field, ())) for field in fields})


def _goal_links(state):
    links = {}
    for key, row in state["commitments"].items():
        for role, ids in (("Intent", [row["intent"]]), ("Evidence", row["basis"]),
                          ("Task", row.get("work", []))):
            for ref in ids:
                links.setdefault((role, ref), set()).add(key)
    return links


def _members(ids):
    return json.dumps(sorted(ids), ensure_ascii=False)


def _open_routes(before, current):
    """Find today's open work through either snapshot, without mixing their edges."""
    prior, latest = _dependents(before), _dependents(current)
    outstanding = {key for key, task in current.items() if not task.get("evidence")}

    def routes(keys):
        was = _affected(prior, keys & before.keys())
        now = _affected(latest, keys & current.keys())
        return now & outstanding, (was - now) & outstanding

    return routes


def _route_summary(now, former):
    if former:
        return f"open work via current links {_members(now)} · via base only {_members(former)}"
    return f"open work {_members(now)}"


def task_inputs(root, before, current, read_base):
    """Compare the contents of stable local task links, separately from edits to the links."""
    uses, routes = {}, _open_routes(before, current)
    for key, task in current.items():
        for role in ("source", "evidence"):
            ref = task.get(role)
            if ref and before.get(key, {}).get(role) == ref and not ref.startswith("https://"):
                uses.setdefault(ref, []).append((key, role))

    lines = []
    for ref, readers in sorted(uses.items()):
        old = fingerprint(root, ref, read_base)
        now = fingerprint(root, ref)
        if old is not None and old == now:
            continue
        if old is None:
            reason = "unavailable in both" if now is None else "unavailable at base"
        else:
            reason = "unavailable in checkout" if now is None else "changed"
        impact = _route_summary(*routes({key for key, role in readers}))
        direct = ", ".join(f"{k} {role}" for k, role in sorted(readers))
        lines.append(f"- {ref} ({reason}) — {direct} · {impact}")
    return lines


def _wording(label, before, after, fields):
    def quote(value):
        return "(absent)" if value is None else json.dumps(value, ensure_ascii=False)

    for field in fields:
        a, b = before.get(field), after.get(field)
        if a != b:
            yield f"- {label} {field} — {quote(a)} → {quote(b)}"


def observation_edits(before, after, passages):
    """Compare attribution and wording only at the selected addresses."""
    def stated(facts):
        readings = {}
        for key, fact in facts.items():
            # Reserve null in the comparison for an absent observation at this address.
            require(fact, "source", "observed")
            if fact["source"] in passages:
                readings[(fact["source"], key)] = fact["observed"]
        return readings

    old, new = stated(before), stated(after)
    return [dict(passage=path, id=key, before=old.get((path, key)), after=new.get((path, key)))
            for path, key in sorted(old.keys() | new.keys()) if old.get((path, key)) != new.get((path, key))]


def _review_changes(prior, current, old_items, items):
    """Compare recorded connections and guidance without inferring a transfer or approval."""
    old, new = _goal_links(prior), _goal_links(current)
    for link in sorted(old.keys() | new.keys()):
        role, ref = link
        a, b = old.get(link, set()), new.get(link, set())
        if a == b:
            continue
        label = f"{role} {ref}"
        if role != "Task":
            sources = [s["facts"][ref]["source"] for s in (prior, current) if ref in s["facts"]]
            label += " (" + " → ".join(dict.fromkeys(sources)) + ")"
        yield f"- {label} — goals {_members(a)} → {_members(b)}"

    old_briefs, new_briefs = prior.get("briefs", {}), current.get("briefs", {})
    for key in sorted(old_briefs.keys() | new_briefs.keys()):
        a, b = set(old_briefs.get(key, [])), set(new_briefs.get(key, []))
        if a != b:
            yield f"- Brief {key} observations — {_members(a)} → {_members(b)}"
        for ref in sorted(a & b):
            if prior["facts"][ref] != current["facts"][ref]:
                yield f"- Brief {key} observation {ref} edited"
    for key in sorted(prior["facts"].keys() & current["facts"].keys()):
        yield from _wording(f"Observation {key}", prior["facts"][key], current["facts"][key], ("source", "observed"))

    before, after = prior["commitments"], current["commitments"]
    for key in sorted(before.keys() | after.keys()):
        yield from _wording(f"Goal {key}", before.get(key, {}), after.get(key, {}), ("step", "condition"))
        a = before.get(key, {}).get("probes", {})
        b = after.get(key, {}).get("probes", {})
        for name in sorted(a.keys() | b.keys()):
            yield from _wording(f"Probe {key}/{name}", a.get(name, {}), b.get(name, {}),
                                ("question", "check", "basis", "finding"))

    routes = _open_routes(old_items, items)
    for key in sorted(old_items.keys() | items.keys()):
        a, b = old_items.get(key, {}), items.get(key, {})
        left, right = set(a.get("after", [])), set(b.get("after", []))
        if left != right:
            yield f"- Task {key} prerequisites — {_members(left)} → {_members(right)}"
        yield from _wording(f"Task {key}", a, b, ("title", "source", "evidence", "wait", "finish", "question"))
        yield from _wording(f"Task {key}", a.get("brief", {}), b.get("brief", {}),
                            ("kind", "summary", "context", "example", "judgment",
                             "recommendation", "alternative", "revisit"))
        # A changed address or prerequisite can break the only route to a
        # consumer without changing any text behind a stable reference.
        if left != right or any(a.get(field) != b.get(field) for field in ("source", "evidence")):
            now, former = routes({key})
            if (now - {key}) or former:
                yield f"- Downstream of {key} · {_route_summary(now - {key}, former)}"


def compare(root, prior, current, old_items, items):
    """Check the working files against both accounts, even if the new one drops a source."""
    old = derive(prior, observations(root, prior), old_items, [])
    new = derive(current, observations(root, current), items, [])
    lines = []
    if prior["milestone"] != current["milestone"]:
        lines.append("The milestone changed. Check the delegated outcome.")
    before, after = prior["commitments"], current["commitments"]
    for row in old["rows"]:
        key = row["id"]
        changes = []
        if key not in after:
            changes.append("commitment removed")
        elif _unordered(before[key], "basis", "work") != _unordered(after[key], "basis", "work"):
            changes.append("commitment edited")
        for ref in row["refs"]:
            fact = old["facts"][ref]
            reasons = []
            if ref in row["stale"]:
                reasons.append(fact["status"] + " since reviewed")
            if ref not in current["facts"]:
                reasons.append("record removed")
            elif prior["facts"][ref] != current["facts"][ref]:
                reasons.append("record edited")
            if reasons:
                changes.append(f'{fact["source"]} ({", ".join(reasons)})')
        for task in row.get("work", []):
            if task not in items:
                changes.append(f"task {task} removed")
            elif _unordered(old_items[task], "after") != _unordered(items[task], "after"):
                changes.append(f"task {task} changed")
        reason = " · ".join(changes) if changes else "no direct change found"
        lines.append(f'- {row["goal"]} — {reason}')
    for row in new["rows"]:
        if row["id"] not in before:
            lines.append(f'- {row["goal"]} — new commitment')
        if row["kind"] in ("Review source", "Missing evidence", "Check condition"):
            lines.append(f'- Current check for {row["goal"]} — {row["action"]}')
    for key, reason in new["brief_reviews"].items():
        lines.append(f"- Brief {key} — {reason}")
    details = list(_review_changes(prior, current, old_items, items))
    if details:
        lines.append("Recorded changes for review. These edits grant no authority.")
        lines.extend(details)
    return lines


def render(plan, items, *, brief=False):
    """The tracked handoff keeps the decisions. Expand source lists on demand."""
    facts = plan["facts"]
    record = facts[plan["record"]]
    lines = ["# " + plan["milestone"], "", "## What changed", "",
             plan["update"] if record["status"] == "unchanged" else "Recheck the previous progress record.",
             "", f'[Evidence and limits]({record["source"]}) · [Research process](experiments/README.md#next-round)', "",
             "## Operator decisions", ""]
    if not plan["decisions"]:
        lines.extend(["No recorded decision is due now.", ""])
    for key in plan["decisions"]:
        task = items[key]
        note = task["brief"]
        lines.extend([f'### {task["question"]}', "", f'[{task["title"]}]({task["source"]}) · `{key}`', ""])
        if key in plan["recheck_options"]:
            lines.append("Recheck the evidence before relying on the recorded options.")
            if key in plan["brief_reviews"]:
                lines.append(plan["brief_reviews"][key])
        else:
            lines.extend([note["summary"], "", note["context"], "", note["judgment"], "",
                          "**Recommendation** " + note["recommendation"], "",
                          "**Alternative** " + note["alternative"]])
        lines.extend(["", "**Without a decision** " + task["wait"], ""])
    lines.extend(["## Suggested work for agents", ""])
    if plan["reviews"]:
        lines.extend(["Check incoming README evidence before relying on the plan.", "", *plan["reviews"], "",
                      "The suggestions below are conditional on that review.", ""])
    by_id = {r["id"]: r for r in plan["rows"]}
    for key in plan["order"]:
        row = by_id[key]
        lines.append(f'- **{row["goal"]}** {row["action"]}')
        if row["kind"] == "Open question":
            lines.append("  " + row["gap"])
    if not plan["order"]:
        lines.append("No additional action follows from the tracked commitments.")
    lines.extend(["", "Recommendations grant no authority. By default Rob reviews and merges PRs.", "",
                  "## What supports the plan", ""])
    if brief:
        lines.extend(["See the [project record](project.json) or run `python3 -B loop.py --plan` "
                      "for the observations and links behind each assessment.", ""])
    for row in plan["rows"]:
        lines.append(f'### {row["goal"]}')
        lines.append("")
        if row["kind"] in ("Review source", "Missing evidence", "Check condition"):
            lines.append("Previous assessment withheld until the evidence is reviewed.")
        else:
            lines.append(row["assessment"])
        if "condition" in row:
            lines.extend(["", "**Condition** " + row["condition"]])
        for p in row.get("probes", {}).values():
            lines.extend(["", "**" + p["status"] + "** " + p["question"]])
            if "evidence" in p:
                f = facts[p["evidence"]]
                lines.append(f'  [Finding]({f["source"]}) · {f["observed"]}')
            if p["status"] != "Answered":
                lines.append("  " + p["check"])
        lines.extend(["", "Revisit when " + row["reopen"], ""])
        refs = row["stale"] if brief else row["refs"]
        for ref in refs:
            fact = facts[ref]
            label = "Intent" if ref == row["intent"] else "Evidence"
            if ref in row["stale"]:
                label += " · " + fact["status"]
            lines.append(f'- [{label}]({fact["source"]}) · {fact["observed"]}')
        if refs:
            lines.append("")
    other = [k for k in plan["outstanding"] if k not in plan["decisions"]]
    if other:
        lines.extend(["## Other work", ""])
    for key in other:
        t = items[key]
        needs = [d for d in t.get("after", []) if not items[d].get("evidence")]
        state = t.get("wait") or ("Depends on " + ", ".join(needs) if needs else "Available within authority.")
        kind = t.get("brief", {}).get("kind")
        label = {"later": "**Can wait** ", "info": "**For information** "}.get(kind, "")
        lines.append(f'- {label}[{t["title"]}]({t["source"]}) · `{key}` · {state}')
        if key in plan["brief_reviews"]:
            lines.append("  " + plan["brief_reviews"][key])
    if plan["outstanding"]:
        lines.extend(["", "Use the task ID with `python3 -B loop.py --task ID` to check one local handoff."])
    return "\n".join(lines).rstrip() + "\n"
