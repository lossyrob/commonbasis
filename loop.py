"""Verify the checkout and derive a project recommendation. Never dispatch tasks."""
import argparse
from graphlib import TopologicalSorter
import json
from pathlib import Path
import re
import subprocess
import sys

import project


ROOT = Path(__file__).resolve().parent
REPLAY = "experiments/alignment/replay.py"
DISCUSSION = """query {
  repository: node(id:"R_kgDOWRaHKQ") {
    ... on Repository {
      nameWithOwner
      discussion(number:1) {
        url createdAt lastEditedAt
        comments(first:100) {
          totalCount
          nodes {
            url updatedAt
            replies(first:100) { totalCount nodes { url updatedAt } }
          }
        }
      }
    }
  }
}"""


def discussion_thread(data):
    """Follow the original repository only through the agreed name change."""
    repo = (data.get("data") or {}).get("repository") or {}
    name = repo.get("nameWithOwner")
    thread = repo.get("discussion") or {}
    if (data.get("errors") or name not in ("lossyrob/simplex", "lossyrob/commonbasis")
            or thread.get("url") != f"https://github.com/{name}/discussions/1"):
        raise ValueError("GitHub returned an incomplete or unexpected discussion.")
    return thread


def check_discussion(seen, thread):
    """Compare post versions, including replies to older comments. Never acknowledge on read."""
    def complete(page):
        if (not isinstance(page, dict) or not isinstance(page.get("nodes"), list)
                or len(page["nodes"]) != page.get("totalCount")
                or any(not isinstance(node, dict) for node in page["nodes"])):
            raise ValueError("Incomplete discussion. Inspect all pages before recording intake.")
        return page["nodes"]

    current, parents = {}, {}

    def add(post, version):
        url = post.get("url")
        if (not isinstance(url, str) or not url.strip() or url in current
                or not isinstance(version, str) or not version.strip()):
            raise ValueError("Incomplete discussion. Check for missing or duplicate entries.")
        current[url] = version

    add(thread, thread["lastEditedAt"] or thread["createdAt"])
    for comment in complete(thread["comments"]):
        add(comment, comment.get("updatedAt"))
        for reply in complete(comment["replies"]):
            add(reply, reply.get("updatedAt"))
            parents[reply["url"]] = comment["url"]
    def index(entries):
        urls = {project.repository_key(url): url for url in entries}
        if len(urls) != len(entries):
            raise ValueError("Incomplete discussion. Check for duplicate URL aliases.")
        return urls

    prior, live = index(seen), index(current)
    changes, context = [], []
    for key, url in live.items():
        timestamp = current[url]
        if key not in prior or seen[prior[key]] != timestamp:
            kind = "Updated" if key in prior else "New"
            changes.append(f"{kind} {url} {timestamp}")
            if url in parents:
                context.append(f"Parent of {url} is {parents[url]}")
    for url in sorted(prior[k] for k in prior.keys() - live.keys()):
        changes.append(f"No longer visible {url}")
    if changes:
        raise ValueError("\n".join(["Review Discussion #1 and record the disposition.", *changes, *context]))
    print(f"Discussion #1 matches the reviewed record ({len(current)} entries).")


TRACKER = (r"https://github\.com/lossyrob/(?:simplex|commonbasis)/"
           r"(?:discussions/[1-9][0-9]*(?:#discussioncomment-[0-9]+)?|"
           r"(?:issues|pull)/[1-9][0-9]*(?:#issuecomment-[0-9]+)?)")


def post_roles(post):
    """Keep explicit references separate from unresolved numbers in the prose."""
    if not isinstance(post, dict) or not isinstance(post.get("body"), str):
        raise ValueError("Supply a GitHub post with url and body as JSON.")
    roles = {}

    def include(url, role):
        if not isinstance(url, str) or not re.fullmatch(TRACKER, url):
            raise ValueError("Expected a Simplex issue, PR or discussion URL.")
        _, labels = roles.setdefault(project.repository_key(url), (url, []))
        if role not in labels:
            labels.append(role)

    include(post.get("url"), "post")
    parent = post.get("replyTo")
    if parent is not None:
        include(parent.get("url") if isinstance(parent, dict) else None, "parent")
    pattern = r"(?:^|[\s(<])(" + TRACKER + r")(?=$|[\s)>]|[.,;:!?](?:\s|$))"
    for match in re.finditer(pattern, post["body"]):
        include(match[1], "link")
    return roles


def number_hints(post, *scans):
    """Offer only whole tracker URLs actually cited in selected passages."""
    numbers = re.findall(r"(?:^|[\s(])#([1-9][0-9]*)(?=$|[\s)]|[.,;:!?](?:\s|$))", post["body"])
    hints = {"#" + number: {} for number in numbers}
    for links, _ in scans:
        for url, *_ in links:
            if "#" in url or not re.fullmatch(TRACKER, url):
                continue
            key = "#" + url.rsplit("/", 1)[1]
            if key in hints:
                hints[key].setdefault(project.repository_key(url), url)
    return {key: sorted(values.values()) for key, values in hints.items()}


def incoming(post, plan, items):
    """Find earlier readings of a supplied post, its parent and its explicit tracker links."""
    roles = post_roles(post)
    scan = project.url_mentions(ROOT, plan, items)
    leads = []
    for url, labels in roles.values():
        result = project.source_work(ROOT, plan, items, url, scan=scan)
        exact = [m for m in result["mentions"] if m["match"] == "exact"]
        leads.append(dict(url=url, roles=labels, exact_mentions=exact,
                          other_mentions=len(result["mentions"]) - len(exact),
                          outstanding=result["outstanding"], recorded=result["recorded"], goals=result["goals"]))
    return dict(leads=leads, parent_supplied=post.get("replyTo") is not None, unread_passages=scan[1],
                unresolved_numbers=number_hints(post, scan),
                scope="Read the original post in context. Verify number hints separately. Only explicit "
                      "URLs lead to work here. Use --source for broader mentions. " + project.SOURCE_SCOPE)


def capture(*args):
    # Let Python receive the writer's actual bytes, even in a text-mode shell.
    return subprocess.check_output([sys.executable, "-B", *args], cwd=ROOT)


def compare(output, reference):
    output.decode("utf-8")  # Require valid UTF-8 and LF from the writer.
    expected = reference.read_bytes().replace(b"\r\n", b"\n")
    if output != expected:
        raise ValueError(f"Output differs from {reference.name}. Inspect before updating it.")


def checkpoint(notes=None):
    for suite in [("discover", "-s", "experiments/catalog"),
                  ("discover", "-s", "experiments/alignment"),
                  ("discover", "-s", "experiments/replay"),
                  ("discover", "-s", "experiments/factory/ongoing"),
                  ("test_loop", "test_observe", "test_project", "test_maintain_subjects", "test_compare",
                   "test_reason", "test_query_worker", "test_projection", "test_support", "test_upkeep",
                   "test_focus", "test_stewardship", "test_application", "test_participate",
                   "test_evidence", "test_owner_evidence",
                   "test_design", "test_consultation", "test_resume", "test_decision_account",
                   "test_account_reuse", "test_discovery")]:
        subprocess.run([sys.executable, "-B", "-m", "unittest", *suite],
                       cwd=ROOT, check=True)
    compare(capture("experiments/catalog/check.py"), ROOT / "experiments/catalog/results.md")
    compare(capture(REPLAY, "--historical", "--diff"), ROOT / "experiments/alignment/proposed.patch")
    print("Catalog report and historical README patch match the saved outputs.")
    extra = ["--notes", notes.resolve()] if notes else []
    return json.loads(capture(REPLAY, *extra).decode("utf-8"))


def intake(report):
    """Surface the rehearsal as one review, ahead of the standing queue."""
    reviews = []
    if "readme_review" in report:
        reviews.append("- " + report["readme_review"])
    for row in report["passages"]:
        if row["state"] in ("review", "locate"):
            reason = row["reason"]
            if row.get("challenges"):
                reason = ", ".join(f"{new} challenges {old}"
                                   for new, old in sorted(row["challenges"].items()))
            reviews.append(f'- {row["claim"]} ({reason})')
    if report["untriaged"]:
        reviews.append("- Investigate pending receipts " + ", ".join(report["untriaged"]))
    return reviews


def check_brief(row):
    """Scheduling alone cannot decide whether the operator owes a judgment."""
    if "brief" not in row:
        return  # Older queues had only an unclassified question.
    brief = row["brief"]
    name = row["id"]
    if not isinstance(brief, dict) or brief.get("kind") not in ("now", "later", "info"):
        raise ValueError(f"{name} needs an attention category")
    fields = ["summary", "context", "judgment"]
    if brief["kind"] == "info":
        if "question" in row:
            raise ValueError(f"{name} cannot ask for approval in an informational note")
        fields.append("revisit")
    else:
        if not row.get("question") or not (row.get("wait") or row.get("evidence")):
            raise ValueError(f"{name} needs a question and what waits for an answer")
        fields.extend(["recommendation", "alternative"])
    if "example" in brief:
        fields.append("example")
    for field in fields:
        if not isinstance(brief.get(field), str) or not brief[field].strip():
            raise ValueError(f"{name} needs a nonempty {field} in its brief")


def schedule(work):
    """Check task dependencies. Historical snapshots also have wave limits."""
    current = "project" in work
    if current and work["project"] != "project.json":
        raise ValueError("Unknown project record")
    if not current:
        for key in ("turn", "limit", "next_limit"):
            if type(work[key]) is not int or work[key] < 1:
                raise ValueError(f"{key} must be a positive integer")
    items = {}
    for row in work["items"]:
        key = row["id"]
        if not isinstance(key, str) or not key.strip() or key in items:
            raise ValueError(f"Invalid or repeated task ID {key!r}")
        unknown = row.keys() - {"id", "title", "source", "finish", "after", "evidence", "wait", "question", "brief"}
        if unknown:
            raise ValueError(f"Unknown task fields for {key}: {sorted(unknown)}")
        for field in ("title", "source", "finish", "evidence", "wait", "question"):
            if field in ("evidence", "wait", "question") and field not in row:
                continue
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f"{key} needs a nonempty {field}")
        if "wait" in row and "evidence" in row:
            raise ValueError(f"{key} is both waiting and complete")
        check_brief(row)
        items[key] = row

    scope = [] if current else work["scope"]
    if not current and (not isinstance(scope, list) or not scope or len(set(scope)) != len(scope)):
        raise ValueError("A turn needs a nonempty list of distinct task IDs")
    if not current and (len(scope) > work["limit"] or set(scope) - items.keys()):
        raise ValueError("Turn scope exceeds the limit or contains unknown tasks")

    done = {k for k, r in items.items() if "evidence" in r}
    dependencies = {}
    for key, row in items.items():
        needs = row.get("after", [])
        if (not isinstance(needs, list) or set(needs) - items.keys()
                or len(set(needs)) != len(needs)):
            raise ValueError(f"Invalid or missing prerequisite for {key}")
        dependencies[key] = set(needs)
        if key in done and dependencies[key] - done:
            raise ValueError(f"{key} has evidence but an unresolved prerequisite")
        if key in scope and dependencies[key].intersection(scope):
            raise ValueError("Dependent tasks cannot start in the same wave")
    TopologicalSorter(dependencies).prepare()  # Reject cycles even behind a wait.
    for key in scope:
        if key not in done and "wait" not in items[key]:
            raise ValueError(f"Account for {key} before proposing another turn")

    # A projection may assume success of eligible tasks, never permission or
    # external evidence. Keep the actual completed set intact.
    assumed = done.copy()
    waves = []
    while True:
        ready = [k for k, row in items.items() if k not in assumed
                 and "wait" not in row and dependencies[k] <= assumed]
        if not ready:
            break
        wave = ready if current else ready[:work["next_limit"]]
        waves.append(wave)
        assumed.update(wave)
    return items, waves, [k for k in items if k not in assumed]


def render(work, report):
    items, waves, waiting = schedule(work)
    reviews = intake(report)
    for row in items.values():
        if "question" in row and "brief" not in row and "evidence" not in row:
            raise ValueError(f'Explain who needs to decide and why in a brief for {row["id"]}')
    if "project" in work:
        plan = report.get("plan") or current_plan(ROOT, items, report)
        return project.render(plan, items), bool(reviews or plan["order"])
    proposed = waves[0] if waves and not reviews else []
    limit = work["next_limit"]
    lines = [f'# Local turn {work["turn"]} - paused', "",
             f'Stopped after one wave with {len(work["scope"])} of {work["limit"]} '
             'slots used. No follow-on work started.', ""]
    for key in work["scope"]:
        row = items[key]
        outcome = f'[evidence]({row["evidence"]})' if "evidence" in row else row["wait"]
        lines.append(f'- **{key}** - {row["title"]} - {outcome}')

    def unmet(key):
        return [d for d in items[key].get("after", []) if "evidence" not in items[d]]

    def add(key, detail=False):
        row = items[key]
        line = f'- **{key}** - [{row["title"]}]({row["source"]})'
        if detail:
            line += (" " if row["title"].endswith("?") else ". ") + row["finish"]
        needs = unmet(key)
        if needs:
            line += " (after " + ", ".join(needs) + ")"
        elif not detail and "wait" not in row:
            line += " (ready now)"
        if "wait" in row:
            line += " - " + row["wait"]
        lines.append(line)

    labels = {"now": "Decision needed", "later": "Can wait", "info": "For information"}
    briefs = [r for r in items.values() if "brief" in r and "evidence" not in r]
    if briefs:
        lines.extend(["", "## What needs attention", ""])
        for row in sorted(briefs, key=lambda r: list(labels).index(r["brief"]["kind"])):
            brief = row["brief"]
            lines.append(f'- **{labels[brief["kind"]]}** · [{row.get("question", row["title"])}]'
                         f'({row["source"]}) {brief["summary"]}')
    lines.extend(["", "## Proposed next turn", ""])
    if reviews:
        lines.extend(["Review this intake before scheduling other work.", "", *reviews])
    elif proposed:
        lines.extend([f"One wave with a limit of {limit}. Only the following work is proposed.", ""])
        for key in proposed:
            add(key, detail=True)
    else:
        lines.append("No recorded task is ready. Recheck when evidence or authority changes.")
    if reviews or proposed:
        lines.extend(["", "Stop when each item has evidence or a recorded blocker. "
                      "Leave unused slots empty. Verify, refresh this report and ask before continuing."])
    lines.extend(["", "## If the pause were lifted", ""])
    if reviews:
        lines.append("Intake takes priority. The projection below assumes review changes nothing.")
        lines.append("")
    if waves:
        ready = sum(not unmet(k) for wave in waves for k in wave)
        lines.append(f"**{ready} ready now**. The forecast takes up to {limit} at a time "
                     "in queue order, assuming success, unchanged authority and no new findings.")
        if proposed:
            lines.append("Wave 1 is the proposed turn above.")
    else:
        lines.append("No further wave can start from the recorded queue.")
    start = 1 if proposed else 0
    for number, wave in enumerate(waves[start:], start=start + 1):
        lines.extend(["", f"### Wave {number}", ""])
        for key in wave:
            add(key)
    if waiting:
        lines.extend(["", "### Still waiting even if all eligible work succeeds", ""])
        for key in waiting:
            add(key)
    lines.extend(["", "Forecast based on [recorded work](work.json). "
                  "See the [operator checkpoint](docs/iterations/03-local-loop.md#operator-checkpoint)."])
    return "\n".join(lines) + "\n", bool(reviews or proposed)


def current_plan(root, items, report):
    state = project.load(root)
    return project.derive(state, project.observations(root, state), items, intake(report))


def revision_reader(root, revision):
    sha, read_base = project.git_reader(root, revision)
    prior, prior_work = read_base("project.json"), read_base("work.json")
    if prior is None or prior_work is None:
        raise ValueError(f"Cannot read project.json and work.json at {sha}. Check the revision and local history.")
    return sha, json.loads(prior), json.loads(prior_work), read_base


def incoming_between(root, post, before, after):
    """Compare mentions, never apply a proposal's task state to the current plan."""
    roles = post_roles(post)

    def snapshot(rev):
        sha, state, work, read = revision_reader(root, rev)
        if not isinstance(work, dict) or work.get("project") != "project.json":
            raise ValueError(f"No project record at {sha}")
        if not isinstance(state, dict) or not isinstance(state.get("facts"), dict):
            raise ValueError(f"Cannot read observations at {sha}")
        scan = project.url_mentions(root, state, schedule(work)[0], read=read)
        return dict(revision=sha, unread_passages=scan[1]), scan, read, state["facts"]

    left, first, old, earlier = snapshot(before)
    right, second, new, later = snapshot(after)
    numbers = number_hints(post, first, second)
    for number, urls in numbers.items():
        for url in urls:
            _, labels = roles.setdefault(project.repository_key(url), (url, []))
            labels.append("possible " + number)

    leads, matched = [], set()
    for key, (url, labels) in roles.items():
        a, b = [{path for link, path, *_ in links if project.repository_key(link) == key}
                for links in (first[0], second[0])]
        matched.update(a | b)
        same, changed = [], []
        for path in sorted(a & b):
            if project.fingerprint(root, path, old) == project.fingerprint(root, path, new):
                same.append(path)
            else:
                changed.append(path)
        # A failed read on the other side cannot establish even a local loss or addition.
        unknown = a.intersection(second[1]) | b.intersection(first[1])
        leads.append(dict(url=url, roles=labels, before_only=sorted(a - b - unknown),
                          after_only=sorted(b - a - unknown), unread_counterpart=sorted(unknown),
                          same_text=same, changed_text=changed))
    # The text can be identical while a recorded interpretation changes.
    edits = project.observation_edits(earlier, later, matched)
    return dict(before=left, after=right, leads=leads, unresolved_numbers=numbers, observation_edits=edits,
                scope="Exact mentions in selected Markdown and recorded observations of those passages only. "
                      "Same text cannot establish agreement. A passage can leave the selection "
                      "without being deleted. Verify number hints, live status, work and authority separately. "
                      "No replay, approval or change to the checkout.")


def against(root, revision, work):
    """Read prior records as data. Never check out or execute the other revision."""
    sha, prior, prior_work, read_base = revision_reader(root, revision)
    before, current = schedule(prior_work)[0], schedule(work)[0]
    changes = project.compare(root, prior, project.load(root), before, current)
    inputs = project.task_inputs(root, before, current, read_base)
    print(f"Reviewed records at {sha} compared with this checkout including local edits.")
    print("\n".join(changes))
    if inputs:
        print("Task inputs to inspect. Follow prerequisites in the checkout and base separately.")
        print("\n".join(inputs))
    print("Check other dependencies, external sources, waits and live PR status separately.")


def save_report(path, action):
    old = path.read_bytes() if path.exists() else b""
    if old.replace(b"\r\n", b"\n") == action.encode("utf-8"):
        return
    newline = "\r\n" if b"\r\n" in old else "\n"
    path.write_bytes(action.replace("\n", newline).encode("utf-8"))


def main(observe_only=False):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--notes", type=Path, help="try additional README receipts for this run")
    mode.add_argument("--plan", action="store_true", help="preview the full plan and evidence without saving")
    mode.add_argument("--task", metavar="ID", help="read one current task and its evidence as JSON")
    mode.add_argument("--source", metavar="REF", help="find work linked to a file, section or URL as JSON")
    mode.add_argument("--incoming", action="store_true", help="look up a supplied GitHub post from JSON on stdin")
    mode.add_argument("--incoming-between", nargs=2, metavar=("BEFORE", "AFTER"),
                      help="compare local mentions for a supplied GitHub post across two Git revisions")
    mode.add_argument("--citations", metavar="REF", help="list direct citations in a recorded Markdown file")
    mode.add_argument("--passage", metavar="REF", help="read one exact recorded Markdown passage")
    parser.add_argument("--at", metavar="REV", help="use one commit for --citations or --passage")
    parser.add_argument("--with-observations", action="store_true",
                        help="include recorded interpretations for --passage or intent and checks for --source")
    mode.add_argument("--against", metavar="REV", help="compare this checkout to a prior Git revision's commitments")
    mode.add_argument("--facts", action="store_true", help="only inspect scoped observations and their versions")
    mode.add_argument("--probes", action="store_true", help="inspect conditions, probe findings and review keys")
    mode.add_argument("--references", action="store_true", help="list only the selected source locations")
    mode.add_argument("--refresh", action="store_true", help="refresh NEXT.md and simplex.html after checks pass")
    mode.add_argument("--discussion", action="store_true",
                      help="only check Discussion #1 for changes via the GitHub CLI")
    args = parser.parse_args()
    reference = args.citations if args.citations is not None else args.passage
    if args.at is not None and reference is None:
        parser.error("--at requires --citations or --passage")
    if args.with_observations and args.passage is None and args.source is None:
        parser.error("--with-observations requires --passage or --source")
    lookup = args.task is not None or args.source is not None or reference is not None or args.incoming
    if observe_only and (lookup or any(vars(args).values())):
        parser.error("Use observe.py without arguments to rebuild the view from a verified pause.")
    try:
        if args.references:
            print("\n".join(sorted({f["source"] for f in project.load(ROOT)["facts"].values()})))
            return 0
        if args.incoming_between:
            result = incoming_between(ROOT, json.load(sys.stdin), *args.incoming_between)
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0
        if args.at is not None:
            sha, state, work, read = revision_reader(ROOT, args.at)
        else:
            work = json.loads((ROOT / "work.json").read_text(encoding="utf-8"))
        if lookup:
            items = schedule(work)[0]
            if "project" not in work:
                raise ValueError("This lookup needs a current project record.")
            if reference is not None:
                if args.at is None:
                    state, read = project.load(ROOT), None
                result = project.citations(ROOT, state, items, reference, passage=args.passage is not None,
                                           read=read, with_observations=args.with_observations)
                if args.at is not None:
                    result["revision"] = sha
                print(json.dumps(result, indent=2, ensure_ascii=False))
                return 0
            if args.task is not None and args.task not in items:
                raise ValueError(f"Unknown project task {args.task!r}. Check the IDs in work.json.")
            # Recompute local intake and observations without reading saved advice
            # or running the full checkpoint on each lookup.
            plan = current_plan(ROOT, items, json.loads(capture(REPLAY)))
            if args.incoming:
                result = incoming(json.load(sys.stdin), plan, items)
            elif args.task is not None:
                result = project.handoff(ROOT, plan, items, args.task)
            else:
                result = project.source_work(ROOT, plan, items, args.source,
                                             with_observations=args.with_observations)
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0
        if args.against is not None:
            against(ROOT, args.against, work)
            return 0
        if args.facts:
            print(json.dumps(project.observations(ROOT, project.load(ROOT)), indent=2))
            return 0
        if args.probes:
            plan = current_plan(ROOT, schedule(work)[0], json.loads(capture(REPLAY)))
            print(json.dumps({r["id"]: dict(condition=r["condition"], probes=r["probes"])
                              for r in plan["rows"] if "condition" in r}, indent=2, ensure_ascii=False))
            return 0
        if args.discussion:
            data = json.loads(subprocess.check_output(
                ["gh", "api", "graphql", "-f", "query=" + DISCUSSION], cwd=ROOT))
            check_discussion(work["discussion_1"], discussion_thread(data))
            return 0
        report = checkpoint(args.notes)
        items = schedule(work)[0]
        for row in items.values():
            if warning := project.evidence_warning(ROOT, row):
                raise ValueError(warning)
        if "project" in work:
            report["plan"] = current_plan(ROOT, items, report)
        action, has_proposal = render(work, report)
        saved = ROOT / "NEXT.md"
        handoff = (project.render(report["plan"], {t["id"]: t for t in work["items"]}, brief=True)
                   if "project" in work else action)
        if not args.refresh and not args.notes and not args.plan and saved.read_text(encoding="utf-8") != handoff:
            raise ValueError("\n".join(["NEXT.md is stale. Review the changes before refreshing.",
                                        *intake(report)]))
        if args.refresh or observe_only:
            import observe
            markup = observe.build(ROOT, work, report, action, handoff=handoff)
            if args.refresh:
                save_report(saved, handoff)
            observe.write(ROOT, markup)
            if observe_only:
                return 0
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        print(f"Paused. Check the failure before continuing.\n{exc}", file=sys.stderr)
        return 1
    print("\n" + action)
    if "project" in work:
        return 0
    if has_proposal:
        print("Paused. Go ahead with just the proposed turn?")
    else:
        print("Paused. No work to authorize.")
    return 0


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.exit(main())
