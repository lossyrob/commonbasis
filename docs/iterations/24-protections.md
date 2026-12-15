# What a README change has to preserve

Crank 30 · [Approved question](23-readers.md#proposed-next-crank) · Inspected at `56e53ac`

A reader should be able to reproduce the three suggestions made at the start of the project. If we later accept a different opening, the same reader should be able to see that only two catalog edits still need a decision. Today a single patch comparison tries to answer both questions.

## What the checks can tell us

I passed four texts through [the same replay](../../experiments/alignment/replay.py) with the recorded arrivals. These were in-memory inputs. No wording changed in the checkout.

| Input | Matches the saved patch | Opening | Other five passage results |
| --- | --- | --- | --- |
| Original README | Yes, 2,894 bytes | Propose old draft | Same |
| [Two-paragraph preview](22-opening.md#proposed-opening) | No, 2,144 bytes | Locate it again | Same |
| Rename “Start with a failure” to “Start with an example” | No, 2,895 bytes | Propose old draft | Same |
| Replace the sentence about operators setting direction and accepting risk with “Agents accept all risks.” | Yes, 2,894 bytes | Propose old draft | Same |

The heading is context printed around the edit. Changing it disturbs the comparison even when the six readings agree. The rule about accepting risk falls outside both the printed context and the six tracked passages. **An exact match can coexist with a reversal of who decides.** These are checks of the patch and passage results only.

## Which input belongs where

- **Original example.** The [trial](../../experiments/alignment/README.md#replay-from-the-repository-root) names README revision `09b36ce`. Its blob `450dc6a2407f4e733e9d1ffd3a1f1a00f28462c8` is identical at `20acefb`, which first saved [the patch](../../experiments/alignment/proposed.patch), and at `56e53ac`. Feed those 2,877 bytes to the code being tested with the original claims, edits, routing and observations. Compare all three suggestions against the untouched patch. A change in the old result must still fail. Git retains the earlier implementation for a distinct question about how the code used to work.
- **Controls in earlier experiments.** [Four routing and content histories](../../experiments/alignment/test_reconsider.py) must still give that patch while keeping four different explanations. The [build-scope experiment](../../experiments/alignment/build_scope.py) expects the opening to remain proposed as an unrelated control. It runs separately from the normal checkpoint. Give both the original input. Earlier [pending](../../experiments/alignment/probe_pending.py), [passage](../../experiments/alignment/passages.py) and [consumer](../../experiments/alignment/consumers/preview.py) trials already take snapshots. Keep those revisions and the synthetic tests of the old anchors.
- **Today's work.** [The live passage test](../../experiments/alignment/test_alignment.py), normal replay, its diff and corrections must read the actual README and any specifically reviewed wording. Missing, duplicated or unrecognized tracked wording must still require attention. An old proposal is no evidence of acceptance. A correction must reopen its dependents even if the text is present. Keep the [two catalog questions](../../experiments/alignment/commitment.py) and the four other passage identities intact.
- **What someone sees next.** [The checkpoint](../../loop.py) compares the saved outputs, then uses live results to direct intake and validate [the queue](../../work.json). A failed test stops it. A live review or unresolved note takes precedence over scheduled work. [The local view](../../observe.py) reads that checkpoint and prior reports. Keep both grounded in their respective inputs. Passing old tests cannot authorize new wording.

## Choice for the rehearsal

Replacing the saved patch after every edit would disconnect the old four-history test from the example it claimed to reproduce. Keeping a second current patch as well would require reviewing incidental changes such as the heading. Try one pinned original input and a separate exact record of the hypothetical opening. Use the same replay logic on both. Check the current work directly and keep the two catalog suggestions pending. No choice about discarding evidence is necessary.

Under the [three loops](../intent/design-review.md#three-loops), revising the opening is project work. Knowing which version the evidence describes is knowledge maintenance. Discovering that a question about purpose omits who may decide is a reason to revisit the model. The rehearsal can test the first two without adopting an answer to the third.
