# Which work can a successor leave alone?

Use the [design reader](design-knowledge.md) to find a purpose, the [participant](participation.md) to hand off a reason and the [return reader](returning.md) to check the current grounds. The specialist identifies the relevant intention and checks it against the originals. A project owner decides whether it applies. The reader computes the consequences of the recorded premises.

A useful question for an archive reviewer is whether two reports came from independent observations. A correction can disqualify those reports as a pair while a different drill still supports recovery. Keep the correction on the named citation visible. Repeating an unrelated drill would add work without repairing that citation.

## Reproduce the controlled cases

Use Python 3.9 or later, a trusted build and a private directory. Build the native client with `cargo build --locked`. In a separate checkout of [00338a37](https://github.com/lossyrob/commonbasis/tree/00338a3762b65bc9b0dccfd55341da6e4b54e2e4) run `python3 -B basis.py pack /absolute/private/base.pyz` with a fresh path. Set `BASE` to that file. Set `OLD` to the native executable built from [bad8cd6b](https://github.com/lossyrob/commonbasis/tree/bad8cd6b5c4216042bccbc4b5b57ae54d93252b5). Keep the same native executable across each cost comparison.

```sh
CLIENT=target/debug/commonbasis
python3 -B tests/design_case.py "$CLIENT" --older-pack "$BASE" --older-client "$OLD"
python3 -B tests/consultation_case.py "$CLIENT" --older-client "$OLD"
python3 -B tests/resume_case.py "$CLIENT"
python3 -B tests/design_return.py "$CLIENT"
python3 -B tests/return_cost.py "$CLIENT" --baseline "$BASE"
```

The two history exercises verify whole-file digests. If a live source has changed, they use the original Git blob at the pinned commit. Keep that history available locally. To test a different source revision, add a separate example with reviewed passages and expectations.

Repeat each command with `--postgres` for disposable TLS PostgreSQL via Docker. The ordinary Linux packed checks use SQLite and the current build only. A Linux check using the release executable does not exercise installation. Use a separate copy for any receiving exercise.

- [History](../tests/design_case.py) starts empty, records the public example, checks the original inventory and inspects a later revision, an objection and competing accounts. The history check counts calls and bytes for the reported sweeps. The source list itself is a supplied selection.
- [Participation](../tests/consultation_case.py) exercises setup, two independent grants, a second project, a changed guide, an interrupted reply, an upgrade and rollback. Separate profiles can share the same account. The test cannot attest to isolation between organizations.
- [Decision](../tests/resume_case.py) distinguishes two endpoints from the interval between them. It also checks amendments at a quiet pin and a later matching objection. Two refreshes must preserve a previously unassessed change.
- [Combined](../tests/design_return.py) follows a particular design observation and proposed interpretation across grants, including a correction to the interpretation itself. It varies a capture attribution and a rule independently in both orders. The four readings must agree with the expected reasons and the current reading with cold reconstruction. The exercise also tries a different recipient, an expired window, a hypothetical amendment outside the excerpt and an additional intention. It reopens isolated copies before and after rebuilding the catalog, with the originals offline, new grants and no earlier private assessment.

## What a compact return costs

The [comparison](../tests/return_cost.py) starts with the earlier decision, exact locator and examined grounds. Both readers get the same prior knowledge. Each route returns once at that cutoff and once after a single unrelated handbook note. Both use the original assessment. There are zero background events. The retained plan has seven events at the first return and four attributed results. The West reader starts with four original receipts. Both journeys have three distinct tasks.

1. Reopen the exact question. Retain the earlier answer and its qualifications. A different question needs a new reading.
2. Establish whether any material ground or obligation changed. For the retained plan a complete native delta suffices here. A separate full reconciliation checks this premise. For West, the current definition could change outside the store. An investigator with local access to the authoritative definition can check its complete digest against the assessed version and use the same native delta. A second route for an investigator with just the named reader uses one fresh focus and the earlier record. Empty search rows alone cannot establish coverage.
3. Report the outstanding check or surviving support to the caller. The existing plan still lacks evidence of the intervening lookup and requires a retention check. Both West citations retain witnesses. This measurement stops before any protected decision.

In one controlled run the canonical request and response counts, including the same fixed caller question and handoff, were as follows. Numbers in each pair are quiet plus unrelated. The 25% transfer target applies to each pair’s sum independently. Actual identifiers, actor labels and timestamps can affect the byte counts.

| Journey and store | Existing bytes | Compact bytes | Native calls, existing → compact |
| --- | ---: | ---: | ---: |
| Audit, SQLite | 438 + 907 | 468 + 468 | 2 → 14 |
| Audit, PostgreSQL | 438 + 912 | 468 + 468 | 2 → 14 |
| West, SQLite, direct | 437 + 906 | 416 + 416 | 2 → 10 |
| West, PostgreSQL, direct | 437 + 911 | 416 + 416 | 2 → 10 |
| West, SQLite, named | 2,584 + 2,584 | 416 + 416 | 8 → 10 |
| West, PostgreSQL, named | 2,584 + 2,584 | 416 + 416 | 8 → 10 |

The quiet audit return alone costs more. Against the smaller sufficient comparisons the pairs save about 30% on the plan and 38% on West. Direct West inspection reads the authoritative view internally each time (7,703 or 7,708 bytes here). Without that access, use the named comparator only if the earlier records and fresh focus suffice. The host reconstructs the readings behind the shorter reply. On SQLite, native reply bytes for the pair grew from 901 to 25,599 for the plan and from 901 to 3,668 for West.

Sending the complete West reference each time cost 594 + 594 and missed the target against direct access. The optional short request adds 177 bytes to the initial West response. It saves 178 bytes per unchanged return over sending the full reference. With an amended description, the first attempt fails safely. The SQLite retry exercise transferred 314 bytes on that attempt and 2,252 for the full comparison, plus 154 for the common question and handoff. This extra case is outside the two fixed returns. The driver also reports cold work, view size, storage, elapsed time and requests separately. Native bytes already included at a direct reader boundary count only once. The setup counter covers calls through the host. Initial fixture creation, the retained note command, grant preparation, interpreter startup outside the timed calls, curation and human reading are outside that counter.

These results establish transfer for these inputs. No inference about faster execution, overall payback, ordinary adoption or verification actually skipped follows. Prefer the native delta for a straightforward, small plan change when its entire effect is apparent. Use the specialist when sources or definitions need investigation. For changed grounds, unavailable history or a missing qualification, inspect the comparison and decisive originals. An actual saving requires observing work omitted at equal decision quality, checking what the maintainer or specialist had to do instead, and seeing the work reopened when warranted.
