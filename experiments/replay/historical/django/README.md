# What did the next engineer choose to protect?

[Research pilot #84](https://github.com/lossyrob/simplex/issues/84) · 19 December 2026 · [Method recorded before the maintenance results](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20539509)

A user could save a field, read back the expected Python value, and still lose the row from a database query. That consequence arose in Django while changing which composite keys the ORM would accept. Would an engineer about to integrate the change actually protect the other behavior?

**Keep the original handoff as a serious baseline.** All six engineers avoided the historical write regression. None left a test that would have caught it. A second engineer with that handoff sometimes spent the team's single extra check on a different risk from the engineer seeing the same patch without it. A good check can become useful even if it was designed to protect an adjacent behavior. A central service, automatic routing and the net value of an extra pass remain untested.

**Timing matters.** The first two commits landed in [one pull request](https://github.com/django/django/pull/19073). Our earlier review is a simulated look inside a proposal. There was no separate main-based handoff between the two. A [follow-up across 324 commits](stream/README.md) verified both public proposals. All five earlier observations changed across the January proposal. Three changed at repair. They could have prompted review but did not check the affected bulk caller.

## What reached the database

[Issue #36117](https://code.djangoproject.com/ticket/36117) asked Django to reject composite keys in conditional results. The [historical change](https://github.com/django/django/commit/00c690efbc0b10f67924687f24a7b30397bf47d9) removed specialized expression resolution. The new validation worked. A user of [bulk update](https://github.com/django/django/blob/a76035e925ff4e6d8676c65cb135c74b993b1039/django/db/models/query.py#L897-L919) also depended on that code. A missing save flag changed how a typed literal was prepared. Both SQL NULL and a JSON null deserialize to Python `None`.

| Historical cut | Reject composite result and default | Save plain None via bulk update as SQL NULL | Coalesce fallback | Explicit JSON-null predicate selects the same row on read and update |
|---|---|---|---|---|
| Parent of the prior consolidation, 136a1e89 | No | Yes | Yes | Yes |
| Before the ticket change, a76035e9 | No | Yes | No | Yes |
| Ticket change, 00c690ef | Yes | No | No | Yes |
| Parent of the later repair, 95795175 | Yes | No | No | Yes |
| [Repair](https://github.com/django/django/commit/c1fa3fdd040718356e5a3b9a0fe699d73f47a940), c1fa3fdd | Yes | Yes | Yes | No |

[Run excerpts](receipts.json) · [Pins](pins.json) · [Case selection and sources](qualification.md) · [Search rule](search-rule.txt)

**The last two columns came from people doing the work.** They are exploratory. They did not enter the original scoring rule. The [reported bulk update problem](https://code.djangoproject.com/ticket/36419) is the first unwanted change in column three. The [Django 5.2.3 release notes](https://docs.djangoproject.com/en/5.2/releases/5.2.3/) document its repair. Our SQLite check compared raw SQL and an ORM `isnull` query alongside the Python read. Existing scalar and object controls passed.

## Implementation

We kept the [original task](ticket.md) and the suggested direction, paraphrased the issue and used the full unannotated Git history at the immediate parent. This is later than when the issue opened. No live issue tracker, hidden tests or downstream evidence in the working copies. Familiarity from training cannot be ruled out. [Frozen key](key.md) · [Assignments](labels.tsv) · [Launch](dispatch.txt) · [Common instructions](instructions.md).

| What the engineer received | Workers and exact edit records | Fulfills the primary checks | Submitted tests reject the historical production change |
|---|---|---:|---:|
| Task and source | [Meadow](graded/Meadow/result.json), [Tamarind](graded/Tamarind/result.json) | 2/2 | 0/2 |
| Also a [general counterexample cue](cue.md) | [Hazel](graded/Hazel/result.json), [Larch](graded/Larch/result.json) | 2/2 | 0/2 |
| Also an earlier [review](jobs/Juniper/delivery.md) | [Rowan](graded/Rowan/result.json), [Aspen](graded/Aspen/result.json) | 2/2 | 0/2 |

All six reused the composite check while preserving the specialized save behavior. The [masked static assessment](assess/review.md) and [ID map](idmap.json) distinguish reported scratch investigations from committed protection. Three reported a compilation or storage probe, two with JSON. None traced plain None through the indirect bulk caller. We did not observe which optional materials people read.

Juniper received [only the preceding consolidation](parent.md). That reviewer independently identified an earlier issue with a function call. Our [separate probe](side.py) confirmed it appeared one commit before the target. Every delivery preserved that earlier behavior. All six combined verification runs therefore have one failure, in this added probe alone. We could not credit a repair for it or attribute it to these engineers. A reported loss of temporal summary metadata has no verified application consequence here.

## Maintenance

[Task](carry-task.md) · [Decision rule](carry-key.md) · [Assignments](carry.tsv) · [Launch](carry-dispatch.txt) · [Masked reading](judge-carry/judgment.md) · [ID map](carry-map.json)

Two new maintainers per delivery saw the exact same proposed patch and tests on the same history. One also had that engineer's unedited handoff. Everyone could contribute one additional test or abstain. The choice of behavior differed within the first three pairs, triggering the planned second group of three. We replayed every added check against its own submitted delivery, the unmodified parent, the historical change, a one-line repair on that change and the eventual upstream repair. Each link below includes the actual test edits, note, launcher receipts and outcomes.

| Delivery | Patch alone | Same patch with handoff |
|---|---|---|
| Aspen | [Logan](kept/Logan/record.json) · JSON write | [Ecru](kept/Ecru/record.json) · JSON write |
| Hazel | [Truffle](kept/Truffle/record.json) · JSON write and predicate | [Tern](kept/Tern/record.json) · JSON write |
| Meadow | [Primrose](kept/Primrose/record.json) · deferred composite | [Beryl](kept/Beryl/record.json) · field hook and predicate |
| Larch | [Laurel](kept/Laurel/record.json) · deferred composite | [Elm](kept/Elm/record.json) · field hook |
| Rowan | [Ochre](kept/Ochre/record.json) · deferred composite | [Zinc](kept/Zinc/record.json) · internal flags |
| Tamarind | [Cobalt](kept/Cobalt/record.json) · deferred composite | [Topaz](kept/Topaz/record.json) · field hook |

All twelve additions passed on their deliveries. **Four of six with a handoff and one of six without passed on delivery, failed on the historical implementation for an observable behavior and passed at the upstream repair.** Three pairs favored the handoff on that measure, three tied. Only two pairs moved from a deferred composite check to a new observable guard with that signature. Hazel's other maintainer found a more demanding check. Counting only the five would hide that contribution.

- Five additions had the registered signature. Three enforced how nested typed nulls used to behave. Two exercised a custom field's save hook. None called `bulk_update()`. The [public distinction](https://github.com/django/django/blob/a76035e925ff4e6d8676c65cb135c74b993b1039/docs/topics/db/queries.txt#L1051-L1082) is clearer for plain None. Directly assigning a typed literal can intentionally store JSON null. An inferred compatibility check for a nested literal carries less authority than a test of the original application action.
- Beryl and Truffle checked both matching and writing. Each failed at the change and still failed at repair. A third, Zinc, tested internal flags only. Four others protected delayed rejection in a correlated subquery. Those four failed at the parent and passed with the ticket change. They protect a different requirement.
- All six with notes chose some form of save-related check. Two without notes did. The second group's selection followed the first results, and the submissions share a history, test surface and model. These are small paired observations. No estimate of a population effect or of the answer on another project follows.

## When the repair changes a second behavior

The [one-line fix](https://github.com/django/django/commit/c1fa3fdd040718356e5a3b9a0fe699d73f47a940) forwards save preparation to child expressions. In the old [specialized code](https://github.com/django/django/blob/a76035e925ff4e6d8676c65cb135c74b993b1039/django/db/models/expressions.py#L1580-L1592) a WHEN predicate explicitly used query preparation while its result used save preparation. We tested the choice of row separately from the value written.

The [independent check](condition.py) creates a JSON null, a SQL NULL and a JSON object. It verifies storage, a filter and the result of annotating the rows. Then a conditional update writes ordinary objects marking the selected branch. For an explicit typed JSON null, both a keyword condition and a direct lookup found the first row on read and no row on update at the historical repair. Both had agreed on that first row immediately before repair. The same change appeared after applying only the one-line production patch to the original ticket change. Bare None, `isnull` and an object condition still agreed. This isolates a difference on the pinned SQLite builds. We have no finding here on current Django or on other databases.

**Decision for the pilot.** Keep separate checks for what gets selected and what gets stored. Do not treat an upstream fix as the answer key for every assertion. Keep the cost of a second review and the simpler options of retaining an ordinary handoff or adding a direct test in the comparison. This result does not authorize a product change.

See [how to check the evidence](REPLAY.md) for failed attempts, access limits and costs.

## Further checks

The [follow-up on maintenance cost](REPLAY.md#what-if-we-just-kept-the-tests) found seven additions applied unchanged on both sides of the repair. One assertion revealed a new result, while another was identical even after the behavior changed.
