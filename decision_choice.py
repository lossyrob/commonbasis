"""A specialist's declared task, independent actions and time-sensitive owner choices."""
from datetime import timedelta

from compare import fields, index, require, text
import upkeep as u


def line(value):
    require(text(value).splitlines() == [value], "use a single line")
    return value


def context(choice):
    fields(choice, "task now authority")
    line(choice["task"])
    u.instant(choice["now"])
    for role in index(choice["authority"], allow_empty=True).values():
        line(role)


def validate(actions, choice, warning):
    """Mixed instructions depend on every named action, including their fallbacks."""
    if choice is None:
        require(all(not {"needs", "request"}.intersection(a) for a in actions.values()),
                "supply the current choice")
        return
    context(choice)
    require(not warning, "give a consequential warning its own checked action")
    for name, action in actions.items():
        needs = action.get("needs", [])
        u.strings(needs)
        require(set(needs) <= actions.keys() - {name}, "check related actions")
        if "request" not in action:
            continue
        request = action["request"]
        fields(request, "use role mode evidence", ["deadline", "loss", "verify", "delivery", "reserve"])
        for key in ("role", "use"):
            line(request[key])
        u.strings(request["evidence"])
        require(request["evidence"], "cite the authority and applicable terms")
        mode = request["mode"]
        require(mode in ("decide", "verify", "protect", "secured", "redirect"), "specify the owner's choice")
        if mode == "secured":
            require(len(request) == 4, "separate any remaining choice")
            continue
        line(request["loss"])
        if mode != "verify" or "deadline" in request:
            u.instant(request["deadline"])
        for k in ("verify", "delivery", "reserve"):
            if k == "reserve" and k not in request:
                continue
            require(type(request[k]) is int and 0 <= request[k] <= 525600, "give whole minutes")


def settled(action):
    tracker = action["tracker"]
    return ("request" in action and tracker["state"] == "answered" and
            tracker.get("use") == action["request"]["use"])


LATE = "The stated cutoff has been reached. Verify current options now. No expiry or extension established."
SHORT = "Time is short. Flag the risk now and verify current options before acting."
UNKNOWN = "No decision reserve confirmed. Verify the available time now. No safe start established."
TRACKER = "Verify the current tracker and its scope before asking again."
RECHECK = (LATE, SHORT, UNKNOWN, TRACKER)
TASK = "Compare the new task with purposes, earlier omissions and current evidence before offering advice."


def start(request):
    if "reserve" in request and "deadline" in request:
        minutes = sum(request[k] for k in ("verify", "delivery", "reserve"))
        return u.instant(request["deadline"]) - timedelta(minutes=minutes)


def check(actions, original, current, readings, holds):
    """Extend existing source and tracker checks. No choice supplies new permission."""
    if original is None and current is None:
        return
    if current is not None:
        context(current)
    if (not current or not original or current["task"] != original["task"] or
            u.instant(current["now"]) < u.instant(original["now"])):
        for name in actions:
            holds.setdefault(name, []).append(TASK)
        return
    now = u.instant(current["now"])
    for name, action in actions.items():
        request = action.get("request")
        if not request:
            continue
        reasons = []
        if not all(rid in action["required"] and readings.get(rid, {}).get("state") == "support"
                   for rid in request["evidence"]):
            reasons.append("Check the authority, timing and cost of waiting against required support.")
        if any(view["authority"].get(name) != request["role"] for view in (original, current)):
            reasons.append("Verify current authority.")
        if action["tracker"].get("use") != request["use"]:
            reasons.append(TRACKER)
        if "deadline" in request and not settled(action):
            latest = start(request)
            if now >= u.instant(request["deadline"]):
                reasons.append(LATE)
            elif "reserve" not in request and request["mode"] != "verify":
                reasons.append(UNKNOWN)
            elif latest and now > latest:
                reasons.append(SHORT)
        if reasons:
            existing = holds.setdefault(name, [])
            existing.extend(reason for reason in reasons if reason not in existing)

    # A second pass can invalidate an earlier action via a chain of dependencies.
    # An unanswered request, a status report and an answer (possibly a
    # refusal) are all distinct from permission to carry out dependent work.
    requests = {n for n, a in actions.items() if "request" in a}
    while True:
        blocked = set(holds) | requests
        changed = {n for n, a in actions.items() if n not in holds and blocked.intersection(a.get("needs", []))}
        if not changed:
            return
        for name in changed:
            holds[name] = ["A related action is unavailable. Verify the combined instruction."]


def guidance(request, now):
    mode = request["mode"]
    role = request["role"]
    use = request["use"]
    if mode == "secured":
        return f"{use} is secured. No reply needed from {role}."
    directive = {"decide": f"{role} must decide on {use}",
                 "redirect": f"{role} can redirect {use}",
                 "protect": f"{role} may need to decide on {use}. No decision until verified",
                 "verify": f"Verify {use} with {role} now. This check needs no ruling"}[mode]
    if "deadline" not in request:
        return directive + ". Timing uncertain. At risk if you wait — " + request["loss"]
    target = request["deadline"]
    when = start(request)
    if mode == "verify":
        timing = f"Possible cutoff {target}. If it applies, waiting risks "
    elif mode == "redirect":
        timing = f"Optional until {target}. Waiting risks "
    elif mode == "protect":
        timing = f"If needed, decide by {target}. Waiting risks "
    else:
        timing = f"Decision due by {target}. Waiting risks "
    if when is None:
        reserve = UNKNOWN
    else:
        latest = when.isoformat() + "Z"
        by = "now" if when == u.instant(now) else f"by {latest}"
        reserve = ("If the reported terms apply, start " if mode == "verify" else "Start ") + by + "."
    return f"{directive}. {timing}{request['loss']} {reserve}"


def render(actions, holds, choice, dependencies, readings, note):
    """Both views start with the same scoped actions. Ignore unclassified auxiliary prose."""
    def priority(name):
        request = actions[name].get("request", {})
        mode = request.get("mode")
        return ({"decide": 0, "protect": 0, "redirect": 1, "verify": 2, "secured": 3}.get(mode, 4), name)

    first, rest, groups, limits = [], [], {}, set()
    for name in sorted(actions, key=priority):
        action = actions[name]
        if name in holds:
            reasons = holds[name]
            if TASK in reasons:
                line = TASK
            elif any("request" in actions[k] for k in action.get("needs", [])):
                line = "Check separate permission before proceeding."
            elif any(k in holds for k in action.get("needs", [])):
                line = "Verify the combined instruction before acting."
            elif "request" in action:
                # The old role, deadline and even the consequence may all depend on a failed source.
                line = ("The terms or authority for " + action["request"]["use"] + " are unverified. "
                        "Check the current source and tracker now, then obtain fresh advice before acting.")
                if len(reasons) == 1 and reasons[0] in RECHECK:
                    line = reasons[0]
                    if reasons[0] in (SHORT, UNKNOWN):
                        request = action["request"]
                        target = "Possible cutoff " if request["mode"] == "verify" else "Stated cutoff "
                        line += (f" {request['role']} · {request['use']}. {target}{request['deadline']}. "
                                 "At risk — " + request["loss"])
            else:
                line = action["fallback"]
            first.append(f"Hold ({name}). {line}")
            continue
        if settled(action):
            first.append(f"Answered ({name}). No repeat request for " + action["request"]["use"] + ".")
            continue
        first.append(f"Current ({name}). " + action["do"])
        if "request" in action:
            first.append(guidance(action["request"], choice["now"]))
        for rid in dependencies[name]:
            report = readings[rid]
            for part in [report, *report.get("parts", [])]:
                if "clause" not in part:
                    continue
                clause = part["clause"]
                groups.setdefault(clause, {})[name] = None
                if (part is not report or report["state"] != "support" or rid == action["challenge"] or
                        action.get("opening", {}).get("limit") == clause):
                    limits.add(clause)
        rest.append("Only if " + name + " is on hold — " + action["fallback"])
    for clause, names in sorted(groups.items()):
        (first if clause in limits else rest).append(f"Evidence ({', '.join(names)}). " + clause)
    return "\n".join(first), "\n".join(first + rest + [note])
