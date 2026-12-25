# What survived the replacement?

[Earlier question](https://github.com/lossyrob/commonbasis/discussions/40#discussioncomment-20715042) · [Reconstruction and limits](method.md) · [Offline replay](replay.py)

**Check which parts of an earlier proposal still need work before acting on its status.** In one case a merged fix covered two of four routes. A second change covered the other two. A reminder sent when the original proposal closed could have repeated work the maintainer had already started.

## One minute and 38 seconds

[Notebook #7216](https://github.com/jupyter/notebook/issues/7216) reported a problem browsing directories. The [older proposal](https://github.com/jupyter/notebook/pull/7253) described four names that could be misinterpreted as requests to open something. In May 2026 a [commenter proposed closing it](https://github.com/jupyter/notebook/pull/7253#issuecomment-4527330599) in favor of a narrower fix. That proposal was still pending.

| UTC in October 2026 | New evidence | What remained |
| --- | --- | --- |
| 16th, 07:05:19 | [#7903](https://github.com/jupyter/notebook/pull/7903) landed. The issue closed two seconds later. | The change anchored notebook and editor paths. The corresponding console and terminal expressions still matched inside a tree path. |
| 16th, 08:00:26 | The maintainer opened [#8091](https://github.com/jupyter/notebook/pull/8091) for consoles and terminals. | A proposal existed. Its behavior on main had yet to change. |
| 16th, 08:02:04 | The maintainer [closed #7253](https://github.com/jupyter/notebook/pull/7253#issuecomment-6210933524) in favor of the smaller fix. | The old proposal was closed. Its broader scope still had a pending implementation. |
| 20th, 07:09:01 | [#8091 merged](https://github.com/jupyter/notebook/commit/6cde9b9ddec821312b1ca16492233becfe145fca) with [a four-route browser test](https://github.com/jupyter/notebook/blob/6cde9b9ddec821312b1ca16492233becfe145fca/ui-tests/test/tree.spec.ts). | Neither console nor terminal expressions matched our directory examples anymore. |

We replayed three regular expressions at each of three revisions. Four directory paths such as `/tree/example/consoles/item` produced **four, two, then zero** matches. Direct paths such as `/consoles/item` matched once apiece throughout. This tests the expressions alone. It cannot tell us which plugin ran, whether browsing failed or who knew about the remaining scope at the first merge.

The proposed maintenance action changes within the hour. At 07:05 check which paths still need coverage. At 08:02 check the pending change before asking someone to file it. No extra interruption has earned credit here. We know when the follow-up became visible. We don't know when the maintainer decided to write it.

## Look beyond that example

We took all **266 returned issues** in an earlier Notebook sample. Of 29 distinct PR pairs sharing an incoming link to an issue, eight had both links visible when one proposal merged while the other remained open. Six had different proposal authors. The same public account merged all seven triggering changes. The project already had considerable coordination through one maintainer.

| Merge and other open work | What ordinary records show | Consequence for a watcher |
| --- | --- | --- |
| [#7107](https://github.com/jupyter/notebook/pull/7107) and [#7113](https://github.com/jupyter/notebook/pull/7113), [#7894](https://github.com/jupyter/notebook/pull/7894) and both [#7430](https://github.com/jupyter/notebook/pull/7430) and [#7784](https://github.com/jupyter/notebook/pull/7784) | Three linked closures within one to three seconds. The partial dialog author had [asked for a takeover](https://github.com/jupyter/notebook/pull/7430#issuecomment-2415230128). | Read the closure links before proposing cleanup. Closure cannot verify every feature of each alternative. |
| [#7127](https://github.com/jupyter/notebook/pull/7127) and [#7093](https://github.com/jupyter/notebook/pull/7093) | The merged proposal set plugin description fields. The other edited comments. The maintainer [closed it as fixed](https://github.com/jupyter/notebook/pull/7093#issuecomment-4305691960) 909 days later. | A stale PR remained visible. No subsequent commit or discussion on that PR is visible in the interval. We can't charge 909 days of lost work. |
| [#7903 and #7253](#one-minute-and-38-seconds) | A related proposal was already open before the older one closed. | Compare scope, then look for the missing part outside the original pair. |
| [#7234](https://github.com/jupyter/notebook/pull/7234) and [#7075](https://github.com/jupyter/notebook/pull/7075) | Both referenced the [7.1 release plan](https://github.com/jupyter/notebook/issues/7087). The shortcuts author [preferred a later release](https://github.com/jupyter/notebook/pull/7075#issuecomment-1894488214) before the dependency update landed. | A shared release and file did not establish that the feature had to ship or be cancelled. |
| [#7337](https://github.com/jupyter/notebook/pull/7337#issuecomment-2070111270) and [#7321](https://github.com/jupyter/notebook/pull/7321) | The same author deliberately split out a CSS fix. The remaining change to the default merged about 21 days later. | Count the pair once across two issues. The earlier fix allowed the default decision to continue separately. |
| [#7224](https://github.com/jupyter/notebook/pull/7224) and [#7212](https://github.com/jupyter/notebook/pull/7212) | The same author linked a focus workaround to planned custom drive support. The later PR eventually shipped support. | Revisit the old assumption about who might be affected. Removal depended on a different event. |

These are eight selected opportunities, with five closures as superseded, two later merges and one still open at capture. We saw no surprise cross-author implementation repair attributable to an alert. The stories are observable in ordinary records. A system doing the comparisons continuously might reduce the work of recovering them. We haven't measured that saving.
