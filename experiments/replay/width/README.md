# A filter landed the next day. A test exception lasted two years.

[Earlier visit](../confirmation/method.md) · [History](history.json) · [Six saved CI readings](reports.json) · [How to verify](method.md)

**One upgrade created two different jobs.** Add a file filter after the dependency lands. Retire a temporary allowance in the screenshot tests once the layout is stable. The same maintainer opened both issues. The filter landed the following day. The exception lasted two years and changed twice along the way.

Two moments stand out. Someone proposed widening the allowance. A later upgrade refreshed only one browser's references for the same settings checks. The second moment gives a more specific question. **If we remove it for one run, which images differ, and do the same differences repeat?** This would put the reason for the exception in front of the person editing the check. It gives no reason to interrupt everyone working on the file browser.

## Follow what the owners actually did

| Event | Work it left |
| --- | --- |
| July 2024. [The plan](https://github.com/jupyter/notebook/issues/7424) explicitly waited for [the dependency PR](https://github.com/jupyter/notebook/pull/7423). | In September a volunteer offered to help and got [an invitation to draft](https://github.com/jupyter/notebook/issues/7424#issuecomment-2324157022). We cannot tell whether work began. |
| October 14. The dependency merged at 19:57 UTC, now on a release candidate instead of the original alpha 2. It allowed **500** different pixels in three screenshot assertions. | Three minutes later the author [filed the removal task](https://github.com/jupyter/notebook/issues/7476). Column widths varied across page loads. The issue linked both files and said the concession was temporary for release. |
| October 15. The original maintainer [added the filter button](https://github.com/jupyter/notebook/pull/7479), **23 h 35 min** after the dependency merge. | The filter issue closed a second later. This same change lowered all three allowances to **300**. The removal task remained open. |
| August 2026. The same maintainer [changed the waits and screenshot method](https://github.com/jupyter/notebook/pull/8036/files) and raised the allowances to **400**. | The [candidate UI workflow](https://github.com/jupyter/notebook/actions/runs/32033669511) passed. Its artifacts were unavailable. That result cannot tell us whether the images had already diverged. |
| October 2026. Another contributor [removed the allowances](https://github.com/jupyter/notebook/pull/8077) and updated three references. | The original maintainer merged the change. The removal issue closed about two seconds later. Repeated checks support these layouts under these conditions. They cannot guarantee stable widths on every load. |

My initial suspicion was that the literal prerequisite might never merge. It did. The July account pointed to the right issue and the ordinary workflow carried it through. We found no evidence of lost work by the volunteer or a need for an earlier reminder about the filter.

## What the green check allowed

The contributor ran a useful comparison in their fork **before opening the upstream PR**. We recovered the reports on December 25, 2026. Each of the three assertions runs in two browsers.

| Revision | Evidence |
| --- | --- |
| [Parent on main](https://github.com/jupyter/notebook/actions/runs/36393274764), September 28 | All 156 tests passed, including all six comparisons with the 400-pixel allowance. |
| [Remove just the allowances](https://github.com/VaibhavGaneriwala/notebook/actions/runs/36810980229), October 1 | Two tests failed on first attempt and retry. The mobile tree differed by **383** pixels in Firefox. Header hidden and header visible each differed by **379** in Chromium. The opposite browser passed each comparison on its first attempt. |
| [Replace just the three images](https://github.com/VaibhavGaneriwala/notebook/actions/runs/36811780970) | All 156 tests passed. The two failed attempts had produced byte-identical actual images for each case. Those files match the three replacements exactly. |
| [Same source upstream](https://github.com/jupyter/notebook/actions/runs/36818007427), [refreshed branch](https://github.com/jupyter/notebook/actions/runs/38184902339) and [merged result](https://github.com/jupyter/notebook/actions/runs/38698256773) | All six comparisons passed on their first attempt in all three reports. A separate notebook test file had a retry on main. The other three reference images were unchanged from the parent. |

## The passing images were newer

Io [challenged the comparison](https://github.com/lossyrob/commonbasis/pull/171#discussion_r5052755866). Here is when each reference last changed on main before removal, verified by [path and Git blob](references.json).

| Comparison | Failed on October 1 | Passed on October 1 |
| --- | --- | --- |
| Mobile tree | Firefox · [April 30](https://github.com/jupyter/notebook/pull/7901) | Chromium · [May 21](https://github.com/jupyter/notebook/pull/7923) |
| Header hidden | Chromium · May 21 | Firefox · [September 22](https://github.com/jupyter/notebook/pull/8070) |
| Header visible | Chromium · May 21 | Firefox · September 22 |

**Browser and reference age vary together.** The two Firefox settings references were only nine calendar days old. A passing comparison supports the newer reference under the tested conditions. It cannot show that the layout in that browser stayed the same over the preceding months.

The observable windows for drift relative to these references start at their introduction on main, April 30 for mobile and May 21 for both settings images. All three mismatches were visible by October 1. Those dates bound the age of the specific comparisons. The first instant the rendered layout differed from the reference remains unknown. A reference could already differ when committed.

All three observed differences fit within 400 and exceed 300. The August change also altered how the browser waited and captured the page. Projecting October's numbers back onto the earlier test would assume the same rendered pixels. Even the September and October runs happened on different days in different repositories. The passing report has no corresponding actual images to compare. We cannot establish an earlier pixel count, a cause or a user-visible defect.

## When would a dependency alert have helped?

The removal author suggested two possible upstream explanations. I interpreted the second bare number as referring to JupyterLab and checked that reading. The [initial sizing change](https://github.com/jupyterlab/jupyterlab/pull/17737) and [sort persistence change](https://github.com/jupyterlab/jupyterlab/pull/18596) were already ancestors of the [first alpha examined here](https://github.com/jupyterlab/jupyterlab/commit/259ced222958b0bf2135e03e98d2eb31319890a5). Notebook [took that version in July](https://github.com/jupyter/notebook/pull/7991), before widening the allowance in August.

The [September upgrade](https://github.com/jupyter/notebook/pull/8070) moved to alpha 2. Between those tags a [lint change](https://github.com/jupyterlab/jupyterlab/pull/19133/files) also edited six conditions in the listing's width and sizing code. The September parent and October removal already used the same locked file browser version. A maintainer could ask for a fresh comparison at either upgrade. Neither a release number nor the presence of either suggested change establishes which edit made the layout repeatable.

## What could maintenance add?

**At the change to 400**, the two files cited in the removal issue were enough to identify a place to look. Following those paths after the original merge yields five later commits through removal. [One](https://github.com/jupyter/notebook/pull/7790/files) left the relevant assertion alone. [Another](https://github.com/jupyter/notebook/pull/7911/files) made the first settings comparison a soft assertion. In the failed October run the second comparison also produced a result. A watch on the pixel limit alone would miss that change. A watch on the whole file still needs interpretation.

**At the September upgrade**, [one commit](https://github.com/jupyter/notebook/commit/ab4f408b808194fcfa380fbf68d38b4618b6be24) replaced exactly the two Firefox settings references. July's upgrade and August's widening had changed none of these six files. This is the sharper point to ask whether the same header states in Chromium still matched their older references without the allowance. No evidence shows what that run would have returned in September.

**At removal**, check for existing work before sending anything. The [issue timeline](https://api.github.com/repos/jupyter/notebook/issues/7476/timeline) already pointed to a [fork PR](https://github.com/VaibhavGaneriwala/notebook/pull/1) at 03:32 UTC. The first green replacement report was created at 03:52, **71 minutes 45 seconds before** the 05:03 upstream opening. Asking the contributor then to try removing the allowance would repeat completed work. A reviewer could still check the replacements against the failed images and the unchanged controls.

This is evidence for checking **what a pass still establishes** when a test changes. An ordinary linked issue and a contributor's own experiment did the work. We do not know how that contributor found the task, whether the August author revisited it, or whether an intervention would have changed a decision.
