# An alert can go stale before someone acts

[Public comment](https://github.com/lossyrob/simplex/pull/121#issuecomment-7985730950) · [Observed edits and replay](scope.json) · [Offline arithmetic](verify.py)

After [#125](https://github.com/lossyrob/simplex/pull/125) merged, a watcher flagged the earlier base in a readiness note. At 10:31:47 UTC that reading was still accurate. At 10:31:56 the owner updated the **same comment**. When we looked again, the new scope matched our local combined tree. Requesting a second recheck would have duplicated the owner's work.

We had also checked this combination ourselves. The later cases make a better comparison for effort. After [#127](https://github.com/lossyrob/simplex/pull/127) and [#129](https://github.com/lossyrob/simplex/pull/129) the same note changed after 151 and 179 seconds respectively (10:47:04 to 10:49:35 and 11:02:02 to 11:05:01 UTC). We compared its new tree ID using Git. We sent no reminders and did not repeat the suites for those two checks.

A later live case shows why the original five timings are a poor basis for a rule. At 11:39:14 the note still named the main from #129. Three research merges had landed. At 11:41:05 the note covered the combined result through #130. The tree was `ab4125c16b71362bdeb5be198c6886942768d983`, matching our local comparison. That was 463 seconds after the first of those merges (#131 at 11:33:22) and 126 seconds after the last (#130 at 11:38:59). No need to request three corrections. This is a further observation, outside the replay.

The Driver's local comparison originally noticed new comment IDs alone. We changed the comparison to also notice changed text and disappeared records in the returned page. This check applies to the data actually returned. The separate watcher already considered updates. We saw no evidence that it failed. A notification alone cannot establish that the owner has acted.

## Did that timing generalize?

We reconstructed a two-hour window beginning 08:36:22 UTC on December 23, 2026 using GitHub's `mergedAt` for the main changes and the public comment's edit history. The six archived main times each fall one second after the corresponding Git committer time. Use the archived GitHub times to reproduce the counts below. We used the same GitHub clock for the later live examples above. The candidate stayed at `351cb271fc09a9f853a070151e75f02646d0c60e`. We recorded the edit naming each new main, not when the owner started work. The current text can change again. The archive retains the dated identifiers.

| Main change | Latest comment scope updated after | Two minutes later | Five minutes later |
| --- | ---: | --- | --- |
| #122 | 175 s | Earlier base | Current |
| #123 | 293 s | Earlier base | Current |
| #124 | 178 s | Earlier base | Current |
| #126 | 268 s | Earlier base | Current |
| #125 | 288 s | Earlier base | Current |

The first record in the archive pairs the initial #120 base with the starting note. It is outside these five intervals. We selected the two checkpoints **after** seeing the durations. Five minutes would have worked in this sample. A decision due in 90 seconds or an owner who never returns changes the tradeoff.

**One timed reconstruction.** We ran the window at twice real speed for an hour. In a local SQLite fixture with the proposed #121 CLI, a claim about the current base and one about the checked scope each changed with the corresponding real record. The latter linked to the exact former revision. Every arrival became a receipt plus a synthetic publication. Readers used the bounded return prototype, cross-checked against a full view. This supplied the relationship and deliberately omitted time to discover, fetch, interpret and publish the source.

| Strategy | Reads | CLI calls | Scope mismatches seen |
| --- | ---: | ---: | ---: |
| On every change plus both follow-up times | 20 | 90 | 10 |
| On main changes alone, ignoring edits as a trigger | 5 | 30 | 5 |
| Every half hour on the hour and half hour | 4 | 20 | 1 |
| Separate reader two minutes after each scheduled read | 4 | 20 | 0 |

The main-only reader could see earlier corrections on its next wake. Its last saved state still reported an old base until the excluded audit. The earlier periodic reader saw the old scope at 10:30. Two minutes later it was current. That second periodic reader checked all four times, including three already quiet cases. Neither reader was an agent deciding whether to contact someone.

At each main change we separately combined the candidate with that main in two disposable checkouts, using `core.autocrlf=input` and `true`. The starting pair ran before the timed replay. The paired jobs ran concurrently with one another, outside the delay calculation. The tree IDs and test counts agreed across checkout settings and the project checkpoints passed. These are Python checks of the combination. They cannot establish full native CI or merge authority. The paired work is a cost probe. The readiness note drove the simulated scope, independently of the local tests.

**Change the clock.** For each of 1,800 possible whole-second phases, calculate four half-hour readings over the window. Across all phases, 1,102 saw no mismatch. The others saw 1,202 mismatched readings in total. Rechecking the same pair two minutes later still left 602 mismatches. Omitting the last owner edit would have left the final pair unresolved through the end. No universal silence interval follows from the four actual clock readings.

**What to retain.** Track the exact pair and source, what the owner is doing and when an answer matters. Recheck the current text before asking again. A quiet interval neither dismisses a still-open check nor authorizes using an older result. Reading one updated comment was enough to avoid a repeat request here. The experiment does not show an advantage over a good ordinary watcher.

Run `python3 -B verify.py` here for the calculations. The four closing audits are excluded from the table. The recorded reads include process counts, output sizes, wall seconds from the start of the accelerated run and simulated due seconds. They omit setup, writes, the earlier untimed dry run and real GitHub traffic. The post-window examples were live observations, separate from the replay. No agent or live project was evaluated by the timed reconstruction.
