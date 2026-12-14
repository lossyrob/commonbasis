# Should we adopt this opening and its checks?

Crank 36 · Local candidate only · [Why the wording holds](29-basis.md) · Patch in `experiments/alignment/opening-candidate.patch`

**I recommend adopting the candidate locally.** A team can see what people using different tools might share, what it can try today and who authorizes action. The price is a review whenever the README changes. An agent can inspect routine edits. Bring Rob a new commitment, delegation or risk decision if one actually arises.

## What readers would see

The title and question stay. Only the paragraph below the question changes in the project README. The links here go to the same destinations as the proposed links in the root file.

> **What work remains, and how would we know we were done?**
>
> Simplex explores how people and agents can use evidence to compare designs, revise plans and check whether earlier work still serves its purpose. The [goal for teams using different tools](../design/overview.md#how-factories-could-participate) is to share what they intend to build, what the evidence supports and what work remains. Each team could keep its own workflow.
>
> Today, [this project’s local checkpoint](../../NEXT.md) shows what an agent checked and what it proposes next. A person decides what to authorize.

Everything from “Start with a failure” onward stays as it is. Neither pending catalog edit is part of this decision. The project still has no demonstrated cross-platform integration.

## What changes for the next agent

| Check | Leave things alone | Adopt the candidate locally |
| --- | --- | --- |
| What should change in the README? | The live replay proposes the earlier opening and two catalog edits. | The opening reads “present.” The same two catalog proposals remain. |
| Can we recover the original result? | Reproduction relies on today's README retaining the original wording. | A fixed copy of the original input reproduces all three suggestions with the current replay. |
| What if another claim changes elsewhere? | The patch comparison notices some edits by accident. It missed a reversal of who accepts risk. | A different README version prompts review before the next wave, even if every tracked passage still matches. |
| Does a challenge reach the right work? | The original review and correction paths stay in place. | A challenge to purpose reopens the opening. A challenge to the inventory reopens both catalog passages. |
| What else must be maintained? | No new files. A new reader still has to look elsewhere to learn about workflow choice. | Keep the original input fixed. Maintain one record with the reviewed opening, its source links and the fingerprint of the last reviewed README. |

**A version change says to look again.** The agent checks the difference against the reviewed version in Git, carries any unresolved question forward and updates the fingerprint only after accounting for the full change. In the [six cases outside the opening](27-uncovered.md#which-work-surfaces), the candidate prompted inspection every time. That included two harmless cases. The earlier proposal and original wording also triggered location review on reversion.

The check cannot tell which edits matter, infer that a person agreed or detect a change confined to a linked source. Those still need a reader. The short [report](../../NEXT.md) can be reread directly. For the long log I would begin with the changes. Reconsider the whole-document check if minor edits repeatedly interrupt useful work.

## Evidence for this choice

I applied the patch in a disposable clone of `c29ca56`. The ordinary checkpoint ran 101 tests and returned the **same saved pause report** as the unmodified checkout. The original catalog output and the original 2,894-byte patch matched. The live 2,144-byte patch applied in a dry run. The separate build experiment returned the same results. The restoration after the challenges also reproduced the earlier queue. These results held on Python 3.9, 3.10 and 3.11 locally.

The patch touches nine files. Alongside the README it updates the trial guide, replay and checkpoint, two tests and a build experiment. Two new files hold the original input and current review. The original proposals, receipt records, routing, catalog and saved outputs stay intact. The candidate adds a historical option to the replay. The normal command continues to read today's README.

Run `python3 -B experiments/alignment/opening_candidate.py` with local Git history to repeat the comparison without applying the patch to the checkout. In the [earlier reader trial](23-readers.md) only the reader with the draft recognized workflow choice on the first pass. Both readers had prior context. Two readings cannot establish a general benefit. Time savings and reader understanding remain open.

## Decision boundary

The proposed decision covers the local candidate only. Before applying it, recheck the current sources and any intervening changes. Stop if the meaning or scope has changed. A yes would leave publication, the two catalog edits and the study decision separate. Deferring keeps the live files as they are. No decision is inferred from preparing or checking this patch.
