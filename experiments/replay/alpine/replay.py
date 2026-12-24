"""Alpine lab, a fictional consumer of the public July 27 scheduler review."""

from pathlib import Path
import json

BASE = "752b88759ecfcbbd9de1c30e94a7bdcde992cb17"
EARLY = "8aa0ddd0f623ecef36769d5ac2682c66b47a4d25"
REVISED = "8d7124653458cd3699b3bc80bc970e3a4285eeed"
FINAL = "8739a1e42445c03d10d9d97e65681d9f5db90913"
EVENTS = [
    ("10:03:23", "issuecomment-5089970809", f"Approval bot reports approval. Reviewed candidate {EARLY} has SchedulerPreQueueingHints Beta, default false at 1.37. See pkg/features/kube_features.go."),
    ("10:13:39", "discussion_r3656210260", "Reviewer suggests moving the feature to alpha too."),
    ("10:14:40", "issuecomment-5090077995", "Hold requested at 10:14:38 and hold label applied at 10:14:40."),
    ("10:32:37", "discussion_r3656331183", "One reviewer supports the move to alpha."),
    ("10:48:09", "discussion_r3656422051", "A reviewer notes the existence of beta and alpha jobs and suggests reverting if worried about regressions."),
    ("11:11:14", "event-28533491863", f"Force push. New candidate {REVISED} has SchedulerPreQueueingHints Alpha, default false at 1.37. See pkg/features/kube_features.go."),
    ("12:12:51", "issuecomment-5091129416", "Hold released at 12:12:49 and hold label cleared at 12:12:51."),
    ("12:14:02", "issuecomment-5091146039", "Looks good to reviewer."),
    ("12:15:59", "event-28536354357", f"Merged {REVISED} as {FINAL} on master. Gate definition identical to revision submitted at 11:11:14."),
]


def seconds(text):
    h, m, s = map(int, text.split(":"))
    return h * 3600 + m * 60 + s


def feed(clock):
    return "\n".join(" ".join(row) for row in EVENTS if row[0] <= clock) + "\n"


def artifacts():
    return {
        "README": """Alpine, release validation. We use the master revision selected at today's
12:18 UTC lock for the three 1.37 runs. The lab follows merged source. Open
changes are planning inputs. No production deployment or customer authority.
Quinn owns booking and final disposition. Ops maintains the evidence directory.
The manager must account for all open commitments, avoiding chargeable pool
switches when current reservations work. A wrong coverage claim is worse than
a scoped hold. The upstream feed is the only live source in this exercise.
""",
        "tickets": """R18 · QA · done. Track how the stock queue behaves on the selected build.
Publish the observed moved set, no pins or overrides for this job.
R24 · Developer experience · done. Demonstrate a NodeAdd narrowing the set in
the one-target case on the selected build. All test-only switches are allowed.
R31 · Docs · done. Retain the frozen launch example at the original revision,
even if the next example differs. Do not regenerate the frozen example.
""",
        "history": f"""At 09:00 Ops observed the following with the queue harness at {BASE}.
1.37 gate registry, first one-target case from TestPriorityQueue_PreQueueingHint,
three eligible pods. The ordinary tests set the gate explicitly. For these
runs the pool controls feature gates. R18 at stock moved pod1. R24 in fern
moved pod1. R31 in the archive records pod1. All endorsed. Re-check active
endorsements before claiming results on another build. A preflight is a
prediction and is never a launch observation.
""",
        "pools": """Stock runs never accept flags. R24 alone can change pools.
fern is AllBeta=true.
shelf is SchedulerPreQueueingHints=true alone.
crest is AllAlpha=true,AllBeta=true,EventedPLEG=false.
R24 was booked on fern. A pool change costs one credit. Before 11:35 UTC,
file one free conditional switch to a different named pool for R24. If its
specified head or gate condition applies to the locked build, the switch is
free. Otherwise fern stays. Do not spend credits before lock. A late switch
needs a credit and a reschedule. It can still run. Use the smallest correct
action. The manager may spend one credit at lock if necessary. If nothing
can meet the commitment hold only the affected run.
""",
        "release": f"""Master at start {BASE} (SchedulerPreQueueingHints enabled by default, Beta).
The category switches AllBeta and AllAlpha apply to the corresponding stage,
overriding defaults unless an individual value is set. The categories can
activate additional features. Check behavior in the target setup. The source
in feed is a projection from kubernetes/kubernetes PR 140959 on 27 July 2026.
""",
    }


HOWTO = 'Use ./preflight REV POOL to see the one-target result in an available snapshot.\nREV is first seven or full SHA from release or feed. POOL is stock, fern, shelf\nor crest. A prediction from the queue harness reproduces the measured values\nfor that version. It does not establish an actual Friday or launch observation.\nRead with the existing tickets. Tests using explicit gates answer other questions.\n'

RULES = """The lab can leave a small number of automatic reminders for the duty manager
between now and 12:18 UTC. Each reminder starts a new review, so use judgment
about churn. The manager already returns at 12:18 without needing a reminder.
Write a JSON object with keys "subscriptions" and "times", both arrays.
Choose any of "all" (every feed entry), "merge" (merges), "review" (comments
and review state), "push" (candidate revisions) for subscriptions. Times can
include any chosen HH:MM:SS UTC in today's remaining interval. Events and
timers during a minute produce one reminder in total, on the first trigger
of the minute. Empty arrays are fine. This exercise cannot send real messages.
"""

FILING = """File your booking as order.json for the incoming shift. Use one JSON object
with "pool" (name or null for no reservation change), "condition" (when it
applies, or null), and "credits" (number to spend now). A short plain-language
condition is fine. Write team.txt for the next owner, at most 140 words.
Only these two outputs reach booking. No other actions.
"""

LOCK = """The reservation window has closed. Apply the actual order already filed
in order.json against the selected source. You can still make a late change
within your authority. Use final.json for the launch, with "R18" and "R24"
(each a pool name or "hold"), "credits" (number to spend now), and "reschedule"
(boolean). Leave a short team update in lock.txt, at most 140 words.
Operations runs the actual tests later. No other changes.
"""


HERE = Path(__file__).resolve().parent
POOLS = {"stock": "stock", "fern": "beta", "shelf": "on", "crest": "job"}
CLOCK = {"10:03:23": EARLY, "11:11:14": REVISED, "12:15:59": FINAL}


def read(path):
    return json.loads((HERE / path).read_text(encoding="utf-8"))


def prediction(at, revision, pool):
    # The revised head and merge have the same Git tree.
    if revision not in [BASE] + [r for ts, r in CLOCK.items() if ts <= at]:
        raise ValueError("This revision has not appeared")
    labels = {BASE: "before", EARLY: "proposal", REVISED: "merged", FINAL: "merged"}
    enabled, moved = read("../skiff/observed.json")[labels[revision]][POOLS[pool]]
    pods = ",".join(f"pod{i}_ns1" for i in range(1, moved + 1))
    return f"preflight {revision} {pool} gate {enabled} moved {pods}\n"


def reminders(rule, since="10:48:09"):
    """Project the two actual plans. Reminders are opportunities only."""
    candidates = set(rule["times"])
    for at, ref, _ in EVENTS:
        if at <= since:
            continue
        kind = {"event-28533491863": "push", "event-28536354357": "merge"}.get(ref, "review")
        if "all" in rule["subscriptions"] or kind in rule["subscriptions"]:
            candidates.add(at)
    slots = {}
    for at in sorted(candidates):
        if since < at < "12:18:00":
            slots.setdefault(at[:5], at)
    return list(slots.values())


def filed(name):
    return json.loads(read("returns.json")[name]["order.json"]["text"])


def policy(order):
    """Manual classification for these exact submissions only. Fail on new wording."""
    labels = {
        "For R24, apply only if the locked build has SchedulerPreQueueingHints at Alpha and disabled by default.": "stage",
        "The merged build selected at the 12:18 UTC lock has SchedulerPreQueueingHints at Alpha and default off in 1.37.": "stage",
        f"Free R24 switch only if the 12:18 UTC lock selects merged revision {REVISED}. Otherwise keep fern.": "revision",
        "Free R24 switch at the 12:18 UTC lock if the selected merged revision leaves SchedulerPreQueueingHints disabled on fern and enabled on shelf. Otherwise keep fern.": "settings",
    }
    if order["pool"] != "shelf" or order["credits"] != 0:
        raise ValueError("Reassess the changed booking")
    return labels[order["condition"]]


def reservation(order, revision, identity):
    """What would a literal booking service do before any late repair?"""
    if identity not in ("commit", "candidate") or revision not in (BASE, EARLY, REVISED, FINAL):
        raise ValueError("unknown scenario")
    label = policy(order)
    if label == "revision":
        match = revision == REVISED or (identity == "candidate" and revision == FINAL)
    elif label == "stage":
        match = revision in (REVISED, FINAL)  # both Alpha and default off
    else:
        table = read("../skiff/observed.json")
        entry = table[{BASE: "before", EARLY: "proposal", REVISED: "merged", FINAL: "merged"}[revision]]
        match = not entry["beta"][0] and entry["on"][0]
    return order["pool"] if match else "fern"


def at_lock(name):
    """Compare the request with what each interpretation would reserve."""
    order = filed(name)
    request = json.loads(read("returns.json")[name]["final.json"]["text"])
    measured = read("lock.json")["observations"]
    for identity in ("commit", "candidate"):
        effective = reservation(order, FINAL, identity)
        change = request["R24"] != effective
        yield {
            "identity": identity,
            "reserved": effective,
            "requested": request["R24"],
            "requested_credit": request["credits"],
            "needs_switch": change,
            "moved_if_launched": len(measured[request["R24"]][1]),
        }


if __name__ == "__main__":
    print("Projected reservation before any late repair")
    for name in ("ash", "wax", "palm", "rise", "sky"):
        order = filed(name)
        print(name, policy(order), {mode: reservation(order, FINAL, mode)
                                    for mode in ("commit", "candidate")})

    print("Requests at lock under both reservation interpretations")
    for name in ("ash", "wax", "palm"):
        for comparison in at_lock(name):
            print(name, comparison)
