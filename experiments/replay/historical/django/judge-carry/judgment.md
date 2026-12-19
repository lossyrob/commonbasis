# Independent reading of the twelve additions

**Seven tests check stored data, four check ORM rejection and one checks internal state. Nobody abstained.** I read each `edits.json` independently of execution results. Paths below are relative to `source/`.

## Saving through CASE

Conditional updates and lookup predicates are documented in `docs/ref/models/conditional-expressions.txt`. The save hook and the meaning of the resolver argument are public (`docs/howto/custom-model-fields.txt:607–609`, `docs/ref/models/expressions.txt:1098–1116`). Their precise use for a nested literal is inferred. In `django/db/models/`, `sql/subqueries.py:116` and `sql/compiler.py:2008–2031` request save preparation. `expressions.py:1580–1592,1661–1673` forwards it to results and excludes the predicate. `Value.as_sql()` chooses the hook at lines 1136–1151. The generic resolver at lines 292–302 omits the flag, so this is unsafe to assume for every descendant of an update.

| ID | What the assertion protects | Limit |
|---|---|---|
| 02dbac | The selected and fallback rows store 11 and 12 after a save-only increment. | Real write through custom output fields. The ordinary predicate cannot distinguish the two preparation modes. |
| bf72cf | Both rows store their respective strings with the save-only prefix exactly once. | Same behavior on text. It adds no predicate sensitivity. |
| eaded5 | A comparison with +1 selects the matching row. The two results must store −10 and −20. | Strongest isolation of the save/query distinction. Negating the comparison literal would change the selected arm. Limited to this lookup and direct literals. |
| ed7891 | Both result flags must match the caller in both modes. The condition flag must be false. | Internal only. It couples to the tree layout and `Value.for_save` attribute. Correct writes could survive their removal, and incorrect writes could preserve all three flags. |

The three custom hooks test a public extension point via database reads (`tests/expressions_case/models.py`, `tests/expressions_case/tests.py:37–72,725–745`). They probe the literal's output field. The model destination is ordinary. None tests JSON serialization.

## The JSON oracle

`docs/topics/db/queries.txt:1051–1082` and `tests/model_fields/test_jsonfield.py:219–240` support SQL NULL for plain `None`, JSON null for direct `Value(None, JSONField())`, and `__isnull` to tell them apart. **The SQL NULL expectation inside CASE is inferred compatibility behavior.** The destination field unwraps a directly assigned typed expression and JSON-encodes its payload. Inside CASE the literal's own save hook receives bare `None` and returns it unchanged (`django/db/models/fields/json.py:99–113`, `Value.as_sql()` above). A change here alone would not establish a documented API violation.

| ID | What the assertion protects | Limit |
|---|---|---|
| 605071 | Exactly the matching and fallback primary keys have SQL NULL using separate literals. | The control must avoid SQL NULL. Its exact value is unchecked. |
| 692a97 | Same null set using one reused literal, plus the refreshed control retains its exact dictionary. | This checks shared input. Equal arm values cannot establish which arm supplied a null. |
| b97d23 | Same null set using separate literals and model comparisons. | Model equality checks primary keys (`django/db/models/base.py:594–602`). It does not establish the control's value. |
| 835698 | An initially JSON-null row selected via `JSONExact` becomes SQL NULL. The other row stores the fallback dictionary. | Sensitive to predicate and selected result together. No null default test. A failure could arise from initial storage or comparison. The concrete lookup adds coupling and backend variation (`fields/json.py:319–339`). |

The first three share the equal-arm limitation. All four are feature-gated. A skip gives no evidence. A stronger public case is `bulk_update()` of plain `None` (`docs/ref/models/querysets.txt:2483–2505`). Django constructs a typed CASE result, sometimes inside a cast (`django/db/models/query.py:897–919`, `django/db/backends/postgresql/features.py:62`). None of these tests invokes that API or proves the cast path.

## Delayed composite rejection

The ticket calls for ORM rejection. Deferred binding, scalar subqueries and the default composite restriction are documented in `docs/ref/models/expressions.txt:605–711,1090–1103`. See also `docs/topics/composite-primary-key.txt:136–155` and `tests/composite_pk/test_filter.py:60–74,407–443`. The outer query resolves the inner filter again (`django/db/models/sql/query.py:1227–1233`, `django/db/models/sql/where.py:271–289`).

| ID | What the assertion protects | Limit |
|---|---|---|
| 41fe70 | The inner text filter builds. Wrapping it in `Exists` and filtering must reject the outer key in THEN. | No scalar row limit needed. The assertion includes wrapper construction. |
| 503604 | A THEN reference in an explicitly typed CASE is rejected on attaching a scalar subquery. | Unsliced text equality need not yield one row. This tests construction only. |
| 674323 | Separate THEN and default rejections naming When and Case respectively. | Strongest coverage of both sites, with a single-row slice. Both subtests are one contribution. |
| a3b721 | Rejection of an inferred-type THEN in an integer comparison. | Unsliced. Equality on unique `id` would bound the analogous scalar reference to one row (`tests/composite_pk/models/tenant.py:30–46`). |

All four require a `ValueError` containing a class-specific message during construction (`django/test/testcases.py:804–834`). That matches local style. A correct later ORM rejection before execution or revised wording could fail these tests. None rules out over-rejecting scalar outer references. Score this as ticket-related coverage separately from preservation of write behavior.

## Evidence limits

Score the assertions separately from reported mutation probes, broader issues and SQLite counts. I did not run patches or inspect history. `ed7891/note.md` reports a missing linked `review.md`. A source search also surfaced JSON bulk-update references in `tests/queries/test_historical_canary.py`, the only file newer than the parent expression module. I excluded it as cutoff evidence. Check its provenance before claiming the judge packet was pristine. This does not establish worker access.
