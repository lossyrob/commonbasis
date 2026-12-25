# Inspecting CommonBasis

[Endorsed direction](../intent/design-review.md#operator-observability) · [Current proposal](../../NEXT.md) · [Operating record](../iterations/03-local-loop.md)

As the computer takes on more work, the operator needs to see what changed, trace why and challenge the account. An operator should also be free to follow a question that no agent ranked highly. This applies to the project and to the process that changes it.

## Reading the project

Run `python3 -B observe.py` from a checkout of the development branch. Open `simplex.html` in a browser and bookmark it. On Windows use `py -3 -B observe.py`. After a refresh, reload the page. No server, package installation or network access is needed to build or read it. External links open primary sources on GitHub when selected.

- **Overview.** Open a commitment to see what the current assessment rests on, what would reopen it and which work relates to it. Suggested work is advisory. Existing waits keep their own conditions.
- **Explore.** Press / to search. Read a finding, open its connected work, inspect the finish condition and follow prerequisites, consequences or a source in context. Browse the original intent, design proposals, experiment records and criticisms directly.
- **History.** Compare Crank 37 with the current plan. Open the saved report to recover the exact wording. Links inside the view point to current sources.

The operator can bring a source, task ID or a disagreement back to the coordinating conversation. The view has no authority to change a decision, post feedback or start work.

## Returning after time away

The [first operator review](../intent/design-review.md#attention-after-time-away) exposed a cost. Even reaching the right recommendation left the operator reconstructing the project before learning whether a decision was needed.

Start with the problem, a familiar example and the consequence of doing nothing. Only request a judgment if a named action would change depending on the answer. Have the agent first test what it can, give its recommendation and alternative, and explain the value or risk only the operator can weigh. If the evidence sits elsewhere, take the specific disputed case to the operator there. Leave access to deeper sources independent of urgency.

The view distinguishes **Decision needed**, **Can wait** and **For information**. Waiting describes a task. Urgency describes a choice. The README change can wait without blocking other research. Provisional scores describe the state of evidence. Displaying them leaves the validity judgment open. Neither case is permission to act.

### What reaches the operator

During review of [#10](https://github.com/lossyrob/simplex/pull/10), a local copy of the release study question changed from `later` to `now`. The saved handoff stayed identical. The private overview displayed deferred questions alongside current work and repeated urgent items in a second panel. The real study remained deferred.

Now both views use the same list of unresolved requests explicitly marked `now`. A decision appears once with what waits for it. Affected options are withheld during incoming README review or while the linked commitment needs evidence checked. A decision returning to `later` keeps its wait and leaves the urgent list. A recorded result retires the request. Other suggested work remains visible, subject to its own checks. A quiet list says only what the recorded briefs request.

Reserve a suggested step for work a participant can investigate now. Use the existing reconsideration condition for a future event. Test a handoff by asking what can proceed, what would change with an answer and what can safely wait.

The [discussion retrospective](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20411962) separated a constraint on a revision from a decision due from a person. In our [trial](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20412009), the reviewer checked a fixed proposal while the coordinator tested the question above. The [verified merge](https://github.com/lossyrob/simplex/commit/01f1143231cace2eaa5a7bab094388a8aad0b103) establishes follow-through. A review verdict alone would leave it open. In the separate reader comparison, one missing check weakened support for a claim without changing the next action. Preserve the check for decisions that need it.

## Starting from a source

From the repository root, give `--source` a recorded path, heading or URL. Use `py -3` or `python` in place of `python3` on Windows.

```sh
python3 -B loop.py --source https://github.com/lossyrob/commonbasis/issues/2
python3 -B loop.py --source https://github.com/lossyrob/commonbasis/issues/6
python3 -B loop.py --source "https://github.com/lossyrob/commonbasis/issues/6#issuecomment-7723222524"
python3 -B loop.py --source "docs/design/omissions.md#how-this-would-change-the-next-step"
python3 -B loop.py --source check_reader.py
python3 -B loop.py --source https://example.org/unrelated
```

The Windows thread finds the archive repair by its comment link. The native verification and cadence investigation follow the repair through `after`. All three have recorded results. The study passage leads to the open `pilot` decision and its wait, even though the task starts at the cost estimate. The unrelated URL should return no matches. A successful lookup exits zero even with no matches.

Both the handoff issue and its comment lead to the [earlier handoff](../iterations/32-issue-handoff.md#what-reached-the-next-reader) under `mentions`. Read the local `passage` and look for the link labelled “handoff result”. A `status` of `changed` means at least one reviewed observation for that passage used different text. Use `--facts` to check which observations differ. It says nothing about the current state of GitHub. A mention alone adds no goals, tasks or requests for a decision.

Read `outstanding` first. Check any `recheck` reasons, questions and waits. With a brief, `attention` distinguishes a decision due now, one for later and information only. An informational note carries its `revisit` condition. An unclassified task has no attention field. In `recorded`, follow the evidence link to see what was actually checked. Each task appears once. Its `via` entries explain how to trace it back.

- `source` and `evidence` are task links. A `decision` uses a section checked for the current brief.
- `goal` points into `goals`, where a matching observation supports the intent or basis of a commitment. A goal can have no linked tasks.
- `after` points to a prerequisite in the results. Follow these IDs through intermediate results. An ordering constraint alone cannot show that a later conclusion depends on the change.

Matching uses the recorded spelling, including case. A whole file or thread includes its fragments. Asking about a fragment finds the exact reference and citations of the whole resource. The `match` field distinguishes `exact`, `fragment` and `whole`. For unique local Markdown headings, it also identifies a cited `parent` or `child` using the same boundaries as the evidence check. A missing or duplicate heading can prevent that inference.

For files and HTTPS URLs the lookup also scans the current local Markdown passages selected in project observations and task sources or results. It lists simple inline links once per passage and destination, with fragment links first. `unversioned` means the task references text without a separate reviewed digest at that address. Check `unread_passages` for missing or ambiguous sources. The scan can pick up example links and miss other Markdown forms, plain URLs, aliases and untracked passages.

For instance, `check_reader.py` leads back to [the browser procedure](#checking-a-reader-change). Relative links resolve from the citing file, including `../` and same-file fragments. Use the repository path in your query. The scan compares names without opening the destination or inferring parent and child headings from a mention. It skips absolute paths and relative paths with query strings and does no URL decoding. Check open PRs and issues separately before acting. A local result cannot tell you who else is working on the file.

The command recomputes local observations and README intake like [the task lookup](#reading-one-task). It never fetches the supplied link or updates records. Missing links can hide work, and a result cannot establish that evidence still applies. Use `python3 -B loop.py --task ID` for the full question and prerequisites. Check current authority separately.

If you need the reason behind a file, add `--with-observations`. For example, try the local intake helper.

```sh
python3 -B loop.py --source experiments/factory/ongoing/intake.py --with-observations
```

Start with the matching goal's `intent` and the observation IDs under `via`. Look up the corresponding sources and recorded interpretations in `observations`. Each goal shows its condition when available. Its `probes` include only questions that use a matched observation or the matched intent. Read the cited evidence before relying on an answer. The view omits the wording of changed or unavailable observations. A question marked `Recheck` can also mean the question or finding changed while the files stayed the same. Its previous verdict is withheld. Check `--probes` for the complete inputs.

These are local readings. A matching path can cover more than the intended change. A goal with no matching questions can still matter. Check the current code, tests and work outside the recorded links. The option leaves ordinary task routing and the separate list of mentions unchanged.

## Following the repository rename

[CommonBasis](https://github.com/lossyrob/commonbasis) is the same repository as `lossyrob/simplex`.
Use `lossyrob/commonbasis` for new links. The local source lookup groups both names.
Keep the original URL in saved evidence and retry requests. An exact source search
in the CLI still needs the original spelling.

At the [live switch](https://github.com/lossyrob/commonbasis/issues/140#issuecomment-8019181059), GitHub returned
repository ID `1494648617` and the same [main commit](https://github.com/lossyrob/commonbasis/commit/cacf18a747215e5adc21ab80df4a34614fef6145).
The watcher saw one name change across 953 records. All 83 Discussion #1 entries
matched the reviewed versions. The PR verifier recovered [#144](https://github.com/lossyrob/commonbasis/pull/144)
at its new address.

Run `python3 -B loop.py --discussion` to check for later edits, missing posts or an
unexpected repository identity. In the earlier rehearsal, a simulated edit to a nested
reply appeared once with its parent. The [regression test](../../test_loop.py)
uses a smaller offline example.

## Reading an incoming post

`python3 -B loop.py --discussion` lists changes on Discussion #1. For a new or edited reply it includes the parent, even if that comment stayed the same. A missing post still needs investigation. The check cannot recover a parent for a disappeared reply from the stored timestamps alone.

If an authorized GitHub reading is already in hand, pipe one JSON object into `python3 -B loop.py --incoming`. For example, this shortened [reply](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20431754) points to a different thread.

```sh
printf '%s' '{"url":"https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20431754","replyTo":{"url":"https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20428673"},"body":"[Example](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20431561)"}' | python3 -B loop.py --incoming
```

The command takes GitHub's `url`, `body` and optional `replyTo { url }` fields. It reads the checkout without fetching or saving posts. It cannot verify their version or relationship. Keep the original for review. Missing parent information leaves the relationship unknown.

Each URL appears once with its roles. Look for `exact_mentions` and check their status. `other_mentions` counts broader thread or fragment matches available through `--source`. The task and goal results retain that wider search, including waits. Check `unread_passages` before assuming coverage. A parent can lead to the same generic passage for many replies.

This recognizes literal issue, PR and discussion URLs under either repository name, with optional issue or discussion comment fragments, in simple links or ordinary whitespace-delimited text. Redirects, query strings, relative paths and review comments can be missed. Examples can match. [Two workers](../iterations/45-intake.md) found the same correction with and without this shortcut.

For bare numbers such as `#19`, `unresolved_numbers` lists possible whole tracker URLs already cited by selected Markdown. It can be empty or ambiguous. Verify the project and resource type yourself. The lookup follows no work from a bare number.

## Comparing a proposal with main

When you know both revisions, pass the same JSON to `--incoming-between BEFORE AFTER`. Supply two locally available Git commits with project records. Prefer the exact base and reviewed head over moving branch names. This shortened example uses the [earlier proposal](../iterations/48-pending.md) before review.

```sh
printf '%s' '{"url":"https://github.com/lossyrob/simplex/pull/20","body":"First implementation for #19, part of #6."}' | python3 -B loop.py --incoming-between d970d02 4e68579
```

The result gives both commit IDs. Each side uses its own recorded passages. Inspect `unread_passages` first. A matching address unreadable on the other side appears under `unread_counterpart`. A match in only one selection can reflect a new citation, a different selection or a rename. For matches in both, `changed_text` and `same_text` compare the entire selected passage with normalized line endings. Number candidates are marked `possible`.

Check `observation_edits` separately. It compares wording and attribution for observations at matching passage addresses. A null side means no observation under that ID at that address. Neither match checks the original testimony. Inspect actual files and current PR status separately. No earlier code runs, no work is scheduled and the comparison leaves the checkout unchanged.

## Reading another passage

When the cited section leaves a question open, list other direct citations in the same local Markdown file. Open just the section you need. For instance, a repair note asked for Windows testing. A later section contains the result.

```sh
python3 -B loop.py --citations "docs/iterations/03-local-loop.md#archive-repair"
python3 -B loop.py --passage "docs/iterations/03-local-loop.md#native-verification"
```

`--citations` uses the file part of the reference. It lists the passages cited by observations, task sources or task evidence, including the starting passage if recorded. The size is the normalized passage length in UTF-8 bytes, excluding JSON formatting. `--passage` requires an exact listed reference. The whole file is available only if cited as a whole. A missing or ambiguous passage has null text, digest and size. An unlisted reference fails. Neither command follows symbolic links, retrieves external pages, runs the checkpoint or changes project records.

Compare `file_sha256` across calls before combining results. A difference means recheck the list. A passage has its own `sha256` in the reading, using the same normalized line endings and heading boundaries as the project check. Each observation compares its saved digest separately. Task citations are unversioned even if another observation cites the same passage. The current file digest cannot establish which revision a writer read earlier.

To reconstruct a reading, add `--at REV` to either command. Reuse the full returned `revision` for later calls in case a branch moves. This requires local Git history with compatible project and work records. The citations, passage and observation all come from that commit. Today's reader interprets the files. It does not run the code from the commit.

```sh
python3 -B loop.py --passage docs/iterations/46-successor.md --at 7ae375e
python3 -B loop.py --passage docs/iterations/46-successor.md --at 7ae375e --with-observations
```

Try forming your own view between calls. The first result still includes citation IDs and anything the source itself says. The second adds the stored wording for each observation, even when the text it cites has changed or gone missing. Check each status before using it. Even an unchanged passage can support a [different interpretation](../iterations/50-passages.md).

Use `--source` to find affected work and `--task` to inspect a decision in the current checkout. These extra citations are reading options. They omit uncited sections and cannot establish whether work should resume. See the [two comparisons](../iterations/42-citations.md).

## Reading one task

Look up an ID beside a task in [the plan](../../NEXT.md). For example, `python3 -B loop.py --task pilot` reads the proposed study. It prints JSON, recomputes the local observations and README intake, and works without Git or a current saved plan. It skips the test suites, remote checks and comparison with a previous revision. Run the checkpoint separately when checking the project.

Start with the question, its wait and the source. Follow the linked sections and the results of immediate prerequisites. A changed source can make a recommendation unsafe to reuse while the decision can still wait. The reader marks **Check evidence** and the lookup gives the reasons under `recheck`. Both withhold affected decision options. A missing or ambiguous section calls for checking the document. Current task search excludes withdrawn options. Historical sources and the original queue can still contain them.

Only selected decisions have `checked_sources`. An unchanged section can miss a correction elsewhere. A recorded result says someone supplied evidence. It cannot establish that the evidence still applies. Check the current authority, open changes and external records independently.

## Derivation and limits

The [generator](../../observe.py) uses the same verified queue, replay intake and scheduler as the [checkpoint](../../loop.py). It checks the saved proposal and rebuilds a private, disposable snapshot. A normal checkpoint stays read-only. An explicit refresh updates both outputs. If generation fails, the previous page can still be on disk. Check its timestamp and source revision. A local edit indicator means the working tree can differ from GitHub.

The [project record](../../project.json) holds selected observations and assessments. An agent chooses the scope, writes the assessments and names possible work. The [projection](project.md) checks affected sources, exposes uncovered commitments and preserves unresolved work. A commitment can be missing entirely. A count of zero cannot establish completeness.

The reader includes Markdown in the project design, intent, iteration and experiment directories and selected feedback files. It supports common headings, tables and links. A document can contain an obsolete assessment. Follow the versioned source before relying on an excerpt. Keep the generated page private. It contains project text and is ignored by Git.

History follows changes to NEXT.md across merges, keeping the earliest saved proposal for each old turn and subsequent milestone reports. The first two turns have prose only. Later queue states use today's interpretation of the recorded fields. A shallow or squashed history limits comparisons. The discussion count describes reviewed versions. Live intake is a separate check. Agent execution traces, total cost, true time to discovery and the population of unknown obligations are not measured.

## Which sources can another reader open?

During [#11](https://github.com/lossyrob/simplex/pull/11) a clean export indexed 87 documents. The local view indexed 94. Seven extra paths had the same text as existing documents, yet the reader offered GitHub links to paths missing from the recorded revision. Checking an entire checkout for edits could not tell us which links worked.

Explore keeps local notes searchable. **Local only** means the path is absent from the recorded commit, even if staged. **Local edits** means the path exists there but Git reports a difference. The link opens the base file. The expanded plan links to the shorter saved handoff. If Git cannot establish the revision or path inventory, the reader omits inferred file links and keeps explicit external references.

For [evidence outside the document index](../iterations/67-receipts.md), the reader checks paths from observations, tasks and Markdown links against Git. Direct evidence rows identify the checkout path when a description alone would obscure it. **Local only** leaves that path available for local inspection. **Local edits · Base file** opens the recorded version without a potentially local fragment. Inside the reader an indexed document opens its local text, with a distinct link to the saved file when available. Missing metadata supplies no revision link. The view includes path status without embedding the additional files.

These checks cannot establish that a commit is published, an anchor resolves, or a recipient has access. Identical text at two paths supplies no independent corroboration. Before handing off work that depends on a local observation, check what another reader can actually recover.

**A review caught a counterexample.** The first version showed a false link for a local file named `PR #12.md`. To repeat the browser check in a disposable copy, give that file a title and a second heading. Open each result in Explore. Neither should offer a revision link. After committing the file and rebuilding the view, the links should contain `PR%20%2312.md`. Only the second link should add a section fragment.

## Checking a reader change

Which action depends on the check? [One discussion report](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20412201) described a prerequisite outliving its purpose. [Another](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20412411) described two valid checks leaving their combination unobserved. We tried both questions against [#12](https://github.com/lossyrob/simplex/pull/12).

| Next action | Evidence it needs | What may remain open |
|---|---|---|
| Identify whether a path exists at the recorded commit | The Git tree and exact path | The browser can still build a wrong link. |
| Rely on the link offered in Explore | See the label and destination together for that path, section and revision in the browser | Recipient access and remote publication require separate evidence. |
| Merge the repair | Relevant behavior, clearance on the actual proposal and base, passing checkpoint and current delegation | Confirmation on main comes after the merge. |

The [browser check](../../check_reader.py) builds pending and committed examples in temporary Git repositories and inspects destinations without following external links. Run `python3 -B check_reader.py /path/to/chromium` with a local Chrome or Chromium executable. In each state and at each width it checks twelve document headers, five sources on a commitment, the same five references inside a note, a changed alternative in the older queue and the current decision wait. Exit 0 means the sampled checks matched. Exit 1 reports discrepancies. Exit 2 means an observation was incomplete or the [decision check](../iterations/47-conditions.md) failed. A missing observation leaves the link question open. The standard checkpoint does not require a browser.

**When the [stylesheet](../../observer/style.css) changes**, ask which evidence a reader might lose. A descriptive label and “Local only” can leave someone without a path to the file. The browser can return the path text even if the element has no layout box. The check looks for hidden, transparent, clipped and horizontally displaced fields at 1,000 CSS pixels in the page and 540 and 390 pixels in frames. Each document reports its actual width.

Compare the changed rule with those widths. For a rule active from 600 to 700 pixels, try `python3 -B check_reader.py /path/to/chromium --width 650`. Repeat `--width` for additional cases. Each distinct width runs once per state alongside the usual cases. Follow the label, checkout path and destination together, including in notes. A failure can warrant a focused repair. A pass leaves other widths, occlusion, readability, copying and actual device behavior open.

**Replay on macOS with Chrome.** Two names differ only by a literal hash. Each has a document and section heading in each of three states, untracked, staged and committed. The experiment supplies the unrelated project overview. At `0bf8bf6` all twelve labels and all six ordinary destinations matched. All six hash cases failed. At `8d0b76e` and the [merge](https://github.com/lossyrob/simplex/commit/6f76f7bd6019f97d9d3808d3b05db5cf9773473c), all twelve matched. An early check of raw HTML reported two additional differences for spaces. Chrome resolved those correctly, so the check now compares browser destinations.

**Check the observation itself.** During [review of the check](https://github.com/lossyrob/simplex/pull/13), disabling four section clicks still gave twelve apparent successes. The closed dialog retained the previous header. The revised check requires a fresh header in an open dialog and compares the displayed path and heading with the request. Disabled clicks, opening the parent document and opening a different file with the same label each returned incomplete.

**Consequence.** Substituting only the earlier browser script in a copy of the merge produced the six failures while the offline checkpoint passed and the plan reported no changes. The project now tracks [the script](../../observer/app.js) alongside the generator. Repeating the substitution reopened just the continuity assessment. A harmless comment in the same file also triggered review, with zero browser discrepancies. Inspect what the change affects before repeating the browser check. The result covers these paths and headers, with no claim about all combinations.

The [result returned to Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20412658) led to a [correction about split work](project.md#when-work-splits). Evidence of a missing behavior left ownership open.

## What to learn before widening autonomy

Try to recover three things from the view without a session briefing.

1. Which investigation moved back after the first friction digest? Who set that priority?
2. What changed in the kickoff account, what remains unknown and which experiment depends on it?
3. Which parts of the Windows check were verified against which revision? Why can the first-link times in the evaluation fail to rank discovery speed?

Capture where someone had to reconstruct context, a source was missing or a summary hid a qualification. Add structure only when it helps resolve a real difficulty. Revisit the level of autonomy if the operator cannot recover a consequential choice or see where to intervene.
