# Did the passing test actually click the command?

[Period 13](../13.md) · [Recorded steps](menu.json) · [Optional archive check](menu.py)

**The release report shows the File menu opening in both browsers. It has no recorded click on the requested item.** The test then presses Enter and evaluates whether the page closed without asserting the answer. I would keep the question about tab and kernel behavior open even after this green run.

## What carried over

1. In the [2024 case](../../../replay/confirmation/README.md) a user had reported that cancelling shutdown closed the tab and left the kernel running. A draft restored a prompt. A maintainer wanted a setting.
2. A [second contributor](https://github.com/jupyter/notebook/pull/7784) credited that feedback. The maintainer [asked whether new tests were intended](https://github.com/jupyter/notebook/pull/7784#issuecomment-3656799416). The contributor [reported local checks and offered a regression test](https://github.com/jupyter/notebook/pull/7784#issuecomment-3656819553). An offer establishes neither a release condition nor a completed check.
3. [The April 2026 replacement](https://github.com/jupyter/notebook/pull/7894/files) named both predecessors. Its eight changed files were a schema, the command implementation and six menu screenshots. The [handler](https://github.com/jupyter/notebook/blob/2495d1bc49609db7147b454ad0c2dfaa294302b8/packages/notebook-extension/src/index.ts#L254-L299) starts with prompting on, returns on cancellation, then on acceptance requests kernel shutdown before closing the tab. An explicit setting can bypass the prompt. That is source evidence, without a run exercising each branch.
4. [The November upgrade](https://github.com/jupyter/notebook/pull/8129/files) added a keyboard shortcut test. That gives positive evidence for displaying and dismissing the dialog. It leaves a different question about the menu path.

## What the release actually checked

Compare the [April menu test](https://github.com/jupyter/notebook/blob/2495d1bc49609db7147b454ad0c2dfaa294302b8/ui-tests/test/notebook.spec.ts#L159-L177) with the [three neighboring release tests](https://github.com/jupyter/notebook/blob/0807fcd48a64d9ea712fd0db7e8dfbf40239bc66/ui-tests/test/notebook.spec.ts#L261-L333). The original 19 lines were unchanged. They look for `File>Close and Halt`. The [English command labels](https://github.com/jupyter/notebook/blob/0807fcd48a64d9ea712fd0db7e8dfbf40239bc66/packages/notebook-extension/src/index.ts#L284-L307) say “Close and Shut Down Notebook” with or without an ellipsis.

The tagged helper opens the [menu bar entry](https://github.com/jupyterlab/jupyterlab/blob/640b8aacb5044c2a0955b7b7aed76fd7cdd15196/galata/src/helpers/menu.ts#L228-L236) on line 233. The [exact label lookup](https://github.com/jupyterlab/jupyterlab/blob/640b8aacb5044c2a0955b7b7aed76fd7cdd15196/galata/src/helpers/menu.ts#L167-L178) returns null for zero matches. The [item click](https://github.com/jupyterlab/jupyterlab/blob/640b8aacb5044c2a0955b7b7aed76fd7cdd15196/galata/src/helpers/menu.ts#L290-L304) on line 302 runs only when the item exists.

| Test in [the release workflow](https://github.com/jupyter/notebook/actions/runs/49343937342) | Steps observed on the first attempt in both Chromium and Firefox |
| --- | --- |
| Close via File, line 261 | Click at helper line 233, wait, two item counts, Enter. No click at 302 and no top-level expectation step. Source ends with `expect(page.isClosed());` without a matcher. |
| Close via shortcut, line 281 | Control+Shift+Q, assert dialog text, Escape, assert zero dialogs. No assertion on the kernel or tab remaining open. |
| Toggle full width, line 304 | Two menu visits. Each recorded clicks at **both** helper lines 233 and 302. Class checks and a screenshot assertion were also recorded. |

All six results passed. The control shows the report could record an item click. The missing step and stale label together are consistent with a silent miss. We have no trace of which action Enter selected or the resulting kernel state. A browser failure, data loss and incomplete upstream testing would all go beyond the evidence.

**The useful follow-up is specific.** Can the owner show that the current menu command was reached, cancelling preserves both tab and kernel, accepting shuts down and closes the intended notebook, and deliberately disabling confirmation takes the chosen path? Preserve the shortcut check for what it does establish. We did not send a request upstream.

## Recheck

The factory reviewer suggested following the superseded proposal and independently inspected the release source and test report. The Driver checked GitHub history, both source trees and the same report. We looked for literal command IDs, labels, setting names, shutdown and tab closure references in test paths. Other test frameworks, indirect invocations, local checks and runtime translations could escape that search. We used the Galata versions in `ui-tests/yarn.lock`. The [earlier helper](https://github.com/jupyterlab/jupyterlab/blob/922f15068cf29d6371c7d94c5888df5b75b14bdc/galata/src/helpers/menu.ts) and the later one had identical file contents at the tags matching versions 5.6.0-alpha.4 and 5.7.0. The recorded file and line numbers agree. We did not inspect the installed package bytes.

The [existing release receipt](../../../replay/drives/release.json) identifies the report archive. It covers CI started around release time, with no guarantee the published wheel was exercised. The [offline test](../../../replay/test_menu_evidence.py) checks the extracted observations. With the original ZIP, run `python3 -B experiments/factory/periods/13/menu.py PATH_TO_ZIP`. The reader verifies its digest and CI identity and selects top-level helper calls, key presses and expectations in the three tests. No upstream code ran locally.
