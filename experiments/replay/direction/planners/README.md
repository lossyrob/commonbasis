# Who caught the repetition?

[Task](job.md) · [Issue as supplied](issue.md) · [Prior criteria](purpose.md) · [Launch](launch.txt) · [Checksums](frozen)

At 09:56 UTC three fresh maintainers were asked for one actual research assignment, using the same disposable preview of five pending proposals. The title list in the task made relevant work much easier to find than an unannounced change in a large system. All three readers recognized the overlap between the Kafka comparison suggested by #83 and what #85 attempted. They proposed using an actual handoff to maintain the scheduler from #88. The pending study itself suggested following a warning to the other owner. This is a test of whether they could use the record. Their agreement does not establish independent discovery of an idea, much less superiority of any view.

| Reader | Material beyond repository and issue | What we used |
| --- | --- | --- |
| [Lake](Lake/update.md) | None | Keep the deployed caller unresolved, preserve June and compare the cost of an ordinary handoff. |
| [Fern](Fern/update.md) | Chronological log, 12,882 bytes | Check the consumer directly and keep the separate Cargo comparison closed. |
| [Tide](Tide/update.md) | Pilot board and project reading, 33,666 and 47,860 bytes | Carry May's warning to the scheduler, check both targets and preserve the need to identify the extra namespace's operator. |

All contributions are original proposals, with links relative to each worker's temporary repo/ directory. The working board, raw activity stream and project reading remain local. The digests identify the offered files. They cannot reconstruct those private operating views. The live implementation wait remained the coordinator's responsibility. Extra materials did not change the main assignment in these attempts.

The coordinator used the readings to [update the real issue](https://github.com/lossyrob/simplex/issues/84#issuecomment-7865014128) and [run the selected repair comparison](https://github.com/lossyrob/simplex/blob/c48bbcb/experiments/replay/historical/operator/repair/README.md). Both recipients repaired the consumer. The project could take a step through a handoff, with manual coordination and no service, even though the unamended preview would have repeated a task.

Readers used separate contexts and explicitly launched `gpt-6.2-sol` medium. The coordinator judged the returned work and posted the correction using the inherited GPT-6 family session, exact settings unknown. The three drafts were returned within about two elapsed minutes with parallel execution. Input sizes, wall time and model tokens are different costs. We have no per-agent usage figures.

## Check the link and the interpretation separately

[Compared with main](main-combined.txt) · [Compared with #83](pr83-combined.txt) · [In-memory replay](../compare.py) · [Observations](../comparison.json)

The checkpoint and the comparison against #83 did their jobs. No recorded basis for the caller goal had changed. Its 75 references did not include the new evidence about named callers in #85. Three other citations to #85 were attached to a different goal. A recommendation can become outdated when an additional source exists even if every previously attached statement remains accurate.

A local replay links the caller study and broker receipts, then records an interpretation limiting the new conclusion to the named callers. Merely adding both references leaves the old action visible. Recording the interpretation changes it. Checking that state against a preview without #85 reopens the two new sources for this goal. With only the original links, withdrawing #85 had changed three observations elsewhere without affecting this goal. No new project schema or acceptance rule was needed for this test.

The narrower interpretation was entered by hand. The replay shows what happens *after* a maintainer discovers the relationship. It does not discover that the caller comparison belongs there. The correction lives on the pilot issue. The in-memory edits did not change main or any pending plan.

### Recreate the inputs

Use a local repository containing these exact commits, in two fresh directories outside the repository. The initial #88 head was frozen before the later repair run. The comparison program reads the exports and runs the existing project and schedule code from its own checkout. It writes its result to standard output. The Git commands write temporary objects and an export on disk. They do not update any branch.

```sh
set -e
base=974bbd3a534437640ee4fc5367a7419eedb0feca
offsets=bc525474bb2342a170c5d321e67109be0e84374c
caller=b5498dd2f5ec740493a10caad3227af15f06a2ad
django=1d33953d65d23fd111adb06070294aa5882a0a90
cargo=3baa8bb2d75edacd4c3d4bba68e736476db72e32
operator=f5ac5829904069192fc986c20d6c7bd7bd144425
tree=$(git merge-tree --write-tree "$offsets" "$django")
study=$(mktemp -d)
mkdir "$study/full" "$study/no-callers"
for out in "$study/full" "$study/no-callers"
do
  git archive "$tree" | tar -x -C "$out"
  if [ "$out" = "$study/full" ]
  then
    git diff --binary "$base" "$caller" | (cd "$out" && git apply -)
  fi
  for rev in "$cargo" "$operator"
  do
    git diff --binary "$base" "$rev" | (cd "$out" && git apply -)
  done
done
python3 -B experiments/replay/direction/compare.py "$study/full" "$study/no-callers"
```

The full preview checkpoint ran 331 tests including seven Git-specific skips. The one without #85 ran 319 with the same seven skips. The two previews supply alternative evidence for a fixed record. The second case is a counterfactual. Nobody withdrew the proposal. The full proposal remained separate from the accepted project throughout the reading.
