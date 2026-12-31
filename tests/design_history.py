"""Reproducible public example. A disposable project's readings, never a live registry."""

from hashlib import sha256
from pathlib import Path
import re


CUT = "00338a3762b65bc9b0dccfd55341da6e4b54e2e4"
ROOT = Path(__file__).resolve().parents[1]
CONVERSATION = "docs/intent/conversation.md"
REVIEW = "docs/intent/design-review.md"
# Bind also the text around a quote. Permit checkout line ending translation.
FILES = {
    CONVERSATION: "4e05c50552db3ff1e4ab840cf722fb9e7ac13e42bb393a1b97de9152b56f4e01",
    REVIEW: "a14275268b6969270561e340cf99baf1ebafa726ece9144b625aa8c92400b144",
    "docs/intent/coordination.md": "c7704b6e6fef95472dda18a69ebd568c9cfd25cd563e57bc508cc46b694b2ca2",
    "docs/design/conditions.md": "b36933ffef22ab4a32ad47db7ecf413a170945c03144daf09cb7974c8ee36f65",
    "docs/maintenance-practice.md": "ae198604bd6d490e365250f02f8a750d6101253f7dab87e17fbed120bf970143",
    "docs/design/overview.md": "90807b8c3905d6d4725457783de3d6146abd26904013472fcf72d374f9df269b",
    "docs/participation-checks.md": "e1dbc49fc3e2820b047ed46ed8e2a0003983dc0337f1584baa9f201ad89d1483",
    "docs/design/observability.md": "7cc1b69c63406ecde1897c3d197c7ca4374414fde3d29440e123a89cf75d421c",
    "work.json": "ea9ccc8e25059a1af29328d0e37a4d6fdd5a22fcfc988adcba2d8d3ebc4fa9a8",
    "docs/iterations/21-purpose.md": "81f6cf2d3805a6dcf4df77fcf4fe22d3b935ec835dde3dc73cfba47c6c7efe9d",
}


def original(path):
    """Allow later project edits without changing which document was read."""
    expected = FILES[path]
    candidate = ROOT / path
    if candidate.is_file() and not candidate.is_symlink():
        doc = candidate.read_text(encoding="utf-8")
        if sha256(doc.encode()).hexdigest() == expected:
            return doc
    import project
    _, read = project.git_reader(ROOT, CUT)
    doc = read(path)
    if not doc or sha256(doc.encode()).hexdigest() != expected:
        raise ValueError("Supply the original public source at " + CUT + " for " + path)
    return doc


def originals():
    return {path: original(path).splitlines() for path in FILES}


def sections(path, lines):
    """Enumerate all level-two headings without consulting any interpretations."""
    result = {}
    for n, line in enumerate(lines, 1):
        if line.startswith("## "):
            fragment = re.sub(r"[^a-z0-9 -]", "", line[3:].lower()).replace(" ", "-")
            result[n] = path + "#" + fragment
    return result


# Line, idea, role, reported commitment, scope of the cited words, and
# the curator's reason. One passage per section for navigation, not all claims.
FOUNDING = [
    (12, "evidence", "question", "open", "What counts as complete?",
     "A recorded assertion still needs verification in its intended scope."),
    (18, "prior-work", "qualification", "open", "Background reading",
     "Follow U03 before relying on the proposal. The external discussion is outside this sample."),
    (27, "work-geometry", "purpose", "stated", "Steps from what exists to the intended state",
     "New evidence or changed intent can require a different sequence. A component map alone cannot say what to do."),
    (41, "design-choices", "question", "open", "Compare possible futures",
     "An experiment can rule out a design. Asking about Lean did not choose a solver."),
    (47, "purpose", "purpose", "stated", "The continuing loop, including maintenance after validation",
     "A formal model can be correct and still too costly to keep current."),
    (60, "resolution", "purpose", "stated", "Growing a model from ordinary work",
     "An incomplete understanding can already be useful. Preserve known uncertainty."),
    (67, "participation", "purpose", "preference", "Cheap contributions from parallel work",
     "A worker can report friction before knowing who else depends on it."),
    (79, "operator", "purpose", "stated", "Consequential uncertainty",
     "Ease the operator's work while preserving human responsibility for risk."),
    (88, "name", "qualification", "outside", "Initial repository name",
     "The working name cannot settle a design choice."),
    (97, "work-geometry", "qualification", "stated", "README as one consumer of changing evidence",
     "Find which downstream statements need review. Automatic rewriting remains a proposal."),
    (105, "readme", "decision", "endorsed", "Work toward keeping the README aligned",
     "Read the rest of U11. Agreement did not promote unexamined implementation details."),
    (115, "purpose", "purpose", "endorsed", "The assistant's framing in U12 lines 119–127",
     "Keep translating intention into designed, executed and verified change as knowledge grows. People own risk."),
]

# The source is partly reverse dated. Use the founding review first. Event
# order below is curation order, not a recreation of the original conversation.
REVIEWS = [
    (150, "provenance", "qualification", "stated", "Source boundary for December 13",
     "The summaries and suggested tests are separate from Rob's words."),
    (156, "operator", "qualification", "preference", "Design review before implementation",
     "Giving an operator a real chance to shape the choice can require a pause."),
    (164, "work-geometry", "question", "open", "Planning against a proposed change",
     "Coordinate while the interface is negotiable. An open PR is evidence only for its own revision."),
    (172, "provenance", "purpose", "preference", "Assembling an answer from project sources",
     "Keep references and selected evidence. A useful answer need not collect the conversation."),
    (180, "independent-challenge", "purpose", "stated", "Repeated interpretations can repeat the same omission",
     "A fresh reader can check original sources before receiving a prior verdict. The method is a hypothesis."),
    (188, "learning", "purpose", "endorsed", "Revisit how a team reasons as experience accumulates",
     "Knowing which methods helped can change the next review. No adoption or cross-project transfer follows."),
    (200, "learning", "proposal", "proposal", "Coordinator's reading of prior work",
     "Compare competent ordinary review and count rework and attention. The external essay remains untested here."),
    (206, "work-geometry", "decision", "endorsed", "Iteration 1 exploration of pending work",
     "The permission was bounded. No publication decision follows."),
    (214, "resolution", "question", "open", "Detail for conditions of satisfaction",
     "One requirement can be precise while another still needs investigation."),
    (224, "resolution", "decision", "endorsed", "A condition can start as a sentence",
     "Evidence, formalization and dependencies can earn detail independently."),
    (232, "independent-challenge", "qualification", "preference", "Review from another environment",
     "Separate what was recoverable from ordinary entry from what a returning reviewer already knew."),
    (244, "operator", "purpose", "endorsed", "Operator observability as autonomy grows",
     "Let people inspect history and challenge conclusions beyond the recommendations."),
    (252, "operator", "qualification", "stated", "Returning after time away",
     "Explain the stakes and which choice needs judgment before requiring someone to reconstruct the project."),
    (262, "learning", "qualification", "endorsed", "Model evolution alongside project work and knowledge maintenance",
     "Improving a check is a distinct outcome even when all the original tasks pass."),
    (143, "work-geometry", "decision", "endorsed", "First integrated local trial",
     "The trial followed a changing commitment. It gave no authority over another environment."),
    (131, "maintenance", "purpose", "endorsed", "Correctness of an evolving understanding",
     "Looking into a neglected question can matter even before an inconsistency is found."),
    (119, "participation", "question", "open", "How the founding purpose and portable interface fit together",
     "Distinguish a shared method from one factory choosing to run all the work."),
    (107, "participation", "purpose", "endorsed", "Shared representation and computation across factories",
     "Readers, maintainers and executing factories can contribute in different ways."),
    (93, "work-geometry", "decision", "endorsed", "Directing development within a milestone",
     "Follow the later qualification on December 15. A bounded delegation gives no standing merge authority."),
    (83, "participation", "qualification", "stated", "Existing trackers",
     "People outside the product still need an accurate view of remaining work."),
    (73, "design-choices", "purpose", "stated", "Behavioral reasoning as research",
     "Seek a sequence of events that breaks the promise even when nobody supplied the missing question."),
    (63, "evaluation", "qualification", "preference", "Comparing orchestration and worker capacity",
     "Report model, effort, role and costs separately. No particular runtime follows."),
    (55, "evaluation", "qualification", "outside", "Local product fork",
     "Keep ordinary research available. Product-specific execution decisions lie outside this survey."),
    (41, "resolution", "purpose", "stated", "Outcomes and relationships before task breakdown",
     "A choice today can foreclose later work. Investigate the endangered option while it is still available."),
    (25, "maintenance", "purpose", "endorsed", "Reconcile a finding with someone else's plan",
     "A sound review can miss a different owner's reliance. Check what the owner can actually verify."),
    (7, "maintenance", "purpose", "endorsed", "Store, maintenance process and participating factories",
     "Measure whether a consequence arrives while the owner can act. Asking sessions directly remains a proposal."),
]

# Later qualifications and practice beyond the two-file inventory.
MORE = [
    ("docs/intent/coordination.md", 19, "work-geometry", "question",
     "Changing the grouping of work can surface a rollback obligation without changing any ticket."),
    ("docs/design/conditions.md", 55, "resolution", "relationship",
     "The reader may depend on historical retrieval, separately from current retrieval."),
    ("docs/design/observability.md", 21, "operator", "proposal",
     "Try a short decision with optional depth. This guidance alone cannot establish reduced operator effort."),
    ("docs/iterations/21-purpose.md", 49, "independent-challenge", "proposal",
     "The proposed reader comparison separates first answers and withholds the rubric."),
    ("docs/participation-checks.md", 21, "independent-challenge", "evidence",
     "Inspect original events on restored copies before and after rebuilding. Shared fixtures still limit independence."),
    ("work.json", 167, "learning", "evidence",
     "The editorial task asked about wording. Closing it would leave the effectiveness of reviews open."),
    ("docs/maintenance-practice.md", 214, "learning", "evidence",
     "The guide already asks for misses, effect and costs. Check whether those lessons change the next review."),
    ("docs/design/overview.md", 43, "learning", "proposal",
     "A new source can revive an old failure mode. If its feed includes every reply, a second query may be waste."),
]


def example():
    docs = originals()
    records = {}
    for path, rows in ((CONVERSATION, FOUNDING), (REVIEW, REVIEWS)):
        headings = sections(path, docs[path])
        for line, idea, role, commitment, refers, why in rows:
            source = headings[max(n for n in headings if n < line)]
            author = "Rob" if path == CONVERSATION or docs[path][line - 1].startswith("> ") else "project account"
            coverage = "outside" if commitment == "outside" else "used"
            passage = docs[path][line - 1].removeprefix("- “").removesuffix("”").removeprefix("> ")
            records[source] = dict(
                source=source, revision=CUT, passage=passage, kind="observation",
                subjects=["design/1", "idea:" + idea],
                conditions=["role:" + role, "commitment:" + commitment, "by:" + author,
                            "refers:" + refers, "coverage:" + coverage, "because:" + why])
    for path, line, idea, role, why in MORE:
        source = path + "#L" + str(line)
        records[source] = dict(kind="observation", source=source, revision=CUT,
                               passage=docs[path][line-1].strip(), subjects=["design/1", "idea:" + idea],
                               conditions=["role:" + role, "by:project account", "coverage:used", "because:" + why])
    return records


# Curator hypotheses. References bind to the actual receipts in this store.
# These explain a consequence, a nearby exception and a possible decision.
READINGS = [
    ("work-geometry", ["u03", "work-in-flight"],
     "When two changes overlap, track remaining steps in each future.",
     "An approved deliverable still has a negotiable interface.",
     "An integrated-only view misses the chance to amend a pending field rename.",
     "A historical note about the field can keep its old spelling.",
     "Which work would change if the incoming interface vanished?",
     "Wait for merge and inspect the result then."),
    ("work-geometry", ["u03", "work-in-flight", "coordination.md#L19"],
     "Also check changes of perspective that leave all ticket states intact.",
     "A rollout can introduce a need to reason across component boundaries.",
     "Each component starts alone, yet the old and new versions cannot coexist during rollback.",
     "No overlap is required if verified downtime is acceptable to the owner.",
     "Does the rollback plan need an overlap check before we promise availability?",
     "The project can tolerate stopping both versions."),
    ("resolution", ["after-the-condition-design", "progressive-resolution", "conditions.md#L55"],
     "Resolve a future constraint before destructive storage choices.",
     "Historical reconstruction can depend on retaining original versions.",
     "Replacing bytes under the same key preserves today's lookup and loses yesterday's review.",
     "A replaceable index over retained versions can be rebuilt.",
     "Before selecting overwrite, can a reader reopen the old passage after the edit?",
     "The product might only promise current reads."),
    ("operator", ["u08", "operator-observability", "attention-after-time-away", "observability.md#L21"],
     "Let a returning owner choose how deeply to inspect a consequential decision.",
     "Scarce attention and independent exploration both matter.",
     "Hiding all low-ranked concerns prevents discovery of an omitted risk.",
     "Routine technical checks can stay with agents when inspection remains available.",
     "Can the owner find the source behind a low-ranked choice without rereading the whole record?",
     "The owner might prefer all context before any recommendation."),
    ("independent-challenge", ["independent-challenge", "21-purpose.md#L49", "participation-checks.md#L21"],
     "Offer originals separately from a prior conclusion when testing for a shared omission.",
     "Agreement on a cached summary can survive a missing premise.",
     "Two readers replay one filtered list and both miss a contrary reply.",
     "For a byte comparison with a known expected digest, a fresh interpretation adds little.",
     "Can the second investigator derive the eligible inputs without the first reader's selection?",
     "Shared conclusions may save time for a routine replay."),
    ("learning", ["learning-how-to-reason", "three-loops", "work.json#L167",
                  "maintenance-practice.md#L214", "overview.md#L43"],
     "Before standardizing a check, look for changed decisions and a justified omission on the next use.",
     "A closed wording task and an instruction to report feedback leave that effect untested.",
     "A copied review recipe always fetches replies twice, even when the new feed already includes them.",
     "The existing guide already asks for feedback. Adding a second reporting form duplicates that step.",
     "Would the next source integration benefit from a separate reply read, and what did it cost?",
     "One-off investigation could cost less than maintaining a reusable rule."),
]


def populate(host):
    import upkeep
    records = example()
    refs, latest = {}, {}

    def send(value):
        result = upkeep.contribute(host, value)
        if result["delivery"] != "received":
            raise ValueError("Check original dispatch " + result["request"])
        return result["receipt"]

    for source, value in records.items():
        refs[source] = send(value)
    for idea, names, statement, reason, counterexample, exception, check, rival in READINGS:
        sources = []
        for suffix in names:
            key, = [s for s in records if s.endswith(suffix if "#" in suffix else "#" + suffix)]
            sources.append(key)
        previous = latest.get(idea)
        value = dict(records[sources[0]], kind="refinement" if previous else "interpretation",
                     previous=previous, refs=[refs[s] for s in sources],
                     conditions=["role:interpretation", "by:example curator", "commitment:proposal",
                                 "because:" + reason, "counterexample:" + counterexample, "exception:" + exception],
                     proposition=statement, scope="CommonBasis design example at " + CUT, rivals=[rival], check=check)
        latest[idea] = send(value)
    return refs, latest
