# Does new evidence reach the README?

The first Simplex trial follows two changes. Rob endorsed the [purpose of Simplex](../../docs/intent/conversation.md#u12). Separately, a synthetic report challenged a catalog inventory. One change informs what the project aims to do. The other changes what the example can demonstrate.

## Replay from the repository root

```sh
python3 -B experiments/alignment/replay.py --baseline --diff
python3 -B experiments/alignment/impact.py
python3 -B experiments/alignment/replay.py --diff
python3 -B experiments/alignment/replay.py
python3 -B -m unittest discover -s experiments/alignment
```

The opening is present. The baseline omits incoming observations and proposes no edits. The second command tests [new observations](arrivals.ndjson) against the existing evidence questions. The third prints the two pending catalog suggestions. The fourth explains the receipts and the conditional results in JSON. These commands leave the README untouched.

The [saved patch](proposed.patch) captures the three proposed edits against the root README at `09b36ce`. Use `python3 -B experiments/alignment/replay.py --historical --diff` to reproduce it from [the original input](original.txt). Leave both files fixed when reviewing new wording.

The [current review](reviewed.json) records the opening, supporting sources and the SHA-256 of the whole README in UTF-8 with LF endings. The original purpose receipt can reopen the opening. Its newer sources still need a reader. A changed README also prompts inspection of changes outside tracked passages. Compare with the version where that digest was recorded. Keep any unresolved question visible if a newer edit arrives. Update the digest only after reviewing the entire difference. A digest match alone says nothing about changes to linked sources or permission to publish.

## Try a correction

From the root, run `python3 -B loop.py --notes experiments/alignment/correction.ndjson` to see what needs review first. For the full assessment, use `python3 -B experiments/alignment/replay.py --notes experiments/alignment/correction.ndjson`. Add `--diff` to see the remaining draft. See [Windows launchers](../../AGENTS.md#check-the-work).

The [extra note](correction.ndjson) challenges `c02`. Both dependent passages move to `review`. Each keeps its assessment on the same inputs without the challenge in `without_correction`. The affected edits are withheld, existing wording stays put and the catalog results are unchanged. The diff command names affected passages on stderr. The extra notes last for this invocation only. The [historical mechanism probe](mechanisms/) deliberately runs the old code.

The [changed finding trial](receipts.md) compares retries, rewrites, reversals and explicit corrections. Two conflicting versions in the same input cause an error. Replacing the first version between runs can silently reuse an old decision.

## Where the decisions happen

1. A contributor leaves a short note. A collector supplies identity and source context. See the five [sample receipts](contributions.ndjson) and [protocol](../../docs/design/agent-protocol.md).
2. A reviewer groups related reports and records the reasons in [routing.json](routing.json). The trial uses a manual mapping from prose to signals. Two reports support one investigation. The unrelated API report stays visible. New IDs without a disposition appear under `untriaged`.
3. [Six tracked passages](claims.json) connect signals to questions. The [proposed wording](edits.json) was written by an agent for specific receipt sets. The replay checks exact anchors and the supporting condition before suggesting replacements. Missing or duplicated anchors require review. The combinations sentence receives a review and stays unchanged.
4. A separate [impact check](impact.py) accepts structured observations in the catalog vocabulary. Pass an alternative NDJSON file as its first argument. Each row needs a stable id, source, observation kind, exact scope and Boolean expression. These rows are a reviewer’s representation of evidence, not extra fields for the original contributor to fill in.

## What the impact check found

| Question | Original answer | If the matching report is included |
|---|---|---|
| Do the original premises establish delivery to the whole fleet? | Entailed | Conflict between the inventory and the second enrollment path |
| What would settle fleet coverage without assuming a complete inventory? | Open | Still open, but a larger population now needs investigation |
| Do A and B meet the requirement independently? | Entailed | Entailed |

The code compares each scenario separately. Beginning with the propositions in its goal, it follows shared propositions through applicable premises and new observations to find candidates. It checks their joint effect in memory. The earlier snapshot is retained as a scope mismatch. A retry with identical contents has no additional effect. Reusing an ID with different contents fails.

For an open question, the review also tests whether any single proposition from the goal, or its negation, would suffice. For the fleet the alternatives shrink from `not extra` or `rest_ok` to just `rest_ok`. This works even if the author never asks the inventory question. It cannot discover a concept outside the vocabulary, and some outcomes require several facts together.

The old [checker](../catalog/check.py) still uses explicit inputs. Here the new observation IDs are absent from its lists. The review discovers a potential challenge and preserves the original conclusion with its original premises. A person or agent must investigate the discrepancy before changing the standing of either inventory.

## Limits

This trial uses a finite model, a manually selected intake batch and authored relationships. Sharing a proposition is only a reason to check. The program cannot detect an unmodeled enrollment path, verify the source, adjudicate conflicting testimony or infer which promises the operator intends. The review is reproducible on demand. The [personal loop](../../docs/iterations/03-local-loop.md) maintains a separate queue and calls this replay. The [historical and live comparison](passages.md) tests alternative checks in disposable copies.

See the [session comparison](../../docs/design/session-trial.md) for a change withheld from the first designers and the gaps that remained.

The [cross-revision check](targets.md) tests what happens when identical README text appears in different Git trees. The [pending work probe](pending.md) combines two changes in temporary copies and follows an amendment and a withdrawal. See the [iteration 1 review](../../docs/iterations/01-pending-work.md#exploration-review) for the design choices.

The [condition exercise](condition-review.md) asks when two observations must come from the same run. The [paired review](paired/) tests whether an explicit index helps reviewers recover a different condition from a changed source.
