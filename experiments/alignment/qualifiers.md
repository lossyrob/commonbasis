# Which words can a handoff afford to lose?

**“Both found the first blocker 19 days before it was confirmed.”** A team might take this as evidence that reviewers can discover a blocker early. Add six words from the report, **“after an audit already described it,”** and the result supports a different use. The reviewers could carry an existing warning into a release decision. Independent discovery remains unproven.

I tried shortening four corrected accounts from Discussion #1. The four short extracts used 36 words. Restoring the distinctions below took another 72, for **108 words across all four**, compared with 434 words in the selected source paragraphs. These are reading lengths for one set of cuts. They tell us neither how quickly someone understood the account nor the shortest possible wording.

## What I tested

For each decision I kept the report ID, subject and question fixed and asked whether two different histories could fit the short text but call for different next steps. I restored a passage from the [record before Crank 11](https://github.com/lossyrob/simplex/blob/07069b6664a6ab7044eaf3627504fa970919cf2c/feedback/discussion-1.md), then removed that detail while retaining the others. The alternatives below are counterexamples I constructed. Only the corrected accounts describe what was reported.

| Short extract | What fits the extract | What changes when the missing detail returns | Extra words |
|---|---|---|---:|
| w023 · Both found the first blocker 19 days before it was confirmed. | Independent discovery or following an existing warning | The audit had already named it. Test discovery against evidence from before that audit | 6 |
| w027 · One receiver worked from the follow-up and reported the gap. | The kickoffs were lost or arrived late | Both originals arrived after the first turns. Investigate delivery order | 8 |
| w027 · Same extract | The silent receiver missed the gap or noticed without reporting | Both noticed. A missing report cannot establish a detection failure | 5 |
| w029 · The delayed original arrived after completion. | Most work could have followed the resend or an earlier copy | The second receiver used recovered history for most work. Check what was already done when the resend arrived | 8 |
| w029 · Same extract | The resend could repeat or narrow earlier instructions | It excluded an edit for the remaining work. Preserve the restriction for that receiver | 11 |
| w029 · Same extract | The classification rule could be part of the resend or arrive later | A separate correction added it. Keep the two changes in order when reconstructing the work | 7 |
| w030 · Reaching all the passages was insufficient in this pair. | A hit with fewer passages could disprove necessity, or no hit could leave it untested | There were no hits. Leave necessity untested. The short statement alone never justified requiring a full read | 6 |
| w030 · Same extract | The apparent improvement on the second gap could survive or disappear when all outputs count | An earlier side file already earned partial credit. Withdraw the apparent improvement when comparing like outputs | 21 |

The extracts left the listed distinctions open. They did not force anyone to make a wrong decision. In particular, a silent handoff grants no permission to edit. The reported restriction concerned one receiver. The [other receiver's resend](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20379596) permitted a limited edit to the same file.

### A harmless omission with a boundary

Cutting “within about 25 seconds” from “Both receivers noticed the gap within about 25 seconds” saves four words. The answer to **did both notice?** stays the same. The answer to **how quickly?** disappears. Restoring that phrase would supply a reported estimate, insufficient by itself to certify a strict deadline. Likewise the exact 19-day lead in w023 can go if the only question is attribution. It matters for measuring lead time.

## Where shortening was actually responsible

- **w023.** The [draft credited discovery](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20380068). The work side caught the missing qualification before posting. The [release replay](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20378454) and our [assessment](../../docs/iterations/06-release-reviews.md) preserve it.
- **w027.** The [earlier account](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20376565) was wrong about the ordering. The [correction](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20379406) says our relay preserved the qualifiers it received. Checking both receivers' logs changed the diagnosis. Copying the earlier message in full would have carried the error forward. The [original simulation](handoff.md#what-happened-in-the-reported-incident) still describes its own cases.
- **w029.** The [second receiver's sequence](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20379753) had been compressed despite the log already being available. The [recovery test](recovery.md#what-we-learned-from-the-work-side) records its narrower coverage. The [reuse simulation](reuse.md#when-permission-changes-during-work) separately exercises a restriction followed by a correction.
- **w030.** The [correction](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20380087) withdrew an inference about necessity and clarified the comparison across outputs. The [score assessment](../../docs/iterations/06-release-reviews.md#would-a-different-scoring-choice-change-the-advice) keeps those questions separate. Scores remain provisional.

## What I would try

At the point of summarizing, ask **“What else could have happened that would fit this sentence and change our next action?”** If the source rules it out, carry forward that detail with the link. If the source leaves it open, keep the uncertainty and identify the record that could settle it. Apply this to a consequential decision, with no extra report from the contributing session.

I selected both the cuts and the questions after reading the corrections. This shows what information the examples require. It cannot measure whether a fresh reader will use the information or whether the question helps on unseen work. Revisit if a receiver acts differently with the longer account, an underlying record changes or the cost of selecting a passage exceeds rereading it. No reporting rule changed.

### Check the word counts

Run `python3 -B experiments/alignment/qualifiers.py` in a checkout with Git history. The [script](qualifiers.py) verifies the extracts against the pinned paragraphs, strips Markdown link destinations and emphasis, then counts whitespace-separated words. The restored handoffs total 17, 23, 32 and 36 words respectively. Report IDs, shared context and links are excluded from both handoff lengths. The paragraph lengths include background and adjacent findings. They are a reference for reading effort, not an estimate of time saved.
