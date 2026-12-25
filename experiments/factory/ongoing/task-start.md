# Starting from the file being changed

**Recording one review can advance intake past a change that still matters to another.** Two implementation candidates had this limitation. A returning worker read a challenge in CommonBasis and revised the design. [Try the combined check](README.md#carry-a-caller-decision-into-the-next-scan) by adding `--review-context` to a local intake scan.

## What the implementers had

On 25 December 2026 Europa gave two fresh workers separate checkouts and the same task. Help a maintainer with several open caller reviews choose which to pick up first. Report an initial choice and reading route before editing, then implement and test a small candidate in this experiment. We supplied the component and the task. We did not name a lookup command, a particular test or a solution in the assignment.

| Run | What it used | What it proposed |
| --- | --- | --- |
| A at [1159893](https://github.com/lossyrob/commonbasis/tree/1159893abd5aac0ef58f83452b89b61fc2529585) | Project instructions, file search, guides, source and tests. One combined read was truncated. A narrower read recovered the guide. | List saved paths touched for each review in the current batch. Include a change even if reverted in that batch. |
| B at [11c95cb](https://github.com/lossyrob/commonbasis/tree/11c95cbf3cb40ad9189eaf14556c7c14f81eaf6f) | Instructions with a new entry point, guides, search, code and tests. B used the new [source reading](../../../docs/design/observability.md#starting-from-a-source) after choosing a design and before editing. | Show the saved owner, question, timing and touched paths. Include the last assessed commit and keep the extra context outside the saved batch. |

B found the check for an updated reminder beside an earlier assessment. The lookup supplied no priority policy. Both workers preserved current reminders and avoided ranking by free text. We initially suggested looking before any file change. [Io’s review](https://github.com/lossyrob/commonbasis/pull/176#discussion_r5057111536) pointed out that the study covered research tooling only. We narrowed the suggestion to that work and made its optional status explicit. We cannot credit the tool for B's initial choice or infer that it reduced total reading.

## What made us revise the patch

1. Save two reviews with different dependency files. Change the first file. The current batch identifies it. Record the second review with a disposition of the batch.
2. Scan again after an unrelated edit. Neither review has a matching path in that batch. Resuming the first still identifies the changed file. Both initial designs had this limit.
3. Europa recorded A's approach and challenged it with this result in a disposable SQLite project using the CommonBasis CLI. A returned to its working copy with a command for reading the project. The assignment left the counterexample and fix unspecified. A read the thread through event 2 at revision 0, cited the challenge and changed the implementation to compare against each caller assessment too.
4. Europa combined A's two comparisons with B's decision context and kept the extra reading optional. We verified the earlier difference, the unaffected neighbor and what happens after the affected item is assessed. A third note linked the result to the challenge. These were unreviewed local reports. No shared project was updated.

The store delivered evidence that changed implementation during this work. A direct review comment might have done as well. We supplied the route back and did not measure an advantage over ordinary tools. [Independent discovery](https://github.com/lossyrob/commonbasis/issues/84) remains open.

## What a fresh investigator checked

A third worker started from `intake.py` with the [combined proposal](https://github.com/lossyrob/commonbasis/tree/329f35cd77a3ad2f1b964d9e03e0533550714db1) applied over 11c95cb, before updating the evidence. The investigator followed the project instructions, experiment guide, diff and optional source reading. The `reviewReturn` question now said `Recheck`. It withheld the earlier answer and named the changed inputs. The investigator chose to check two reviews across a file move and a change of reminder. An attempted separate pre-test message was blocked under the no-contact instruction. We received the choice and result together, so its timing is unverified.

The investigator would reopen the review whose saved requirements file disappeared. The other review had no path differences. Full resume also found the replacement file. Closing the unrelated review left the earlier assessment and updated reminder distinct. This is why a path hint can guide an investigation but cannot replace it. The [tests](test_caller_review.py) cover the underlying cases. We kept the discovery of replacement paths in full resume.

## What independent review caught

The [PR reviewer](https://github.com/lossyrob/commonbasis/pull/176#pullrequestreview-6510255218) found that sharing the Git path reader introduced a regression. The saved tree used UTF-8. The diff reader depended on the host filesystem encoding. With ASCII decoding simulated, a change to `requirements-東京.txt` disappeared from both optional path lists and from full resume. Ordinary UTF-8 testing had passed.

Europa reproduced all three misses and a misdecoded name in the commit trail. The shared reader now decodes Git names as UTF-8 and preserves otherwise undecodable bytes in the trail. Full review still requires a readable UTF-8 tree. The new fixture writes the filename directly to a temporary Git index and checks all four results. Changing these inputs reopened both questions from the intake file before reassessment.

## Repeat the check

From the repository root, compare the source reading in the two revisions above in separate checkouts and again after the evidence update. The commands use the current checkout. No provider or live project is needed.

```sh
python3 -B loop.py --source experiments/factory/ongoing/intake.py --with-observations
python3 -B -m unittest discover -s experiments/factory/ongoing -p test_caller_review.py
python3 -B -m unittest test_project -k source_reading
```

The question was answered for the earlier inputs, reopened on the patch, then reassessed after testing. Reopen it if a different scan or resume path can mix a saved assessment with a newer reminder, hide an open item or advance another decision.

## Effort and limits

- Europa coordinated, tested and integrated with GPT-6, inherited settings and unknown reasoning effort. Both implementation workers launched explicitly with GPT-6.2 Sol at medium effort. A's return continued that same session. The investigator inherited the coordinator's model and settings. No separate experimental judge scored these runs.
- On 11c95cb, formatted JSON for the intake lookup grew from 748 bytes to 2,797 bytes with context. The full plan was over 76 KB. Those output sizes measure available reading, not how much either agent read.
- In one synthetic two-review handoff a scan grew from 919 to 1,476 bytes with context. Full status was 6,115 bytes and regenerating both drafts produced 5,673 bytes. The extra comparison needs local history. Neither path signal catches every new file, intervening reversal, external change or deadline.
- There is no comparable model token or spending measurement. One worker reported 16,916 tool output tokens through its initial choice. The other reported file sizes. Neither measures total model input. The local CLI build failed to link with the default macOS SDK and succeeded offline with the installed 26.5 SDK. An initial token comparison used different timestamp spellings. Repeating it with identical input confirmed the optional output leaves the token unchanged.
- Next, give a worker another real change before naming any affected check. Observe the first decision, whether a later review changes it and the cost of keeping the link current. Compare with the usual guide before considering broader guidance. A repository-wide instruction would require a separate decision.
