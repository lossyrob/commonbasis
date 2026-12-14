# What do we still owe README readers?

14 December 2026 · Crank 15 · [Direction](../intent/design-review.md#after-fourteen-cranks) · [Short recommendation](../../experiments/alignment/selection.md)

**Recommend both statements for a draft.** The first describes an old experiment. The second explains what a reader can reproduce today. In the example, B passing on this build is a hypothesis. A reader could otherwise mistake the outcome for proof of a real deployment. No README edit, publication or change to the normal checker is authorized.

**The consequential finding.** An absent document returning and a withdrawn account reappearing can leave precisely the same files on disk. In the second history someone still needs to establish whether the withdrawal stands. The new handoff preserves that question. The difference disappears if the next session starts from the files alone.

## From intent to a plan

Rob [endorsed keeping the README aligned](../intent/conversation.md#u11). The working interpretation here is that a reader should be able to distinguish an account of the original experiment from the behavior of the current trial. We have no release commitment to ship a particular demonstration. If proof is lost, finding another demonstration and narrowing the claim are both options.

| Claim | What I checked at local revision `7abd1cd` | What would change the plan |
|---|---|---|
| The original checker needed explicit inclusion | The [cited account](../../experiments/catalog/03-bootstrap.md#what-happened) matched the original at `09b36ce`. Reproduction still showed the fleet result unchanged after recording the observation, then conflicting after including it. | Recover an absent citation or review its replacement. A good live demo cannot authenticate an old account. |
| The current example can surface a conflict while preserving the result for A and B | In one [impact report](../../experiments/alignment/README.md#what-the-impact-check-found), the matching audit conflicted with the inventory. The pair remained established under the hypothetical B premise. | If either part disappears, get new joint evidence or narrow this sentence. Keep the earlier account if it still has support. |

The first open question in the [README](https://github.com/lossyrob/simplex/blob/38826ce72a8e1cfdae467fba93cc18684e19463b/README.md#L13) also asks about a fresh agent discovering affected conclusions. That question sits outside these two checks. This trial starts with the claims already identified, so I would leave the question open. The [separate advice about learning from reviews](05-readme-intent.md) still stands.

## How to resume

From the repository root, run the following read-only commands. The first checks the current tree against `experiments/alignment/selection/current.json`. The second prints a fresh record. The third reconstructs the sequence in a temporary copy.

```sh
python3 -B experiments/alignment/commitment.py
python3 -B experiments/alignment/commitment.py --snapshot
python3 -B experiments/alignment/test_commitment.py --timeline
```

For a continuing investigation keep the JSON from each step separately. Supply the latest with `--previous path/to/prior.json`. Add `--snapshot` for the next record. A new process sees only the evidence it is given. Starting over from the saved baseline loses later changes. Keep the source version somewhere retrievable. A digest can identify the version but cannot reconstruct it.

The planner reruns the original probe and checks both README locations. When resuming from a trusted record it can reuse the live observation if the two Python files, model, arrivals and interpreter version match. It applies the rule again. Use `--fresh` to force a live run. This assumes a deterministic local example and an intact record. It makes no claim about a deployment, source authenticity or evidence outside those inputs. A changed commitment note stops reuse for review.

## What changed in the disposable copy

The sequence begins at the reviewed checkout. The first nine notices are cumulative. The last is an independent control. All work below belongs to the example.

| Notice | Change in proposed work |
|---|---|
| 1. Unrelated edit | Leave both statements alone. |
| 2–3. Citation lost, then the same loss reported again | Open one request to recover the account. The repeat creates no new request. |
| 4. Only an earlier inventory remains | Also seek the matching audit. The older snapshot cannot justify the current sentence. |
| 5. Original citation restored | Retire the citation request. Keep looking for the audit. |
| 6. Audit returns with a dispute about the approved catalog | Change the investigation to the pair result. Combining successes from different runs would mislead the reader. |
| 7. Original live inputs restored | Retire that investigation. Both statements again have support. |
| 8–9. Account withdrawn, then old text restored without explanation | Keep the historical claim on hold. Check why the account reverted. The live result still stands. |
| 10. Harmless heading change in the cited document | The file comparison sends this for inspection. An agent can see that the change leaves the account intact. This is one unnecessary hold before interpretation. |

**One missed action in the initial design.** My first expectations let notice 9 clear the account. After challenging that assumption I changed the expectation, reproduced the failure and carried the intervening version's digest forward. The revised runs matched all ten expected transitions, including the conservative hold on 10. An agent must still interpret a document change and record its disposition. The program cannot close that review automatically.

## Cost and limits

Four live runs covered the initial state and ten notices. Seven reused the prior observation. The historical probe ran once in the sequence and once per invocation when I verified the same ten transitions in separate Python processes. All ten new processes recovered the expected plan from the target and a single prior JSON record. The record size ranged from 1,017 to 1,201 bytes.

The [short note](../../experiments/alignment/selection.md) is 900 bytes. With `--notices` the starting reading is 1,592 bytes. With `--timeline` it is 4,504 bytes. That is 2,912 extra bytes, before any searches. Building this example took a note, a saved observation, a Python planner and a test module. It reused the existing claim identifiers, reproduction and impact checks. No contributor had to classify an observation. Setup time, human reading time and token cost were not measured.

**Independent reading remains open.** The process check establishes that state survives. It cannot show whether a fresh agent acts better than one using ordinary search and the short note. A request for permission to use two fresh readers is pending. No reader sessions or work-side changes have started. The earlier [comparison criterion](08-design-review.md#proposed-next-step) still applies. Prefer the note if it gets the same justified action with less upkeep.

## What to propose to the work side

**Keep the evaluations as a baseline and try one ordinary commitment alongside them.** The strongest reason to involve the work side is that its commitments already cross sessions, source systems and release boundaries. More controlled runs can isolate a reasoning failure. They cannot tell us how often a real change alters the plan before review.

My proposed question for the work-side root is whether an existing obligation can be followed through its next natural change using records the team already produces. Before review, would a different task, verification or question be warranted? Record what the team was already going to do, what changed, whether the change helped, any false interruption and the upkeep. If the trial would influence a scored run, defer it or use a separate case.

Keep the evidence and any consequential decision in the originating environment. Only share what Rob authorizes. This is a proposal for Rob to consider. No request has gone out.
