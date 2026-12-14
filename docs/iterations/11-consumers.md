# When a source changes, who needs to act?

14 December 2026 · Crank 17 · [Original commitment](09-commitment.md) · [Why follow the other links?](10-readers.md#proposed-next-crank)

**Keep ordinary filename search.** It found the same 14 links as the experimental scanner. The useful extra step was asking what each passage uses the source for. Group repairs that share one cause. Keep the reasons for relying on a source separate.

The [account](../../experiments/catalog/03-bootstrap.md) says a checker kept reporting success after someone recorded evidence against its conclusion. The checker only used the new information when someone added it to the question. We cite that account in several places. We tried three changes to it in temporary copies. The real account is intact.

| Change | What broke | What I would do |
|---|---|---|
| The file disappears | 13 links across 12 pages. One link to a fixed Git revision still resolves locally. | Restore one verified copy and recheck all 14 destinations. |
| The author withdraws the observation | All 14 links still work. Four passages use the observation to support a conclusion or recommendation. | Check those four uses before relying on them again. Leave dated records intact. |
| Someone renames an unused heading | No broken destination and no change to the observation. | No further work. |

## What a link misses

The [agent handoff](../design/agent-protocol.md#pick-up-the-work) points to instructions for reproducing the result. Its sentence says the run **confirmed** a report. If the observation is withdrawn, I would seek new support or qualify that sentence before reusing the handoff. This is work outside the two planned draft statements.

The [saved reader answer](../../experiments/alignment/reader-answers.md#with-the-plan) points directly to the finding. It records what the reader said. Preserve the answer, even if a future recommendation would differ.

| If the observation is withdrawn | My reading of the 14 uses |
|---|---|
| Reassess before reuse (4) | The handoff, the [design rationale](../intent/README.md#decisions-explorations-and-proposals), the [basis for the draft](09-commitment.md#from-intent-to-a-plan) and the [draft's historical sentence](../../experiments/alignment/selection.md). The last two may share one investigation. |
| Preserve as records (3) | The [old receipt](03-local-loop.md#what-each-source-can-establish), a [recorded reproduction](../../experiments/alignment/passages.md#method) and the saved reader answer. Reassess any new conclusion drawn from them. |
| Keep as directions or questions (7) | The [README question](https://github.com/lossyrob/simplex/blob/38826ce72a8e1cfdae467fba93cc18684e19463b/README.md#L13), [review index](../../REVIEW.md), [replay instructions](../design/knowledge-model.md), [proposed handoff test](../intent/README.md#first-readme-review), [first trial](../intent/first-trial.md), [target discussion](../../experiments/alignment/targets.md) and [catalog guide](../../experiments/catalog/README.md). |

The design rationale and the proposed handoff test are in the **same file**. One uses the result to explain a problem. The other asks a question we can still test. Counting documents would hide that distinction. If the rationale is merely illustrative, the handoff still gives a concrete reason to look beyond the cited section.

## What the shortcuts cost

I classified the original filename search before running the scanner. This is one person's interpretation of a known case. The scanner gets the changed path and the kind of change. It finds links itself. It cannot decide whether the prose needs stronger support.

- **Search.** The full repository path found 10 of 14 links. Four used shorter relative paths. The filename found all 14 on 13 pages, returning 5,577 UTF-8 bytes per search including paths and line numbers. Scanning resolved links added zero candidates.
- **Read only links to the withdrawn section.** This returned four lines (1,855 bytes). It missed the handoff and the design rationale. It would needlessly hold the reproduction record and the reader answer if applied as a rule. Holding every reference would add ten needless holds relative to my reading.
- **Resolve destinations and keep all contexts for a withdrawal.** This omitted zero marked uses and imposed zero automatic holds. It passed along the same 5,577 bytes for judgment on withdrawal. No passage text was needed to group the missing links or clear the unused heading. An ordinary investigator could also reuse one search across all three changes. These are sizes of matching lines, excluding setup, other reading, output summaries and computation. No time saving was established.
- **Repeat the notice.** Each second run produced zero new repair keys or review locations when compared with its first run. One repair per broken link would repeat the same restoration 12 times. No durable scheduling or repeat suppression was tested.

I recovered the file from the Git revision in the existing citation, `09b36ce`. It matched the starting bytes and every destination resolved again. I checked local Git objects only. Restoring text cannot settle a withdrawal, as the [earlier trial](09-commitment.md) showed.

## Reproduce the comparison

Run from a checkout containing the Crank 16 pause at `fce9214` and the cited history. The script archives the original tree and reuses the existing changes in three disposable copies. It compares the returned lines with Git search and labels the investigator's judgments separately.

```sh
python3 -B experiments/alignment/consumers/run.py --show
git grep -nF '03-bootstrap.md' fce9214 -- '*.md'
git grep -nF '03-bootstrap.md' fce9214 -- ':!*.md'
```

The plan and scoring key are in `experiments/alignment/consumers/plan.md` and `review.json`. The comparison covers simple inline Markdown links, plain headings and one pinned line range in this snapshot. It cannot estimate recall for other link formats, references without a link or a future change. There were 13 additional matching lines across nine files outside Markdown, including claim records, code, a proposed patch and reading logs. A filename hit alone cannot establish another obligation.

## Proposed next crank

**Can we find a claim that has no link beside it?** The [README assertion about the checker](https://github.com/lossyrob/simplex/blob/38826ce72a8e1cfdae467fba93cc18684e19463b/README.md#L11) is two lines above the question that links to the account. The existing `experiments/alignment/claims.json` connects the source to several statements. It may already supply the context missing from search.

In a disposable copy, follow the same withdrawal through the existing claim records to the current README and pending wording. Compare the resulting actions with ordinary search in context. Check which statements have independent support and which depend on the withdrawn observation. Count misses, duplicate requests, unnecessary holds and reading. Keep past outputs intact. Stop with a recommendation on whether the records earned their upkeep. Leave the real README, checker and work-side process unchanged.
