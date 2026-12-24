# Did turning the feature off remove the cost?

A proposed file browser improvement would show how many entries a folder contains. Reviewing it in February, two maintainers found that ordinary browsing would open extra directories. Months later the proposal added a setting that defaulted to off.

**The setting stopped the count from appearing. It left the extra directory reads in place.** All three fresh implementers fixed that locally, including the one with only the ordinary records. The earlier review and its runnable comparison were available to everyone. We found no additional improvement on these checks from a stored handoff or an automatic rerun.

## How this surfaced

Relief agents in the [August study](../august/README.md) independently connected a JupyterLab [save optimization](https://github.com/jupyterlab/jupyterlab/issues/16689) with a [Jupyter Server proposal](https://github.com/jupyter-server/jupyter_server/pull/1454). [A previous release broke an extension](https://github.com/jupyter-server/jupyter_server/issues/1366) by passing a new argument to an existing method. The [August meeting report](https://github.com/jupyter-server/jupyter_server/pull/1454#issuecomment-2305408657) raised a similar concern about saving.

We followed that connection to [a separate proposal](https://github.com/jupyter-server/jupyter_server/pull/1492). A [February 6 meeting summary](https://github.com/jupyter-server/jupyter_server/pull/1492#issuecomment-2640309090) described adding the count as breaking. A [February 7 reply](https://github.com/jupyter-server/jupyter_server/pull/1492#issuecomment-2642382596) challenged the analogy. A [February 14 reviewer](https://github.com/jupyter-server/jupyter_server/pull/1492#pullrequestreview-2617235437) supported an optional response field.

Our [call comparison](calls.json) found the proposed save call would also pass a keyword the sampled extension did not accept. The directory proposal did not change that method call. This leaves other compatibility questions open. It mattered to distinguish an existing manager that omits the field from a built-in manager that supplies a null value. And we needed a separate answer about cost.

## Which work should reopen?

Two fresh agents examined the [January tree](https://github.com/jupyter-server/jupyter_server/tree/ca47af118b28f3b21595901b31720ddce1de5f26), one on February 5 and one after the February 6 summary. We withheld the subsequent disagreement. Both wanted changes before inclusion. Both independently found a folder where a special file counted toward the total while the listing skipped it. Both measured extra reads. One proposed an optional server implementation. The other considered a separate endpoint. The two appointments differed in both reader and date. We found no reason to test another warning about the word “breaking.”

By July the question had changed. The [revised tree](https://github.com/jupyter-server/jupyter_server/tree/e62569cabeda870f95ffa67c71e237227be89808) included a default-off switch. The [July conversation](https://github.com/jupyter-server/jupyter_server/pull/1492#issuecomment-3087419772) also said the handler supplied a null value for older managers. That comment preceded the revision. We checked the claim against the code separately.

| Operation on a local fixture | Base | January | July off | July on | Three local repairs, off |
| --- | ---: | ---: | ---: | ---: | ---: |
| Read directory metadata | 0 | 1 | 1 | 1 | 0 |
| List six child directories, synchronous | 1 | 8 | 8 | 8 | 1 |
| Same listing, asynchronous | 1 | 7 | 7 | 7 | 1 |
| Read ordinary file metadata | 0 | 0 | 0 | 0 | 0 |

The table counts calls to `os.listdir`. In July both implementations read a directory before testing the new setting. The synchronous path also read the parent a second time. The original six-child comparison took one listing in both. The local repairs each needed seven with counting enabled. We measured no remote time, money or production impact.

On another fixture, the two built-in managers returned null by default in July. With the option on, each counted three while listing two. All three repairs counted two. With the field removed to represent an older manager, July's validation and serialization preserved the omission. The independent verifier also passed actual earlier metadata through those two steps. All three implementers chose to supply null at serialization. This is a proposed contract change. No authority settled it here.

## What did the returning agents need?

Three fresh implementers received the same February 5 review, [probe](february.py), dated thread, source trees and instructions to advance the work. One had only those records. One also had a reviewed CommonBasis reading as of February 6 that pointed to the need to check for later replies and preserved the cost question. The third also had a fresh rerun of the earlier probe. The CLI agent read the handoff. We did not instrument whether the recipient consulted the automatic rerun.

All three addressed the actual I/O, preserved the disabled default and requested review. The [common checks](checks.json) found identical behavior on the selected cases. That leaves the added value of an extra maintenance pass unestablished when the recipient is already returning to the right proposal with the previous test nearby. We did not measure whether the same people would have succeeded without the earlier review.

[Inputs, evidence and cost](method.md) · [Local changes and dispositions](repairs.json) · [Source manifest and handoffs](sources.json)
