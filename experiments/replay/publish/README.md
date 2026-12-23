# What happened to an implementation after its proof was published?

[Project fixture](office.py) · [Candidate code, checks and decisions](work.json) · [Repeat publication](rehearse.py) · [Check candidate evidence](../test_publish.py)

**The missing check was real. The benefit of an extra message was unproven.** A writer passed its ordinary test but could not serve a newly required reader. A maintainer found the one affected engineer. Two fresh engineers returned to that candidate, one with the message available and one without. Both repaired it with identical code. No change to the publication mechanism follows from this example.

## Follow one dependency

Three agents implemented three editions of a fictional label writer. Each agent recorded a build ID and the digest of a sample. A signed order initially required version 8 for North and South. Lake in North had a separate museum obligation to serve version 7 as well. Clients could ignore additional fields. Version 8 reads `label` and version 7 reads `name`.

We put two fleet conditions in a disposable local SQLite project, then prepared a [reviewed set](../../../docs/cli.md#publish-a-reviewed-set) containing three QA accounts and three dependent delivery plans. Before publishing, we recorded a signed correction to North's earlier receipt. North also had fallback stations using version 7. Neither the condition nor its receipt was a member input to the set.

| Local observation | What it establishes |
| --- | --- |
| Preview at event 10 and again after correction 11 | The same digest covered the six members. |
| Publish with the first digest | Accepted at revision 8 through event 17. The change to the separate prerequisite remained visible. |
| Trace the Ice delivery at that pin | The plan and smoke test appeared. The correction was absent. |
| Trace its smoke test at the same pin | The North condition and correction appeared. The full project view also exposed it. |

The published delivery plan was conditional on satisfying Distribution. [The scope of that review](https://github.com/lossyrob/simplex/pull/119#pullrequestreview-6474832630) matters. Repeating a stored smoke test or checking publication success would have left Ice incompatible. An inexpensive alternative for this specific case is to run each supported reader on the actual writer once the reader list is current. Someone still has to maintain the list.

## Compare the work

An independent reader identified one unique scope of repair before the return visits. A fresh maintainer got the whole ordinary project, access to the local store and a directory for optional mail. The maintainer made one `view` call (19,101 bytes of stdout) and wrote only to Ice. A trace walk was **our diagnostic**, not an observed maintainer workflow.

Each original tree was copied twice. Return assignments were shuffled with Python 3.9, seed 9237. All six owners had the signed orders together in a small directory, access to the same read-only project via a wrapper, an ordinary smoke check and a request for a final decision. Only Ice in the assisted condition had advice in the mail file. No owner called the wrapper. We did not instrument reading the mail file. The other editions test unnecessary contact and code churn under the two paths.

| Edition | Before return | Both final submissions |
| --- | --- | --- |
| Ice, North | The smoke test passed v8. All nine additional v7 reads failed. | Added the legacy field and preserved the current one. Both readers passed. |
| Lake, North | Already covered v7 and v8. | Kept its writer. Both readers passed. |
| Ridge, South | v8 only. Same starting bytes as Ice. | Kept its writer. v8 passed. No v7 obligation. |

All six recorded a local ship decision. We checked actual writer bytes, the QA references and the decision's build ID, then exercised both clients on each original copy and each return. We used the four smoke labels plus a newline, an anchor symbol, a combining accent with surrounding spaces, a null character and quoted text. In the archive, `old.correct` scores the initial writer **against the revised obligation**. A failed v7 read on Ridge is allowed. Nothing was deployed.

The initial three implementations took 17 self-reported shell calls including a search with no matches. The direct returns reported 13 calls, the other returns 12 plus six for maintenance. The three authors, maintainer and six returning implementers all ran explicitly selected GPT-6.2 Sol at medium effort. The Driver and independent contract reader inherited unknown settings. A Driver view check before the maintenance call is excluded from its cost. We did not measure tokens, billing or human minutes. These calls include separate inspections and grouped commands. They do not measure equivalent effort. The Driver supplied the signed change and linked the claims, prepared the directories, called every owner back and put the one message in the assigned copy. This says little about discovery across a large project.

## Reproduce the distinction

From the repo root, use a trusted local Simplex binary from the [studied source](https://github.com/lossyrob/simplex/tree/9b00e7661da8ad894410df13e8789c320055eb26).

```sh
python3 -B experiments/replay/publish/rehearse.py /path/to/simplex
python3 -B -m unittest discover -s experiments/replay -p test_publish.py
```

The first command uses a temporary local project with isolated settings. It reconstructs the reviewed inputs from the saved QA accounts. The second compares the two literal writer forms and the observed decisions offline without executing participant code. Neither command reruns agents. The first offline test draft overescaped line breaks in the expected source. Correcting the expectation required no candidate changes.
