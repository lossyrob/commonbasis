# What changed since my last visit?

You saved a project view when you relied on a decision. Now you have the same file or issue but no decision ID. A fresh search can miss the decision if a later summary dropped its citation. On the [verified project](cli.md), check [activity status](activity.md) before searching. Then use the exact recorded path or URL and the full view pin you saved.

```sh
commonbasis revisit --source tests/operations.py --since SAVED_PIN
commonbasis revisit --source tests/operations.py --since SAVED_PIN --at END_PIN --after NEXT_AFTER
```

Use the first response's `pin` as the inclusive end for every page and follow-up. Repeat the original source and `since` with each `next_after` until it is null. An offset alone cannot recover the query. Each page holds up to 25 facts by default, adjustable with `--limit` from 1 to 50. A revision pin omits arrivals and cannot substitute for either view. With no saved view, start with [discovery](discovery.md).

## Which work needs attention?

In the [cancellation rehearsal](../tests/revisit.py), use the third and fourth pins from `python3 -B tests/revisit.py ABSOLUTE_BINARY NEW_HOME`. This creates a disposable local project. Use that home as `SIMPLEX_HOME`, the local backend and the printed project ID. The first two pins show a separate owner answer while the plan itself stayed the same.

| From revision 8, event 14 through revision 12, event 20 | What to inspect |
| --- | --- |
| The owner decision `choice` cited the file at revision 8. Revision 9 dropped it. | Event 19 questions the original scope. Trace both `choice` and `repair` because they selected the same input. A judgment on one may leave the other open. |
| The repair depended on revision 5 of `check`. Its latest summary drops the link. | Event 20 corrects an earlier input to `check`. Verify whether the repair still relies on it. |
| The log still mentions revision 1. | Keep the historical reference unless its own use is affected. |
| The launcher plan shares the file and lacks a recorded dependency. | Read the plan. It may rely on the result even though no link says so. |

```sh
commonbasis trace --plan --at END_PIN -- choice
commonbasis trace --plan --at END_PIN -- repair
commonbasis reports RECEIPT --at END_PIN
```

Compare the current plan, earlier selections, cited checks and open challenges. For a proposed or accepted handoff, follow [workstream history](workstreams.md) separately. For the exact sequence, including intervening reviews and short-lived objections, page through `changes --after SAVED_PIN --at END_PIN`.

## Before skipping a check

The last page can still leave a prerequisite's proof outside the result. For each relevant `depends_on` target, use **ordinary trace** to look for incoming checks and their challenges at the same pin. A plan trace focuses on earlier choices and outgoing links. If you find a withdrawal, follow its receipt to [the retained evidence](cli.md). Check earlier inputs when the current review only summarizes a run.

```sh
commonbasis trace --at END_PIN -- TARGET
commonbasis trace --withdrawal WITHDRAWAL_RECEIPT --at END_PIN
commonbasis evidence INPUT_RECEIPT --at END_PIN
```

In the [rollback cases](../tests/withdrawal.py) a return from `release` shows the same five facts in two projects. Both plans depend on `rollback`. Tracing that target reveals a withdrawn proof. In one project a separate shipping run used the required reader. In the other, the apparent second pass copied the same disqualified run. Only the second case still needs the cross-version check on this evidence. The same-build cache report has its own input and merely mentions rollback.

## Read the evidence

- **Objection** rows compare open challenges, corrections and withdrawals on each claim at the two endpoints using the plan reader's excerpt rules. Open objections come first, including older ones. An objection received and evaluated between visits may appear only as a report.
- **Report** rows include new arrivals, earlier reports selected during the interval and reports without a whole selection in the included threads. Check the parent, part and withdrawal. `selections` counts input selections. `selected_by`, `last_selection`, `selection_part` and `disposition` describe only the last one. Read the receipt for the other evaluations. Selection alone cannot settle reliance.
- **Claim** rows compare `before` and `revision`. `updates` counts reviews after the start. `anchor_at_start` and `anchor` each show one route through the most recent matching review available at that view. Compare its revision with the claim revision. A citation names the source directly. A thread can match through another receipt or a later suggestion. With `suggested_citation`, the review cited the locator of `original_receipt`. Follow that receipt and the suggestion in `source_receipt` separately. The review may have selected neither. Check `source_event` and `withdrawn`. A withdrawn route remains useful for history. A null anchor can mean a linked neighbor.
- **Link** rows cover one step in either direction from a matched claim, including the version in force at the start and versions published since. Compare `at_start` and `at_end` for the referring version, `cited` and `target_current` for its target, and read the reason. A newer target alone cannot invalidate a plan.

The read scans project history through the end on each page and retains review history and receipt metadata in memory. It follows exact evidence citations, exact source threads, suggestions and threads selected by included claims. It does not recursively expand dependencies or infer relationships from similar wording. Excerpts stop at 160 characters. `matched` describes historical source coverage. A miss can reflect a missing route. Silence, unchanged work or an empty tail cannot clear a check. Verify the governing evidence and ask the owner where the answer matters.
