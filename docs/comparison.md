# Which evidence can I still cite?

A reviewer wants to cite the Linux TLS test in place of local recovery for an **installed launcher**. What would that substitution lose? This page maintains the [original review question](https://github.com/lossyrob/commonbasis/discussions/215#discussioncomment-20873625). The [workflow](../.github/workflows/cli.yml) leads here through the [coverage guide](coverage.md). See the [original decision](#what-to-cite) after checking the evidence yourself. The [maintained citation](launcher.md#citing-an-installed-client) moved. The calculation below preserves the WS1 reading.

Run the optional [local reader](../compare.py) with Python 3.9+ from the checkout. Use `python` or `py -3` on Windows. It reads three trusted files. It never opens a project, contacts a service or runs code from the files. A separate [SQL investigation](investigation.md) needs permission to read the entire project history through its cutoff.

## Reconstruct the question

1. Take the first attempts on [P12](https://github.com/lossyrob/commonbasis/actions/runs/52475526738/attempts/1) and [P13](https://github.com/lossyrob/commonbasis/actions/runs/52483285344/attempts/1). Enumerate both native jobs in each attempt. Check steps 8 and 10 even when skipped. Trace the executable passed into `investigation.verify` in each [recovery path](https://github.com/lossyrob/commonbasis/blob/98b62d99e19106f53b5f245fe42140a674717ab2/tests/operations.py#L852-L1020) and [what the reader actually invokes](https://github.com/lossyrob/commonbasis/blob/98b62d99e19106f53b5f245fe42140a674717ab2/investigate.py#L39-L59).
2. Write down the opportunities yourself. Which successful exercises qualify on Linux? Which used an installed launcher? Count each exercise once. Keep the attempt, job, step and invocation together. One job can exercise several paths.
3. Compare your inventory with [A](../tools/investigation/p12.json) and [A plus B](../tools/investigation/p13.json). The cutoffs use the last job completion in UTC. Target labels name the exact commits in the sources. The [two definitions](../tools/investigation/launcher.json) are retrospective. Neither a step result nor a source listing is a per-call trace.

```sh
python3 -B compare.py tools/investigation/launcher.json tools/investigation/p12.json tools/investigation/p13.json --use linux
```

The first run compares the supplied inventories without filtering by target. Try again with `--target 8b16f39 --retarget 98b62d9`. This holds the old target fixed across the evidence change, then applies the new target to the later inventory. Add `--json` for source keys, imports, per-row assignments, gaps and exact input digests.

## What to cite

**Keep local step 8 for the installed launcher claim.** Under the cited paths and normal execution with assertions enabled, step 10 uses the direct debug executable with PostgreSQL over TLS. Both exercise new investigation projects on the original stores after separate restore checks. Neither verifies an investigation on the restored copy. These checks concern the installed `simplex` entry point and do not establish behavior of another launcher.

| Evidence | Target | Any successful Linux exercise | Through installed launcher |
| --- | --- | --- | --- |
| A | any | A8, A10 | A8 |
| A + B | any | A8, A10, B8, B10 | A8, B8 |
| A + B | 8b16f39 | A8, A10 | A8 |
| A + B | 98b62d9 | B8, B10 | B8 |

A8 names step 8 of [job A](https://github.com/lossyrob/commonbasis/actions/runs/52475526738/job/162337371624), B8 of [job B](https://github.com/lossyrob/commonbasis/actions/runs/52483285344/job/162363137091). Moving the target replaces every qualifying execution while preserving the answer. A8 still counts for the historical question. A omitted B altogether, so a B-only reading at A is open.

- **Change the meaning.** Keep the Linux question fixed. Its `$criterion` imports either `any-v1` or a second author's `installed-v2`, which itself imports `any-v1`. For the Windows recovery checklist run `--use windows`. Check the [first](https://github.com/lossyrob/commonbasis/actions/runs/52475526738/job/162337371605) and [second](https://github.com/lossyrob/commonbasis/actions/runs/52483285344/job/162363137023) Windows jobs separately. The same refinement keeps both local examples. A skipped step supplies no pass. Confirm the entry point before relying on these runs for another build.
- **Change the question.** With `--use linux-tls`, the broad rule accepts A10 and B10. Requiring installation rules out a matching exercise in this inventory. A job-level join would falsely count two. With `--use hypothesis`, success on a hypothetical installed TLS path stays open.
- **Challenge the translation.** Suppose a wrapper bypassed the launcher. Keep the original facts and try this hypothetical objection on the second reading of the same inventory.

```sh
python3 -B compare.py tools/investigation/launcher.json tools/investigation/p13.json tools/investigation/p13.json --use linux --target 98b62d9 --challenge 52483285344/1/162363137091/8/verify installed "Verify wrapper dispatch"
```

Under that objection B8 still qualifies conditionally. **Before citing B8 for installation, the guide maintainer would need to verify the wrapper's actual dispatch or find another matching execution.** The Linux result under the broad rule survives. No such bypass was observed. This exercise neither changes CI requirements nor establishes release reliance.

## Windows evidence

For the Windows checklist use [the separate Windows exercise](https://github.com/lossyrob/commonbasis/actions/runs/52483285344/job/162363137023#step:8:1) on the second attempt-1 inventory. Check the common step 8 harness as well as this job before carrying it forward.

## Check a different claim

Can [shared activity](activity.md#read-the-limits) reconstruct every successful capture-enabled lookup? Start with [the SQLite upgrade fixture](https://github.com/lossyrob/commonbasis/blob/98b62d99e19106f53b5f245fe42140a674717ab2/tests/participation.py#L157-L234). Follow project a's `context` calls after provisioning. Count invocations even when the selector and output match. Exclude status checks, the note retry and the earlier setup. These two readings use different code prefixes at the same source revision. They predict a passing isolated fixture with assertions enabled.

```sh
python3 -B compare.py tools/investigation/capture.json tools/investigation/through-228.json tools/investigation/through-234.json --use missing
```

The [alternative model](../tools/investigation/capture.json) looks for a counterexample. For all successful lookups there are seven omissions, then eight. Restrict the denominator to enabled calls. Through line 228 the only enabled call is saved. Through line 234 two qualify but the forced insert failure leaves just one saved. Compare `--use count`, `--use recorded` and `--use mismatch`. All eight earlier and nine later parsed results still match the control. To reconstruct missing calls seek caller evidence. The log alone cannot distinguish a pause from a failed capture.

## Bring your own evidence

Copy a small model and two inventories. A sentence and source are still enough to report a finding. Add structure where the decision warrants checking. Keep a separate judgment with the owner, question, deadline, actual use if known, earlier reading, objections and next trigger. Keep permitted file versions, reader revision, arguments and digests. A digest identifies the bytes on disk, including line endings. If digests differ across checkouts, compare the committed Git blobs and inspect any local conversions or edits. A digest alone cannot recover an input.

- **Model.** Describe Boolean `atoms` and named `definitions` with an author, reason (`why`) and `test`. A test is an atom name, `@definition-id`, `{"all":[...]}`, `{"any":[...]}` or `{"not":test}`. In a use, `$criterion` selects the imported definition. Name exactly two `meanings` in the desired alphabetical comparison order. Each use names a question, consumer, next check and test. Preserve the prior definition when revising. Refuse an unfamiliar term until someone checks the mapping.
- **Inventory.** State the UTC cutoff (`through`) and scope. Before collecting records, map each expected occurrence ID to one target in `inventory`. Use stable, distinct IDs for distinct invocations. Map source IDs to versioned references and assumptions in `sources`. Use a new source ID for a correction. Keep contrary accounts. Exclude out-of-scope observations explicitly in the scope note. Omit missing records and optionally explain them in `gaps` keyed by occurrence. Do not encode missing evidence as false.
- **Records.** For each occurrence, `claims` maps each source ID to a list of atoms or explicit negatives like `!installed`. Optional `unknown` and `objections` map atoms to reasons. To withhold a binding remove its assertions and record the gap in `unknown`. To preserve the conditional result use an objection instead. `--challenge` adds one such objection to the later reading in memory. Specify the use, targets and challenge at most once each. The command refuses an objection if no later reading, including a retargeted one, examines both the occurrence and the premise. Put multiple objections in the inventory. Review the original sources for disputes outside the selected atoms. A reader must judge whether an objection matters.
- **Limits.** You establish identity, timing, independence, admissibility and inventory coverage. The tool checks consistency of the supplied structure. It cannot verify access, authenticity, omissions, applicability or what anyone saw. The authors classify the observations. Compare the [tests](../test_compare.py) and an independent reading before relying on a rule.

## What the calculation establishes

Each question asks whether **at least one** in-scope occurrence satisfies its test. Within each occurrence, unassigned referenced atoms range independently over true and false. Repeated references to one atom have one value. Different occurrences share no variables. Combine facts only within an occurrence. The model cannot express arbitrary constraints between occurrences.

Both signs for a referenced atom produce `conflict` for that row and the combined reading. Otherwise a row is `entailed` if every completion satisfies the test, `ruled_out` if none does and `open` if both answers are possible. JSON includes example assignments. One entailed row suffices for the existential claim. Without one, a gap, an open row or an empty target leaves the answer open. Only a complete nonempty set of negative rows rules it out. Support lists remain conditional even during a conflict. Review flags preserve gaps, unresolved rows and relevant objections alongside the calculation.

`gained`, `lost` and `retained` compare entailed occurrence IDs. `changed` compares the evaluated rows, including explanations and gaps. A retained ID does not guarantee unchanged justification. The output omits facts outside the test. Compare the original files for those.

Use small trusted UTF-8 inputs. The reader limits files to 1 MB each, expands at most 512 test nodes per expression and 32 nested definitions, and budgets up to 14 unbound atoms per row and 65,536 candidate assignments across readings. Invalid input or an unfinished check exits nonzero without a partial answer. Restore the last trusted files and reader, recheck any affected uses and keep disputed versions separate. Ordinary project operations and [pinned SQL replay](investigation.md) are unchanged.
