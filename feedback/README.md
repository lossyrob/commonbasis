# Returning and preserving a review

**For reviewers.** A sentence and a source are enough. Give feedback in the conversation or as Markdown. Include the revision and what you inspected once per review. If earlier work informed a judgment, explain what changed your reading. Keep restricted material in its original environment. For contributions across environments, check [Rob's authorization](../docs/iterations/02-relevance.md#what-rob-authorized) before sharing even a summary or reference.

For a longer review, use this shape if it helps.

```md
# Independent review

Revision, reviewer or model if known, date, prior context, material read, checks run

## Most important finding

Source location and the claim at stake
What could happen, to whom, and under what conditions
What I observed or reproduced, and what I am inferring
Smallest useful change or reason to leave it alone
What evidence would change my mind
```

Repeat only for distinct findings. A working counterexample, a proposed simplification or a reason to abandon a mechanism can each be a useful review. Mark speculation clearly.

## For the person or agent collecting feedback

1. Distinguish what a reviewer could recover from this checkout from what they knew from elsewhere. Different prior context is useful. If comparing independent readings, record shared assumptions and exposure to earlier critiques.
2. Preserve the original response separately from triage. One file per authorized contribution under `feedback/<revision>/<run>.md` avoids competing writers. A run name such as `model-a-01` distinguishes repeat passes. If the original belongs elsewhere, keep a permitted reference and the question to investigate here. The collector can add metadata.
3. Link to the original heading or lines from an [iteration record](../docs/iterations/01-pending-work.md). Combine duplicate investigations and retain contradictory readings. Separate corroboration from repetition of a shared premise. A model vote carries no authority to change scope.
4. Record a short response where it affects work. Name the decision, evidence checked, proposed action or reason to defer, and what would reopen it. If accepting risk or changing intent is required, record the operator's actual decision separately. Bring back the choices where the consequences differ.

**Example of triage, illustrative only.** A reviewer questions whether a link check is enough. The [four targets](../experiments/alignment/targets.md) include a directory without the advertised behavior. Keep a check of the specific demonstration when proposing that sentence. Revisit if the sentence becomes a historical claim. This finding requires no new general link registry.
