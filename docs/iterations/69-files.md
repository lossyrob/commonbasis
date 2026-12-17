# Starting from a file

## What the worker did

Before [#69](https://github.com/lossyrob/simplex/issues/69), a fresh worker starting with `check_reader.py` recommended leaving it alone. They found the [procedure](../design/observability.md#checking-a-reader-change), earlier PRs and the need to check both labels and destinations in Chrome. They reported about three local searches and five GitHub reads. No PR was open. They ran no browser check. A second look with `--source` on [a322596](https://github.com/lossyrob/simplex/tree/a322596e2e2b7765044567bbf6b9f01f6b5ac1d1) identified the monitored goal. The action stayed the same.

## What a local lookup adds

Run `python3 -B loop.py --source check_reader.py`. Follow each returned `passage` with `--passage`. The procedure describes the current browser check. The [earlier example](47-conditions.md) explains why the consequence of waiting could disappear. A hit tells us where to read. Neither passage establishes the current PR state.

We held the old checkout fixed and called each version of `project.source_work` on the same observations, scheduled tasks and empty intake. On the checker the indented JSON grew from 684 to 1,127 bytes, adding those two leads. The CLI can also lead to a copied example. A [quoted diff](27-uncovered.md) contains a relative link from a different directory. No dependency follows from that text.

- All 319 tracked paths retained their goals and recorded and outstanding tasks. The scan found 691 distinct passage and target pairs covering 222 tracked files and four other paths. Three name directories. The fourth is the copied example. All 275 distinct HTTPS targets returned identical results.
- Median time inside the lookup rose from about 0.1 to 36 ms over 323 names in one local run. This excludes startup and intake. The scan reads selected Markdown on demand. It adds no index.
- Three new tests failed against the old implementation, including one empty result that failed to unpack. All passed against the change. They exercise scope, changed and unavailable text, normalization, unversioned evidence, an unreadable destination and separation from incoming GitHub links.

## What had to be reviewed again

The whole-file observation on `project.py` sent two goals and one [previous answer](63-probes.md#what-else-could-pass) back for inspection. The heading check still held. In disposable copies of main and the proposed code, replacing the heading for `support` with the same line inside a tilde fence caused both lookups to warn and both checkpoints to stop after passing tests. Both intact versions passed the separate local Chrome check. Restoring just the guessed inline destination from [the earlier failure](67-receipts.md#test-the-protection-separately) gave two discrepancies in each.

This is a real cost for an unchanged conclusion. Any cheaper way to select reviews must still catch changes to shared helpers. The [research thread](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20494538) tracks the separate live handoff and what, if anything, changes the action.

The first worker used GPT-6.2 Sol medium by explicit launch with no inherited conversation. The same worker did the second reading. The coordinator used GPT-6.3 Astra xhigh per the Driver settings. Instructions limited access on a shared host. Search counts are estimates. We have no independent timing of the worker or measurement of tokens saved.
