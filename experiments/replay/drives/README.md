# When a workaround outlives its rationale

[Study of overlapping work](https://github.com/lossyrob/commonbasis/pull/168) · [What ran](receipt.json) · [Source comparison](sources.json) · [Checks and limits](method.md)

**Reopen the assumption about impact. Keep the removal decision separate.** A change to support custom drives put more people in the path of a workaround. The new behavior also had real evidence behind it. Automatically deleting the workaround or stopping the release would both require evidence we don't have.

## Two reasons in one proposal

In January 2024 [Notebook #7224](https://github.com/jupyter/notebook/pull/7224) described a temporary way to get the default file browser back when an extension added a drive. The author gave two reasons that could change independently.

| Earlier reasoning | Later evidence | Decision to revisit |
| --- | --- | --- |
| Forcing focus back to the default browser should have limited impact while Notebook lacks official drive support. | [#7212](https://github.com/jupyter/notebook/pull/7212) merged December 4, 2026. [7.7.0](https://github.com/jupyter/notebook/releases/tag/v7.7.0) shipped December 14 and [documents drive tabs](https://github.com/jupyter/notebook/blob/0807fcd48a64d9ea712fd0db7e8dfbf40239bc66/docs/source/notebook_7_features.md#L115-L124). | Check what happens when someone has intentionally selected a custom drive. The earlier reason for expecting little disruption has changed. |
| Keep the workaround until the underlying focus issue is fixed upstream. | [JupyterLab #15629](https://github.com/jupyterlab/jupyterlab/issues/15629) and [Notebook #7210](https://github.com/jupyter/notebook/issues/7210) were open at capture. An [upstream proposal](https://github.com/jupyterlab/jupyterlab/pull/17610) closed unmerged on December 18. | No upstream fix was established by these records. Check the behavior before removing the reset. Issue status alone cannot answer that question. |

The [old reset](https://github.com/jupyter/notebook/blob/0807fcd48a64d9ea712fd0db7e8dfbf40239bc66/packages/tree-extension/src/index.ts#L416-L429) writes the default browser into the tracker at activation and on widget addition. It does not continuously force that selection. The [new plugin](https://github.com/jupyter/notebook/blob/0807fcd48a64d9ea712fd0db7e8dfbf40239bc66/packages/application-extension/src/index.ts#L176-L224) moves file browsers into tabs in another file. The reset's file was unchanged across the base, tested candidate, merge, release and captured main. A watch on that file alone would have been quiet.

## The project already tested a useful counterexample

If the reset always forced notebook creation onto the default drive, the middle step in the [current-tab test](https://github.com/jupyter/notebook/blob/0807fcd48a64d9ea712fd0db7e8dfbf40239bc66/ui-tests/test/drives.spec.ts#L81-L100) would fail. We recovered the [actual PR run](https://github.com/jupyter/notebook/actions/runs/47291185221) and inspected the detailed Playwright report.

1. Create a notebook before selecting a custom drive. The new page used the default path.
2. Click the custom tab, then open a folder in its listing and create a notebook. The page used the custom drive and subfolder.
3. Return to Files and create another notebook. The new page used the default path again.

The three path assertions passed in each browser on the first attempt. All eight drive results passed. This checks the new pages' URLs with a [second drive using the same server](https://github.com/jupyter/notebook/blob/0807fcd48a64d9ea712fd0db7e8dfbf40239bc66/ui-tests/test/labextensions/test-drive/static/remoteEntry.js#L31-L49). It does not verify writes on two independent backends. Other CI checks failed. The PR test merge, head and landed commit had the same Git tree. This is evidence about one source tree. It does not establish whether the reset remains necessary because the runs all included it.

**The release has a separate answer.** Between the merge and 7.7.0 the [minimum JupyterLab version changed](https://github.com/jupyter/notebook/compare/6bf27302054e308904059e8a62307a309a41e627...0807fcd48a64d9ea712fd0db7e8dfbf40239bc66) from 4.7.0b3 to 4.7.0. There was also a [tree-view focus change](https://github.com/jupyter/notebook/pull/8130). Neither change by itself proves a difference here. Io [pointed to the release run](https://github.com/lossyrob/commonbasis/pull/169#discussion_r5052088181). We retrieved the [new report](release.json) and verified all eight drive results again. They passed on the first attempt. The [workflow](https://github.com/jupyter/notebook/actions/runs/49343937342) built its own package on the tagged commit.

GitHub records release publication at 17:10:30 UTC on December 14. The two current-tab cases started at 17:12:00 and 17:12:04 UTC, according to the test report. These results could support a check after publication. They were unavailable at publication. We did not run the published wheel or measure when any client received it.

**The extra click matters.** The [original report](https://github.com/jupyter/notebook/issues/7210#issuecomment-1884394921) already distinguished clicking inside a browser first. The return to Files already tested a tab click alone. A specific next check is creating a folder immediately after switching to the custom tab, then repeating after clicking the listing. Compare selected tab, current tracker and actual destination. Another check would add a drive while a different one is selected. For removal, start with the existing first assertion. The fixture adds the custom drive last. Check whether the default still wins before any explicit selection with the reset disabled. These are test ideas. No failure on those paths is established here.

## One upstream issue, different decisions

[JupyterLite #2000](https://github.com/jupyterlite/jupyterlite/pull/2000) cited the same upstream issue when describing why its demo would keep a read-only site drive off. Its [schema](https://github.com/jupyterlite/jupyterlite/blob/c35ea2a5e23b0d35ee5b615b88dc35e910fb4c4f/packages/application-extension/schema/site-drive.json) defaults to disabled. The [plugin](https://github.com/jupyterlite/jupyterlite/blob/c35ea2a5e23b0d35ee5b615b88dc35e910fb4c4f/packages/application-extension/src/index.tsx#L126-L139) checks the setting and the [UI test](https://github.com/jupyterlite/jupyterlite/blob/c35ea2a5e23b0d35ee5b615b88dc35e910fb4c4f/ui-tests/test/kernels.spec.ts#L35-L94) opts in. A deployment can override the default. We did not inspect a live site. Passing Notebook's current-tab test supplies no reason to enable that demo.

The same public account proposed the Notebook changes and the JupyterLite feature. The links were already there. This is evidence for preserving the reason, scope and removal condition separately. It provides no comparison of notification systems or proof that another owner would have missed the distinction.
