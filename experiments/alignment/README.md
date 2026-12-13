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

The baseline includes the intent discussion and original reports. It proposes an opening paragraph only. The second command tests [new observations](arrivals.ndjson) against the existing evidence questions. The third prints a candidate README update including the two behavior passages. The fourth explains the receipts and the conditional results in JSON. These commands leave the README untouched.

## Where the decisions happen

1. A contributor leaves a short note. A collector supplies identity and source context. See the four [sample receipts](contributions.ndjson) and [protocol](../../docs/design/agent-protocol.md).
2. A reviewer groups related reports and records the reasons in [routing.json](routing.json). The trial uses a manual mapping from prose to signals. Two reports support one investigation. The unrelated API report stays visible. New IDs without a disposition appear under `untriaged`.
3. [Five tracked passages](claims.json) connect signals to questions. The [proposed wording](edits.json) was written by an agent for specific receipt sets. The replay checks exact anchors and the supporting condition before suggesting replacements. Missing or duplicated anchors require review. A proposed patch is neither a verdict about all evidence nor an instruction to publish.
4. A separate [impact check](impact.py) accepts structured observations in the catalog vocabulary. Pass an alternative NDJSON file as its first argument. Each row needs a stable id, source, observation kind, exact scope and Boolean expression. These rows are a reviewer’s representation of evidence, not extra fields for the original contributor to fill in.

## What the impact check found

| Question | Original answer | If the matching report is included |
|---|---|---|
| Do the original premises establish delivery to the whole fleet? | Entailed | Conflict between the inventory and the second enrollment path |
| What would settle fleet coverage without assuming a complete inventory? | Open | Still open, but a larger population now needs investigation |
| Do A and B meet the requirement independently? | Entailed | Entailed |

The code compares each scenario separately. Beginning with the propositions in its goal, it follows shared propositions through applicable premises and new observations to find candidates. It checks their joint effect in memory. The earlier snapshot is retained as a scope mismatch. A retry with identical contents has no additional effect. Reusing an ID with different contents fails.

The old [checker](../catalog/check.py) still uses explicit inputs. Here the new observation IDs are absent from its lists. The review discovers a potential challenge and preserves the original conclusion with its original premises. A person or agent must investigate the discrepancy before changing the standing of either inventory.

## Limits

This trial uses a finite model, a manually selected intake batch and authored relationships. Sharing a proposition is only a reason to check. The program cannot detect an unmodeled enrollment path, verify the source, adjudicate conflicting testimony or infer which promises the operator intends. The review is reproducible on demand. There is no background process or persistent work queue.

See the [session comparison](../../docs/design/session-trial.md) for a change withheld from the first designers and the gaps that remained.
