"""Offer separate, pinned source reads for a host-approved repository."""
import re

from compare import fields, require, text
from investigate import encode
from projection import position
import stewardship


NUMBER = r"([1-9][0-9]{0,18})"
SHORT = "issue/" + NUMBER
PAGE = 6
SCOPE = ("Check the original, the reason for this use and replies on both. Compare the receiving work "
         "and its revision independently. A suggestion leaves the target revision open. "
         "A miss leaves other sources and wording open.")


def validate(policy):
    fields(policy, "github short_issues")
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}", text(policy["github"]))
            and policy["github"].split("/")[1] not in (".", "..") and type(policy["short_issues"]) is bool,
            "approve one exact GitHub repository and its short issue convention")


def sources(policy, work, gaps):
    """No path access or URL parsing with implicit normalization. Require the caller to name the kind."""
    require(isinstance(work, dict) and len(encode(work)) <= 2048, "give one short work reference")
    if "file" in work:
        fields(work, "file revision")
        source = text(work["file"])
        text(work["revision"])
        path = source.partition("#")[0]
        valid = (source.isprintable() and "\\" not in path and ":" not in path
                 and all(part not in ("", ".", "..") for part in path.split("/")))
        if not valid or re.fullmatch(SHORT, source):
            gaps.append("Check the repository-relative file. A file spelled like a short issue needs disambiguation.")
            return []
    else:
        fields(work, "issue")
        source = text(work["issue"])
    if not policy:
        gaps.append("No approved repository context. Use authorized originals and check the issue scope.")
        return []
    if "file" in work:
        return [source]
    prefix = "https://github.com/" + policy["github"] + "/issues/"
    full = re.fullmatch(re.escape(prefix) + NUMBER, source)
    short = re.fullmatch(SHORT, source)
    if full and not policy["short_issues"]:
        gaps.append("Only the exact URL is scoped. Verify short issue references independently.")
        return [source]
    if policy["short_issues"] and (full or short):
        return [source, "issue/" + full[1] if full else prefix + short[1]]
    gaps.append("Supply the exact issue URL in the approved repository. Check PRs, comments and other sources separately.")
    return []


def page(guard, query, reads, gaps):
    host = guard.host
    at, source, after = query["at"], query["source"], query["after"]
    _, end = position(at, host.project)
    route = dict(source=source, after=after, route=query["route"])
    if not after:
        reads.append(dict(op="locate", source=source, at=at))
    try:
        result = host.native("context", "--source=" + source, "--at", at, "--limit", str(PAGE), "--after", str(after))
    except stewardship.INCOMPLETE:
        gaps.append("Source context unavailable. Check the original and the authorized route.")
        return dict(route, unavailable=True)
    require((result["project"], result["selector"], result["pin"], result["through"], result["after"], result["limit"])
            == (host.project, {"source": source}, at, end, after, PAGE), "changed context")
    # Keep the native previews, including omitted changes and withdrawals. Don't forward full threads.
    if "margin_notes" in result:
        route["margin_notes"] = result["margin_notes"]
    arrivals = {n["arrival"]["receipt"]: n["arrival"] for n in result["notes"]}
    direct, receipts = [], set()
    missing_previews = False
    for hit in result["matches"] + result["withdrawn_matches"]:
        rid = hit["receipt"]
        receipts.add(rid)
        if hit["via"]:
            require(hit["via"]["target"] == {"source": source}, "wrong suggestion target")
            missing_previews = "margin_notes" not in route
            receipts.add(hit["via"]["receipt"])
        else:
            finding = arrivals[rid]["finding"]
            require(finding["source"] == source, "wrong source")
            direct.append(dict(receipt=rid, revision=finding["source_revision"], withdrawn=hit["withdrawn"]))
    following = result["next_after"]
    if following is not None:
        require(type(following) is int and after < following <= end, "invalid context page")
    if missing_previews:
        # Older native clients can report a suggested match without its scope or corrections.
        gaps.append("The native client omitted margin notes for a saved use. Check the matching build "
                    "and the originals before relying on this source.")
        return dict(route, unavailable=True)
    route["direct"] = direct
    for rid in sorted(receipts):
        reads.extend([dict(op="original", at=at, receipt=rid), dict(op="open", at=at, receipt=rid)])
    if following is not None:
        cursor = dict(query, after=following)
        reads.append(dict(op="work-context", cursor=cursor, seal=guard.seal("work-context", cursor)))
        gaps.append("More source context remains. Continue with work-context.")
    return route


def start(guard, work, reads, gaps):
    policy = guard.profile.get("entry", {}).get("work")
    routes = []
    for i, source in enumerate(sources(policy, work, gaps)):
        query = dict(at=guard.initial, source=source, after=0, route="scoped alternative" if i else "literal",
                     work=work)
        routes.append(page(guard, query, reads, gaps))
    if routes and not any(r.get("unavailable") or r.get("margin_notes", {}).get("notes") for r in routes):
        gaps.append("No live suggestion shown. Check later pages, other wording and the original work.")
    return dict(project=guard.host.project, repository=policy and policy["github"], requested=work,
                routes=routes, scope=SCOPE)


def resume(guard, command):
    fields(command, "op cursor seal")
    query = command["cursor"]
    guard.authenticate("work-context", query, command["seal"])
    reads, gaps = [], []
    route = page(guard, query, reads, gaps)
    return dict(at=query["at"], requested=query["work"], route=route, reads=reads, gaps=gaps, scope=SCOPE)
