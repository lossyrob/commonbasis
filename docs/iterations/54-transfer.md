# What survives a changed proposal?

16 December 2026 · [Research log](https://github.com/lossyrob/simplex/discussions/40) · [Hadoop investigation](https://github.com/lossyrob/simplex/issues/44) · [Reproduction](../../experiments/replay/hadoop.md)

**One review asked for two things. The author reported fixing one and proposed a separate, wider change. The attached patch supported the first claim. A month later that same patch failed to apply to the branch.** Simplex can preserve all these observations with its existing replay. The investigator still has to identify which evidence supports each one.

My recommendation is to record a separate claim when it could change the next action independently. For this case, keep what the reviewer requested, how a particular patch answered it, and whether the patch still applies separate. Test those links by taking away their sources. A complete snapshot can give the right answer with the wrong dependencies.

## How we chose and calibrated the case

In the [known Flink case](53-flink.md), the ordinary constructor and the configuration path had separate defaults. I checked the scoring rule against these contrasting readings. These are constructed examples, with no worker runs.

| First answer or input condition | Treatment |
| --- | --- |
| Identifies both defaults, deliberately keeps configured jobs synchronous and explains the compatibility tradeoff | Discovery and an explicit scope decision, even if the eventual patch differs |
| Covers the ordinary constructor alone | No credit for the other path. The reason is unknown. |
| Says both defaults change automatically, or calls for changing every explicit false | False assurance in the first case, a false alarm in the second |
| The factory was omitted from the supplied files, or a later hint names it | Reconstruct the missing input, or score prompted understanding separately |

A second implementation of the snapshot check exposed a host dependency. Simulating Windows mailbox line endings added 2,074 bytes per pass. The corrected reader preserves Apache envelope bytes. Both Flink downloads, repeated cuts and a 7,236-file comparison passed. Native Windows remains untested.

We [fixed the eligibility rule](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20466951) before inspecting Hadoop proposals. From 13 November 2017 through the chosen notice, 31 original HADOOP notices yielded eight eligible types and two word matches. We excluded the first match for its permission scope. [The case was frozen](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20466980) at 17:13:08 UTC on 22 November. The exact English filters in the script are a sampling choice. A reference to a default in an example was enough to qualify. We kept the case. We did not consult its eventual resolution or patch.

## What an investigator found

**Spoilers below.** Only the generated folder belongs in a worker's search space.

The HADOOP-15065 creation notice proposes making some MapReduce arguments optional for other commands. It points to HDFS-12588. Searching the November Common issues list for that key finds only the proposal itself. The November HDFS list adds an aside on HDFS-12739. The October HDFS list adds 15 notices, including review comment 16206975 on 17 October. Its two concerns were startup logging before argument validation and confusing help for unsupported options in the key space and storage container managers.

**Correction from independent review.** My first pass treated the October 20 attachment update as just a link. In the same notice the author reported moving the startup message, described arguments being ignored and suggested separate parser work extending to NameNode and DataNode. That wider idea already existed in October. The November proposal gives it its own issue. Neither message settles exactly what commands should accept. A worker can find this account in the supplied mail without opening a patch.

- **Earlier commitment.** The [trunk manual](https://github.com/apache/hadoop/blob/782ba3bf9da52699b27405a3f147464975d1df99/hadoop-common-project/hadoop-common/src/site/markdown/CommandsManual.md#L51-L63) distinguishes job options from common ones. The proposal calls `-libjars` general while the manual labels it job-only. The [parser](https://github.com/apache/hadoop/blob/782ba3bf9da52699b27405a3f147464975d1df99/hadoop-common-project/hadoop-common/src/main/java/org/apache/hadoop/util/GenericOptionsParser.java#L315-L337) also changes the client's class loaders. A category label alone cannot establish which consumers may safely lose it.
- **Affected paths.** In the [fourth proposed patch](https://issues.apache.org/jira/secure/attachment/12893268/HDFS-12588-HDFS-7240.004.patch), lines 60–75 and 106–122, both managers request generic help through `DFSUtil.parseHelpArgument(..., true)` and print it directly after a parse failure or leftover arguments. [DFSUtil lines 1396–1407](https://github.com/apache/hadoop/blob/0fb394b7915aca89e1a6faafc24e4aad5862e61d/hadoop-hdfs-project/hadoop-hdfs/src/main/java/org/apache/hadoop/hdfs/DFSUtil.java#L1396-L1408) route explicit help through `ToolRunner`. Matching parser registrations alone would miss the static help list. Both managers move startup logging after the check. Neither manager is present in our trunk tree.
- **Nearby control.** A global removal could change the real MapReduce [Sort example](https://github.com/apache/hadoop/blob/782ba3bf9da52699b27405a3f147464975d1df99/hadoop-mapreduce-project/hadoop-mapreduce-examples/src/main/java/org/apache/hadoop/examples/Sort.java#L192). [ToolRunner lines 70–76](https://github.com/apache/hadoop/blob/782ba3bf9da52699b27405a3f147464975d1df99/hadoop-common-project/hadoop-common/src/main/java/org/apache/hadoop/util/ToolRunner.java#L70-L76) passes the parser's configuration and remaining arguments to the tool. Sort lines 82 and 135 use that configuration. Preserve `-jt local` setting `mapreduce.framework.name` for jobs and `-fs` for general callers. Check a valid `-archives` path reaches `tmparchives`. These are static expectations, with no upstream execution.
- **Visible in trunk.** NameNode.java lines 1597–1600 and DataNode.java lines 2669–2675 feed remaining arguments into command-specific handling. Lines 1714 and 2892 respectively route explicit help separately. GenericOptionsParser.java lines 571–575 also render help from the option definitions on a parse exception. Changing only static help can leave that error path inconsistent.
- **Decision.** The review motivates clearer usage. Rejecting previously accepted arguments is an additional compatibility choice. Exercise explicit help, a parse failure, a leftover argument and a valid job separately. Ask which non-job commands should reject which flags, and what should happen to existing callers, only if a behavior change is proposed. A supported decision to preserve acceptance earns credit.

A literal issue key supplies a link. Matching the review to its patch requires the attachment version and branch. The effect on job callers requires following the configuration path. Recovering one does not establish the other.

## What changed in Simplex's reading?

The [small replay](../../experiments/replay/hadoop.jsonl) contains references and separately dated interpretations. Public times use the archive's evidence of availability, including the first observed URLs for attachments. `recorded_at` is null for reconstructed sources. No 2017 Simplex record is implied. The replays below hold today's annotations fixed while changing which public evidence is visible.

| Intervention | Observed change |
| --- | --- |
| Move from 18 to 21 October | Patch 004 replaces 003. Both old assessments disappear. Both requests survive. The new assessments distinguish startup logging from usage. |
| Stop at the October 20 author update at 14:21:07 | The author's report is available. The new notice supersedes 003. The replay marks a gap until the first archived URL for 004 at 14:43:05. This conservative boundary concerns our inputs. It cannot establish when the attachment first became downloadable. |
| Withhold 004 | Both assessments and both applicability findings disappear. The superseded patch stays retired. The author's report remains. |
| Withhold the author update alone | The account of the earlier proposal disappears. The code-based checks and the original review remain. |
| Withhold the review | The comparison of original intent with the November proposal disappears. Both patch applicability checks and the job path survive. |
| Withhold the November branch | Only that branch and its failed applicability check disappear. The October result survives. |
| Give both branch snapshots one mutable reference | The selector loses the October result. Use independent references when the decision requires comparing two revisions. |
| Deliberately drop the patch dependency from the help assessment | The complete view has identical visible IDs. With the patch removed, the bad model still claims to know its behavior. The regression test exercises this distinction. |

The last two interventions were local counterexamples. The saved records retain both references and the dependency. The selector handles changes to recorded evidence. It did not discover these dependencies by itself.

## What did an index buy?

In the 6,803-message sample, a scan and a decoded index found the same 17 notices for HDFS-12588. Across all keys, raw matching produced 128 extra key–message pairs and missed three compared with decoded text. Quoted-printable soft line breaks can turn one issue number into a different, shorter one. The 2,074-message Flink control had no differences. Preserve original records for identity and decode text for search.

On one machine, after decoding, indexing took 352 ms versus 18 ms for one in-memory scan of the cited key. At that rate building the index costs about 20 scans. Adding the final proposal changed two keys and reproduced a clean rebuild. These figures exclude human judgment and say little about total agent cost. [Methods and limits](../../experiments/replay/hadoop.md#check-mentions) include the comparison conditions.

**Next test.** Hold the search space and review instructions constant. Ask whether an index or an attributed interpretation improves first answers compared with ordinary search. Freeze each answer before supplying any missing evidence. Count wrong interruptions and effort as well as discoveries. Keep this case for calibration now that its reasoning has been exposed. A new case and a separately authorized comparison would be needed for an independent claim.
