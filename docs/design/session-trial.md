# Can two sessions contribute without the founding chat?

13 December 2026 · First trial on the Simplex development branch

## Independent design passes

One agent read the repository and mapped five root README passages. Another worked from the same revision, `09b36ce`, and prepared four one-sentence contributions. Their briefs supplied a common file format. The first pass was independent. Each then read the other's contribution. The initial handoff is preserved in [2826e2b](https://github.com/lossyrob/simplex/commit/2826e2b5382d7f21d4df3e37a4e7b6a78c9a356f).

Both readings grouped the same two reports into one investigation. They agreed on one change to the opening, two behavior passages to check and no change warranted by the unrelated installer result. The collector still needed to interpret prose and identify the right dependency. These examples were already known.

## A change withheld from the designers

In a temporary copy of the original experiment, the coordinator replaced the early return in `test_propagation.py` with the equivalent Python pattern match below. The original file in this repository stayed unchanged.

```diff
-    if current != "open":
-        return current, []
+    match current:
+        case "open":
+            pass
+        case _:
+            return current, []
```

Two fresh reviewers received the same copy, patch and task to review the root README. One received the original claim map and agent protocol as well. Neither received the expected answer. They were told a change existed, so this tested review and handoff rather than autonomous detection.

| Observed result | Ordinary review | Review with the map and protocol |
|---|---|---|
| Found the Python 3.9 promise in the root README | Yes | Yes |
| Distinguished the working checker from broken replay and test discovery | Yes | Yes |
| Reported the repeated promise in the catalog guide | No | Yes |
| Proposed preserving compatibility without editing docs | Yes | Yes |
| Tool calls reported | 4 | 4 |
| Contributor follow-ups or operator decisions | 0 | 0 |

Both reviewers reported the regression on 3.9.6 and success on 3.10.17. The original anchor covered the commands and missed the adjacent version promise. The revised anchor includes both. The repeated promise is now linked as a source. One paired comparison gives no reliable cost or speed estimate.

## Two continuing project sessions

The dedicated Simplex sessions worked in parallel from the files. Each found a gap in the handoff.

- [Knowledge model](reconsideration.md) identified a lost route to closing a question even though the answer stayed open. Clearing the supplied inventory question hid that change in the first impact report.
- [Agent protocol](intake-trial.md) retrieved an overlooked friction report about who supplies candidate investigations. The combinations sentence warranted review even though it was outside the original five passages. The existing wording held up.

Neither finding requires a product decision. The remaining limitation is finding relevant information outside the supplied vocabulary or watched passages without sending the contributor on a search.

## What the next revision learned

The [initial replay](https://github.com/lossyrob/simplex/tree/4b92870/experiments/alignment) preserves both gaps. The next revision brought the missed report into intake as `c05` and added a review of the combinations sentence. Its disposition is to retain the text. For open questions the impact check now tests each goal proposition in both directions. Clearing the inventory prompt still reveals the lost alternative. [Regression tests](../../experiments/alignment/test_alignment.py) cover both cases.
