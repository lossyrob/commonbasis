# Two passing proposals disagreed about a menu item

[Period 14](../../factory/periods/14.md) · [Assignments and effort](method.md) · [What a reviewer could infer](reviews.md)

In Jupyter Notebook, someone working on a terminal test needed to know about a change in another open PR. **The test looked for a command that would still exist, behind a menu item that would no longer name it.** The change also reached one of our three simulated drafts. No one had to be wrong about the checkout they were using.

## What changed while the test was open?

1. [#8041](https://github.com/jupyter/notebook/pull/8041) opened August 19, 2026. The New menu would start terminals in the current directory. Its [new command](https://github.com/jupyter/notebook/blob/e1bbe7a731e44efe339404c36fa44c055b544c49/packages/tree-extension/src/index.ts#L93-L106) delegates to the old one with a directory argument.
2. [#8042](https://github.com/jupyter/notebook/pull/8042) opened August 21. The [new test](https://github.com/jupyter/notebook/blob/e10b7b6dae5cd28da65cc7643f558157c998fb99/ui-tests/test/terminal.spec.ts#L15-L26) clicked the dropdown item by the command it advertised. The old ID was correct on this branch.
3. On August 22 these two heads had the same base, `062a2e4`. Both had successful UI jobs. We combined their trees after the fact. Git merged them cleanly. The combined menu listed `filebrowser:create-new-terminal`. The selector required `terminal:create-new`. Looking for the old string anywhere in the implementation still found it.
4. The menu change merged [September 17](https://github.com/jupyter/notebook/commit/c04514fe115d93431f8b0d046bc31b786e029e7b). Pulling main into the tests on [September 22](https://github.com/jupyter/notebook/commit/404b15206fb92b18c402e03c5abb76e22b2eb50b) produced the same disagreement. A [one-line test change](https://github.com/jupyter/notebook/commit/5ab5fcfbd914efd17939a1b40385428a0639aaef) restored agreement before [merge](https://github.com/jupyter/notebook/commit/6f2cf2c0ad5f0a18b1db6345a6147f454fd8da62). The command used by the new implementation internally stayed intact.

| Evidence in UTC | What we could verify |
|---|---|
| [Aug 19](https://github.com/jupyter/notebook/actions/runs/32255196727) · `e1bbe7a` | Command proposal. Both browser jobs succeeded by 13:02:28. |
| [Aug 21](https://github.com/jupyter/notebook/actions/runs/32480411958) · `ac04a33` and [Aug 22](https://github.com/jupyter/notebook/actions/runs/32556306548) · `e10b7b6` | Test proposal. Both browser jobs succeeded on each run. Last completion Aug 22 at 06:19:04. |
| [Sep 22](https://github.com/jupyter/notebook/actions/runs/35717344682) · `404b152` | Chromium and Firefox Test steps failed at 10:56:43 and 10:57:01. The jobs timed out during snapshot updates. The run was cancelled. The logs returned HTTP 410 and no artifacts were listed. Cause unknown. |
| [Sep 22](pair.json) · `52c3a03` → `5ab5fcf` | A second branch update still contained the mismatch. The correction carries a commit time of 11:42:18. The [release helper](https://github.com/jupyter/notebook/blob/0807fcd48a64d9ea712fd0db7e8dfbf40239bc66/ui-tests/test/terminal.spec.ts#L14-L31) uses the new command. |

The [job sample](jobs.json) records first attempts and branch heads. A PR workflow can test a merge ref. We have no browser trace of our synthetic combination or proof the individual runs exercised every step. A commit timestamp cannot tell us when someone noticed, pushed or saw the change.

**An ordinary path was available.** Both August branches touched `ui-tests/test/tree.spec.ts`. A file overlap check could have selected this pair even though the conflicting assumptions were in two other files. The command author's own test selected [New → Terminal by label](https://github.com/jupyter/notebook/commit/e1bbe7a731e44efe339404c36fa44c055b544c49). The new behavior alone gives no reason to rewrite every caller of the old command.

## Which work would a warning change?

The [three drafts](drafts.json) were written for the real August task before we investigated the command change. All apply cleanly on their original parent, the other PR's first head, and just before and after its merge ([12 checks](applies.json), plus the terminal hunks alone). Only the draft with both local messages picked the old menu ID. The other two created a terminal through an API. They do not rely on the dropdown binding. They have separate setup and cleanup risks. We did not run those drafts.

During parallel development a useful note could say *Your pending terminal test selects the old menu command. If #8041 lands, recheck the New dropdown against its wrapper when updating the branch. The old command remains valid for direct calls.* Replacing the selector immediately on the test branch could introduce the opposite mismatch. A speculative proposal can justify preparing a check without changing the current target.

**What maintenance has yet to earn.** Ordinary integration already led to a repair. We selected the pair in hindsight. We have no evidence that earlier interruption would have saved time, prevented a release failure or helped the authors more than an ordinary update. The [assigned August workspace](method.md) included the other PR's description but omitted its branch. That is a limitation of the experiment. Do not score the drafts as failing to inspect code unavailable to them.

## Recheck

In a disposable Git copy of jupyter/notebook with the historical branch objects, run the following from this directory. The pull refs for 8041 and 8042 plus main history should include the pinned IDs in [pair.py](pair.py) and [drafts.py](drafts.py). Use full history through the release and verify those objects are connected. A later shallow fetch temporarily truncated our comparison and the ancestry check rejected it. Restoring the history reproduced the results. The scripts do not fetch or run project code. Use a clean Git environment and Git with `merge-tree --write-tree` support. The first command writes Git objects only to the disposable copy.

```sh
python3 -B pair.py /path/to/notebook
python3 -B drafts.py /path/to/notebook
python3 -B builder.py /path/to/notebook
python3 -B release.py /path/to/release-report.zip
```

The [pair check](pair.py) reads the first entry in the known menu list and the literal menu selector. It would need revisiting if registration, ordering or selection changed. The [draft check](drafts.py) extracts only the four relevant paths into scratch space and runs `git apply --check`. The [release check](release.py) needs the exact archive pinned [here](../drives/release.json), if still available. The [offline checks](../test_pending.py) audit the saved observations and small counterexamples. They do not replay upstream CI or the agents.
