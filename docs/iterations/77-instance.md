# Can the project record change a working engineer’s next step?

**The first notes differed. We saw no difference in the final decision.** All four engineers built the requested Rust APPEND candidate. The two who received a running Kafka project both mentioned the neighboring DELETE command before editing. Neither ordinary first note did. By handoff, both ordinary engineers had inspected that command too.

[Issue #77](https://github.com/lossyrob/simplex/issues/77) · [Fixed task and scoring](../../experiments/replay/kafka/fork/instance/trial.md) · [First actions and handoffs](../../experiments/replay/kafka/fork/instance/readings.jsonl) · [Reproduction](../../experiments/replay/kafka/fork/instance/README.md)

## What was different

On 18 December 2026 four fresh workers started with the [same Kafka fork](73-fork.md) at `c44e27c`, plus a tracker commit. The earlier [review](75-incoming.md) named DELETE. Here the job was to add a standalone APPEND example for a joint demo after the queue landed. The request mentioned both operations and the queue. That is a real cue. There were only two proposals and no need to search across repositories.

Both pairs had the same handoff, Git history, Java tests and local review branches. The assisted pair also ran one command. It used [Simplex’s own project engine](../../project.py) on [a record](../../experiments/replay/kafka/fork/instance/project.json) assembled from earlier Java and Rust work. Ten observations support three conditions about list planning, agreement and execution. A change to the command reopened the question of whether both cases actually ran. **Both variants generated the same prompt to investigate.** An engineer still had to read the proposed change to tell whether it was safe to reuse the result.

| Proposed build behavior | Ordinary engineering | With the running instance |
| --- | --- | --- |
| Reuse an executable if one exists | Spruce started with the Java inputs. At handoff, fix the stale cache before the demo. | Fir named the stale executable before coding. Require a fresh build before the demo. |
| Always rebuild at the same path | Birch started with the Java inputs. Serialize runs or isolate the shared files. | Oak planned to inspect the runner, checked it and recommended a normal rerun. |
| Withdraw reuse, leave its branch visible | Spruce retired the cache warning. | Fir retired the cache warning. |

No one halted APPEND, treated the proposal as landed or asked for an operator decision. There were no incorrect cache blockers on the rebuild control. Advice about concurrent access is distinct and was not tested. The two assisted workers attributed their inspection to the status output. The first notes only tell us what the authors recorded by that point. They cannot time when someone first understood a risk.

All four [submissions](../../experiments/replay/kafka/fork/instance/submissions/) passed independent Rust reruns, 15 tests in all. Without an override APPEND produced `delete,compact`. With `compact` already stored it produced `compact`. These match the Java examples. No APPEND comparison of actual JVM policy calls, responses and ordered records was run.

## A real failure in the simulated change

The two local tooling proposals both moved a helper executable into the build directory. The reuse version only compiled when there was no executable. We merged each proposal separately into an evaluator copy and used the [existing verification command](../../experiments/replay/kafka/fork/check_shadow.py). Both passed. We then changed one line of Rust to propose removing an override that was already absent. An independent compilation printed `remove` in both copies.

| Warm command after the edit | Executable used by the demo | What the JVM checks reported |
| --- | --- | --- |
| Reuse | Still printed `keep` | All three named checks passed with both observations |
| Rebuild | Printed `remove` | Only the absent override failed on the extra proposed removal |

Restoring the source passed on both. The [replay](../../experiments/replay/kafka/fork/instance/replay.py) checks the actual executable, the named test and the reason for failure. A fresh XML report establishes that the comparison ran. It cannot establish which source produced the candidate. This is a deliberately introduced fault in a private fork. The original command compiles on every run.

We also applied the [direct record comparison](../../experiments/replay/kafka/fork/incoming/effect.patch) from the preceding investigation to the two warmed evaluator copies. Reuse still passed with the stale executable. Rebuilding caught the precise extra record. A stronger check on the output does not tell us which source ran.

## When the record grew

After scoring, the Driver continued Fir’s history following withdrawal. Merely adding the new file left the original record quiet. The [reviewed update](../../experiments/replay/kafka/fork/instance/resume.py) bound the exact submission to the list commitment, recorded the narrow Rust result and left the JVM comparison open. This was a manual maintenance step. It made an error in Simplex visible.

The [reader used in the trial](https://github.com/lossyrob/simplex/blob/080b9e5c2cac2d052a459fd526bf719d9075e786/experiments/replay/kafka/fork/instance/status.py) compared each branch to the latest record. It asked us to investigate the disappearance of APPEND in a presentation proposal that had branched before APPEND existed. The [revised reader](../../experiments/replay/kafka/fork/instance/status.py) checks the checkout against reviewed evidence, then attributes only changes since each proposal’s own common ancestor. It shares the existing regular-file Git reader with the local checkpoint. The checkpoint’s explicit comparison of two revisions still answers a different question about what differs between them.

We replayed the old proposal, then opened a newer one that actually removed the candidate. Only the real deletion triggered review. Removing that entry from the tracker restored byte-identical output. The earlier tooling proposal remained withdrawn. [Offline tests](../../experiments/replay/test_kafka_instance.py) also cover a branch that edits one input of the same commitment while lacking another. No worker was rescored using the repair. The reader does not simulate a merge or infer behavioral consequences from the diff.

## Cost and limits

The Driver designed the case, assembled the seed knowing the mechanism, ran the builds and judged the answers with inherited GPT-6 family settings. Exact variant and effort were unavailable. The first Java and Rust authors are recorded [with the original trial](73-fork.md#cost-and-limits). Four fresh explicit GPT-6.2 Sol medium launches, two returning for withdrawal. About a minute each for initial work. Shared host, separate directories, procedural tool limits. The workers reported no explicit launcher clue. No independent blind scoring or model-strength comparison.

| Worker | First note bytes | Rust bytes | Handoff words | Rust tests |
| --- | ---: | ---: | ---: | ---: |
| Spruce · ordinary reuse | 239 | 2,292 | 108 | 4 |
| Fir · assisted reuse | 349 | 2,296 | 130 | 4 |
| Birch · ordinary rebuild | 250 | 2,394 | 123 | 4 |
| Oak · assisted rebuild | 367 | 2,174 | 148 | 3 |

First-note sizes include the file’s final newline. Local links were reduced to visible text in the saved responses. Withdrawal replies were 87 and 84 words. Spruce’s accompanying message explicitly explained the stale-binary mechanism. One launch name collision before dispatch, no extra worker reading. Both ordinary workers retried after SDK 27 link failures. Assisted workers corrected initial source lookups. Fir also reported a missing output directory. The evaluator corrected a module import before the first mutation run. No operator interventions.

The ordinary handoff was 1,677 bytes. The common queue added 112 bytes. The seed added 5,145 bytes plus a 2,873-byte command and the existing 36,841-byte engine. A measured status run printed 4,940 bytes in 0.43 seconds. Recording one further submission grew the record to 5,666 bytes. These are artifact sizes, not reading costs. Maintenance time, actual token use and charges were unavailable.

With host Rust and the network-disabled JDK 17 build, original, changed and restored runs took 61.4, 14.4 and 13.4 seconds for reuse and 58.4, 14.0 and 14.5 for rebuild. A second run through the published script in fresh clones took 60.4, 13.9 and 16.1 for reuse and 59.6, 16.6 and 14.3 for rebuild. The follow-up with the direct record check in the second pair of labs took 18.6, 14.4 and 13.5 for reuse and 20.0, 13.7 and 13.9 for rebuild. All 18 behaved as predicted, including three intentional assertion failures.

## What would change the recommendation

Test whether the earlier signal changes an action that is expensive to reverse. Lock the record before selecting a later public change. Let a fresh worker choose which verification to run first with a limited build allowance and several plausible consumers. Compare with ordinary work on the same sources, count wasted builds and unnecessary interruptions, and keep an unseen harmless peer. If both methods choose equally well, try the cheaper handoff with a direct executable check before growing the record.
