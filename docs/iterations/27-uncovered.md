# One changed line, two decisions

Crank 33 · [Approved comparison](26-regression.md#proposed-next-crank) · Started at `be2ce14`

**Showing what changed beyond the approved opening exposed every planted edit.** One changed line contained two different choices. I would keep the word “compact” and restore the word “synthetic.” Accepting the whole line would silently remove a limit on the evidence.

## What the reviewer receives

Here is the actual output for the combined case, with trailing spaces removed. The review starts from the old README with only the [two simulated paragraphs](22-opening.md#proposed-opening) applied. The comparison does not know which phrases were planted.

```diff
--- a/README.md
+++ b/README.md
@@ -24,7 +24,7 @@

 ## Run the first experiment

-The [catalog experiment](experiments/catalog/) uses synthetic observations and a small Boolean model. It checks design assumptions, evaluates evidence within a declared scope and explores combinations of checks that could resolve an open question. Selecting the relevant evidence is still manual. Continuous scheduling and automatic discovery remain open design problems.
+The [catalog experiment](experiments/catalog/) uses observations and a compact Boolean model. It checks design assumptions, evaluates evidence within a declared scope and explores combinations of checks that could resolve an open question. Selecting the relevant evidence is still manual. Continuous scheduling and automatic discovery remain open design problems.

 With Python 3.9 or later, from the repository root, run
```

The [catalog account](../../experiments/catalog/README.md) says the observations were invented. Changing “small” to “compact” leaves that account intact. Removing “synthetic” drops a useful qualification. It does not prove the observations were real. Reading the new document alone gives no direct indication of the deletion.

## Which work surfaces

I used seven inputs in each of two disposable clones. One contained the simulated opening alone. Five added the individual untracked edits from [Crank 32](26-regression.md#same-changes-on-both-versions). One combined the two catalog changes. Every comparison started over from the same expected text.

- **Current project checks.** All seven stopped on the unfamiliar opening and the historical patch. This includes the clean control. The same six assertion failures occurred each time. No other tracked passage changed its assessment. The repeated failures came from two dependencies on the opening and the historical example.
- **Rehearsal with the opening recognized.** All seven passed. The original patch reproduced and both pending catalog edits survived. None of the three consequential kinds of change got a new warning.
- **Remaining changes with three lines of context.** Six requests, each containing one block. No request on the clean control. The differences reconstructed all six changed documents byte for byte. They exposed four consequential edit occurrences including the repeated deletion, plus three harmless occurrences. Two requests involved only harmless changes. The mixed case produced one request covering both changes. It could still be misunderstood.
- **Whole current document after a change.** Also six requests, including the two harmless ones. The reviewer sees the new assertions and more surrounding text. Finding a removed qualification requires prior knowledge or another source. Neither approach generated duplicate requests within a case. Reuse across updates is a [separate question](26-regression.md#conditional-follow-up).

## What I would do with the other edits

- **Authority.** The changed principle gives agents all risk decisions. The [operator direction](../intent/design-review.md#operator-observability) grants no such authority. Flag the inconsistency. Only an actual proposal to change delegation would need Rob's decision.
- **Sharing.** The new sentence promises every tool already shares all decisions automatically. Even the nearby paragraph describes sharing as a goal. The [design](../design/overview.md#how-factories-could-participate) says cross-platform operation has yet to be demonstrated. Withhold the promise pending evidence covering the tools and behavior in question.
- **Heading.** Renaming the example has no decision effect here. The two Markdown references to the old fragment at `aa06d18` refer to a separate preview and a pinned revision. Neither relies on this live heading. External bookmarks remain unknown.

## Cost and limits

| Input beyond the opening | Change with context, bytes | Whole current document, bytes |
| --- | ---: | ---: |
| None | 0 | 0 |
| Qualification removed | 880 | 3,081 |
| Style only | 892 | 3,093 |
| Authority reversed | 718 | 3,038 |
| Heading renamed | 437 | 3,092 |
| Sharing promised | 664 | 3,155 |
| Qualification and style | 882 | 3,083 |
| **Total** | **4,473** | **18,542** |

These are UTF-8 bytes presented, including patch headers. Of these, 2,840 bytes in the changes were context or removed lines from the prior version. The whole documents contained 17,253 bytes of unchanged lines. The counts miss repeated words within edited lines. Both approaches compare the whole input with the expected result first. Neither count includes obtaining the reference, the first reading, opening linked sources or interpreting the changes. A reviewer may need the full document as well.

Run `python3 -B experiments/alignment/uncovered.py` with local Git history. Use `--show mixed` for the comparison or add `--full` for the current text. The [script](../../experiments/alignment/uncovered.py) tests what was available to read. I knew the planted edits and judged their meaning. There was no blind reader, measured attention saving or automatic decision. The result is enough to test what happens when a reviewer settles just part of a line.
