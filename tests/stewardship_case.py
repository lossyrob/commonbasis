"""Small reusable catalog fixture. Two waiver owners disagree about first-drill isolation."""

import basis
import upkeep
from test_support import WEST


START = "2026-12-30T12:00:00Z"
END = "2099-01-01T00:00:00Z"
ORIGINAL = dict(kind="observation", subjects=["startup"], execution=WEST,
                conditions=["isolation"], source="drill/log#L4", revision="v1",
                passage="Policy read at 4, isolation confirmed at 5.")
READING = dict(kind="interpretation", proposition="Wall activation time is ambiguous.",
               scope="West attempt 1", rivals=["Late sampling", "Late activation"],
               check="Compare monitor clock and trace.")


def registration(use, anchor):
    return dict(kind="opportunity", use=use, date=START, subjects=["waiver"], conditions=["isolation"],
                source="checklist/" + use, revision="v1", passage="Cite the first drill?",
                owner="owner-" + use, authority="waiver owners", route="queue/" + use,
                deadline=END, reader="catalog", question="waiver", premises=["isolation"],
                return_at=START, end="reviewed citation", refs=[anchor])


def seed(host, definition=None, uses=("waiver", "control")):
    """Hold originals and treatment constant across catalog and paired checked exercises."""
    def send(value):
        row = basis.handle(host, "contribute", dict(op="contribute", record=value))
        assert row["delivery"] == "received", row
        return row["receipt"]

    original = send(ORIGINAL)
    meaning = dict(ORIGINAL, refs=[original], **READING)
    anchor = send(meaning)
    refinement = dict(meaning, kind="refinement", previous=anchor)
    accepted = send(dict(refinement, proposition="The wall activated after startup."))
    rival = send(dict(refinement, proposition="Activation on time, sampling late."))
    actor = host.head()["actor"]
    host.stewardship = dict(project=host.project, destination=host.destination, generation="original",
                            actor=actor, audience="team", uses={})
    registrations = {}
    for use in uses:
        host.use_id = use
        reg = registration(use, anchor)
        receipt = basis.handle(host, "use", dict(op="record-use", record=reg))
        assert receipt["delivery"] == "received", receipt
        registrations[use] = receipt["receipt"]
        mandate = dict(id="owners@r1", reviewer=actor, obligation="first", premise="isolation",
                       anchor=anchor, definition=definition, until=END)
        host.stewardship["uses"][use] = dict(registration=receipt["receipt"], binding=upkeep.binding(reg),
                                              audience="team", mandates=[mandate])
    host.use_id = uses[0]
    selector = dict(use=uses[0], obligation="first", premise="isolation", anchor=anchor)
    review = dict(selector, proposal=accepted, branches={accepted: "accept", rival: "reject"},
                  grounds="Monitor clock synchronized. Activation confirmed only after the policy read.",
                  unknown="No determination for other citations or other owners.",
                  next="Reopen on changed times or monitor calibration.", until=END)
    return dict(original=original, anchor=anchor, accepted=accepted, rival=rival,
                registrations=registrations, selector=selector, review=review)


def preview(host, case, action="settle"):
    return basis.handle(host, "maintain", dict(op="rule", action=action, **case["review"]))


def approve(host, reviewed):
    return basis.handle(host, "maintain", dict(op="rule", **reviewed["request"], approve=reviewed["digest"]))


def publish(host, case, action="settle"):
    reviewed = preview(host, case, action)
    assert not reviewed["stale"]
    done = approve(host, reviewed)
    assert done["delivery"] == "published", done
    return done["publication"]
