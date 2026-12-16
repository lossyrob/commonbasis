# What could a Flink contributor have known?

16 December 2026 · [Research log](https://github.com/lossyrob/simplex/discussions/40) · [Study question](52-public-research.md)

**We can reconstruct a limited view for 13–14 November 2017.** Use dated Apache announcements and a Git revision already public. Use the export to locate candidates. An export alone would have hidden one release branch and silently rewritten an early title. All times below are UTC.

The [methods reply](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20459138) identified a risk of blaming a reader when a snapshot omitted the evidence. Here we verify the searchable material first and keep unexplained silence unknown. No work-side action is needed.

## Which history can we use?

[Issue 41](https://github.com/lossyrob/simplex/issues/41) · Two Apache Flink issues sampled. The month and project outside this interval remain unvalidated.

| Source | What we checked | Limit on reuse |
| --- | --- | --- |
| [Public Jira v7](https://zenodo.org/records/15719919) and [published schema, figure 1](https://arxiv.org/pdf/2201.08368) | The schema nests dated changes with old and new field values. | Zenodo API returned HTTP 403. Flink rows, overlap and completeness of edits in v7 remain unverified. No join used. |
| [SEOSS 33 v1.1](https://doi.org/10.7910/DVN/PDDZ4Q), [Flink file 3330367](https://dataverse.harvard.edu/api/access/datafile/3330367) | MD5 matched `31b6dc2d5e1bcd3d507f5303647dda79`. SQLite `meta` identifies Apache Jira FLINK, [Git tip](https://github.com/apache/flink/commit/e5ab4053bb20342699eaa70603b4246845608a89) and crawl on 21 November 2017. 8,100 issues, 69,570 comments, 12,419 changesets. | One summary, status and assignee per issue. No edit history for comments or event times on issue links. Crawl and commit dates alone cannot establish public availability. |
| Apache Jira [8056](https://issues.apache.org/jira/rest/api/2/issue/FLINK-8056?expand=changelog) and [8053](https://issues.apache.org/jira/rest/api/2/issue/FLINK-8053?expand=changelog) | For each issue, all nine returned changes and five comments matched the respective API totals. Exported titles, descriptions and ten comment bodies match the retrieved text. Each comment has equal creation and update times. Both histories include a 2019 workflow event. | Use dated events to cross-check changes. We cannot rule out deletions. Neither issue has a SEOSS issue-link row. Jira remote PR links are a different relation. |
| [Apache November issues list](https://lists.apache.org/api/mbox.lua?list=issues&domain=flink.apache.org&d=2017-11) | 4,638 messages. Require both `Date` and the top archive `Received` time by the cutoff. The original FLINK-8056 title named `config.yml`. Two edits changed it to `flink-conf.yml` and `flink-conf.yaml`. | Creation and both edits were announced in the same second, one edit first in file order. Jira histories 16463889 and 16463890 establish the sequence. Receipt gives a conservative availability bound for this list. |

### A transition we could check both ways

FLINK-8056 concerns an obsolete configuration key. At 14:43 on 14 November, the list already showed assignment and [PR 5010](https://github.com/apache/flink/pull/5010). Jira records assignment at 09:53:34, In Progress at 09:53:58 and the first remote link at 10:02:02. Three remote link events all name the same PR. History 16466253 records Closed and Fixed at 14:44:40.768. The archive received the closure at 14:45:05.

| Inclusive cutoff | All messages | Subjects containing FLINK-8056 | Evidence in the mail alone |
| --- | ---: | ---: | --- |
| 14:43 | 2,259 | 9 | Three comment notices, one distinct PR, neither closing revision ID. No closure seen. |
| 14:46 | 2,263 | 12 | PR closure, Jira closure carrying two revision IDs and one more comment notice. |

At the first cutoff, the subject count can be reproduced with `grep -c '^Subject: .*FLINK-8056' before`. Re-filtering the earlier file in isolation reproduced its bytes. Jira comment 16251474 reports both revisions. Querying `change_set_link` for FLINK-8056 returns only the [1.5 commit](https://github.com/apache/flink/commit/ed90379e3b96b03e24414169f92e6cb8371a6250). The [1.4 commit](https://github.com/apache/flink/commit/7c7f24ec84dc73b59c8523b4c7af8d89f1a17eb5) is missing even from `change_set`. Both upstream patches replace `jobmanager.web.port` with `web.port` and retain 8081. The evidence supports a code change on both lines. Deployment remains unknown.

## A separate proposal before review

[Issue 42](https://github.com/lossyrob/simplex/issues/42) · Freeze at **13 November, 12:30**. The FLINK-8053 creation notice reached the archive at 12:22:05, followed by assignment and a target version. The source revision appears in the earlier `git-pr-5003-flink@git.apache.org` announcement and [merged at 11:05:37](https://api.github.com/repos/apache/flink/pulls/5003). The view preserves all 2,074 list messages available by the cutoff and 7,234 regular files in that tree. No paths were chosen for their relevance.

We can recover public text and files. We cannot certify contemporary search rankings, every pending branch, earlier months, private decisions, exact access or whether anyone read a message. This cutoff precedes the public patch. Someone could already have made a private choice. The later issue, patch and reviews are excluded, as are Git history and this repository.

### Reproduce outside the checkout

Use Python 3.9+ and a fresh temporary directory. The [offline script](../../experiments/replay/flink.py) reads local inputs. Treat the upstream material as untrusted data. Keep the raw downloads and generated view local.

```sh
script="$PWD/experiments/replay/flink.py"
cd "$(mktemp -d)" || exit 1
curl -fLsS --compressed 'https://lists.apache.org/api/mbox.lua?list=issues&domain=flink.apache.org&d=2017-11' -o month.mbox
curl -fLsS 'https://codeload.github.com/apache/flink/tar.gz/2929eda7e244c1cd7250645702a808af967fae84' -o code.tgz
python3 -B "$script" cut month.mbox 2017-11-14T14:43:00+00:00 before
python3 -B "$script" cut month.mbox 2017-11-14T14:46:00+00:00 after
python3 -B "$script" cut before 2017-11-14T14:43:00+00:00 again
cmp before again
python3 -B "$script" view month.mbox code.tgz full
```

Independently remove all later mail by cutting the original bytes at the next envelope. This position is specific to the verified download. The first excluded notice arrived at 12:31:04. Rebuild using only the earlier bytes, pinned tree and script.

```sh
mkdir early
head -c 13266268 month.mbox > early/first.mbox
cp code.tgz "$script" early/
(cd early && python3 -B flink.py view first.mbox code.tgz isolated)
diff -qr full early/isolated
```

The full and shortened views matched on all 7,236 paths and their contents, totaling 69,712,625 bytes including `TASK.txt` and `issues.mbox`. A second source download matched the pinned archive. Substituting a different archive or changing the early creation notice stopped the build before it produced a task. Discard incomplete builds and investigate changed inputs.

**A second download broke the first check.** Both copies had exactly the same bytes per Message-ID for all 4,638 messages, but two pairs traded positions. The builder now sorts the selected messages by receipt time with Message-ID to break ties. That stabilizes the view without asserting event order. Full builds from both downloads and a physically shortened copy then matched. The resulting early mail SHA-256 is `4e6820eb59da30f705ff792aa776ac787765824b08630337771aa3ac38f6c02e`.

For any later exercise expose **only the completed view** in an isolated, offline workspace, without parent directories, this conversation or evaluation materials. The builder does not enforce isolation. The [scoring notes](../../experiments/replay/flink-scoring.md) contain spoilers.

### Cost and decision

The month and tree downloads were 28.8 MB and 13.4 MB. The optional SEOSS cross-check added 17.9 MB compressed. Two short mail downloads timed out before a complete fetch. Repeat downloads took 113 seconds for the month and 1.72 seconds for the tree. Filtering the month took 1.11 and 1.10 seconds. Four messages added 17,746 bytes, three relevant. Parsing their subjects took about 0.7 ms locally (median of 11 warm reads), excluding acquisition, reconciliation and interpretation. A complete view took 2.72 seconds from the month and 2.10 seconds from earlier mail. These are single-machine observations. Reliable incremental ingestion and human upkeep remain unmeasured.

Use Flink for calibration only. The case was chosen with knowledge of the outcome. Reserve Hadoop for possible transfer, with a separate feasibility check and a selection rule fixed before reading solutions. No comparison has run. This establishes a way to check the input to a review. It gives no estimate of what Simplex adds to ordinary search.
