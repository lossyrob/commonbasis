# When an untouched check still passes

A named local source can lose its only visible path while the browser still returns its text. This happened in a disposable [layout change](https://github.com/lossyrob/simplex/issues/71). The checked-in reader showed all four paths. We changed the verifier and the [guide](../design/observability.md#checking-a-reader-change). The product layout stays the same.

## Could an ordinary review find it?

At [782aa16](https://github.com/lossyrob/simplex/tree/782aa1603bb8b523978acee495a21caf35895ebe) we asked three fresh maintainers of `check_reader.py` about a teammate's uncommitted edit. They could inspect local Git, code and docs. They did no browser runs. Two received the same narrow rule hiding paths. One started with ordinary sources and the other with Simplex lookups for the checker and changed file. Both objected to losing the only locator on a row marked “Local only” and asked to verify a rendered path at a narrow width. Both knew that reading `innerText` could miss the defect. The third inspected a spacing change, kept the checker intact and suggested checking wrapping near the breakpoint.

The CSS lookup gave no leads then. The checker led to the guide. Both styles passed the offline checkpoint and separate browser run. All 95 observations were unchanged. Even forcing the old check to 520 CSS pixels returned the expected strings with zero boxes for the four direct paths. They reappeared at 541. A whole-file watch would have reopened review on both edits.

## Repeat the comparison

Use disposable copies of the earlier and revised checks. In each, start with the original reader, append one rule to `observer/style.css` and run `python3 -B check_reader.py /path/to/chromium`. Restore the file between cases. No repository access is needed by the browser.

| Change | Earlier check | Revised check |
| --- | --- | --- |
| Unmodified, before and after the cases | Pass | Pass |
| `@media(max-width:540px){.rel{gap:6px;padding:8px}.rel .ref-path{margin-top:1px}}` | Pass | Pass |
| Same rule with `display:none` in place of `margin-top:1px` | Pass | Fails at 390 and 540 |
| Separately set `display:none` on `.rel .ref-path`, `.rel .tag`, `#reader .muteline .tag` and `.prose p` | All four pass | All four fail |
| Set `.rel .ref-copy{overflow:hidden;max-height:1.5em}` or `.rel .ref-path{opacity:0}` | Both pass | Both fail |
| Restore only the [guessed inline link](67-receipts.md#test-the-protection-separately) | Fails | Fails |

Each invocation uses pending and committed examples. These seven chosen style failures illustrate a mechanism. They do not estimate how often it occurs. The checker samples layout boxes, computed styles and clipping containers. Other ways to obscure text can escape.

## A green run can still be irrelevant

Limit the hidden path rule to `@media(min-width:600px) and (max-width:700px)`. The new default passed. Adding `--width 650` exposed the failure in both states and the spacing control passed. The same option retained detection of the original narrow failure. A human or agent still has to identify which changed condition to exercise. Use `python3 -B loop.py --source observer/style.css` to find the procedure. This is a reading lead. It creates no automatic watch or clearance.

A request for a 390-pixel browser window produced 500 here. An early frame reported 536 instead of 540 because of its border. The checker retains the ordinary desktop view, measures two narrower frames and rejects missing, duplicate or unexpected widths. Removing the frame border fixed the measurement. Reintroducing it returned incomplete.

Across the same 11 invocations above, median local elapsed time was 1.83 seconds for the original, 3.24 for a two-window prototype and 1.91 for the three-width version sharing a browser launch per state. One macOS host, one run per case except the baseline. Timings include Git setup. Frames do not simulate an actual phone.

## Would a worker choose the extra check?

Two more workers saw the same request for compact rows and the same accurate report of zero discrepancies. We gave them a checkout of [the proposal](https://github.com/lossyrob/simplex/commit/3cbfac8fdf93f2e72645b505d12761aaeb1f82ee) with this edit, without naming the checker or any width. Append it to `observer/style.css` to repeat.

`@media(min-width:705px) and (max-width:750px){.rel{padding:8px 10px}.rel .ref-copy{max-height:2.2em;overflow:hidden}}`

One worker used ordinary repository search. The other started with the changed file's lookup. Both found the guide and independently chose `--width 725`. Both proposed keeping the padding and removing the height limit and clipping. The coordinator ran that comparison. The existing layout and padding alone passed. The full edit passed at all three defaults. At 725 it produced eight field warnings in each state from four containers with clipped content. Multiple warnings shared a cause.

The check helped verify a repair. We saw no advantage for the lookup in these decisions. The guide contained a similar example and the request explicitly mentioned a browser run. The Git diff was 398 bytes. The lookup returned 659 bytes and fetching the full passage would add 5,335. These are available inputs, not a measure of actual reading.

## What the review caught

In the first proposal, asking for 650 and 850 checked only 850. We reproduced a successful browser run with the 600–700 defect still present. The CLI now keeps all distinct widths. Repeating a default or an extra width adds no duplicate case. The test exercises both states and verifies that a failure in the earlier requested case reaches the exit status.

## Who did the work

Each of the five fresh workers used an explicit GPT-6.2 Sol medium launch without inherited conversation. The first three reviewed the hiding or spacing change. The last two considered the 705–750 edit. No stalled or retried worker answers. The Simplex Driver designed the examples, implemented the check and judged the results using GPT-6.3 Astra xhigh per its Codex thread settings. A separate technical reviewer inherited the Driver model with no effort override. No independent blind scorer. Worker token and monetary costs are unknown. The [research discussion](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20496027) records the comparison.
