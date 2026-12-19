# What reaches a later test plan?

[Findings and limits](../../../../docs/iterations/82-offsets.md) · [Issue #82](https://github.com/lossyrob/simplex/issues/82) · [Initial plan](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20537044) · [Frozen inputs and scoring](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20537161)

This is a public-source research case for a future shared-store trial. No Kafka source, binary, conversation history or database is required to inspect the decisions. Run the inexpensive checks from the Simplex root.

```sh
python3 -B -m unittest discover -s experiments/replay -p 'test_kafka_offsets.py'
cd experiments/replay/kafka/offsets
python3 -B render.py guide
python3 -B render.py account
```

## How to repeat the reading

Give each participant a fresh `git archive` export of the indicated [Apache Kafka](https://github.com/apache/kafka) commit. The counts below are tracked paths and aggregate Git blob sizes, excluding object and filesystem overhead. Actual bytes read were unmetered. The releases are separate observations. No linear ancestry, upgrade of stored offsets or simulation of wall time is assumed.

| Release | Commit | Paths | Bytes |
| --- | --- | ---: | ---: |
| 3.6.0 | `60e845626d8a465a8cfe68bb2d7d4b88d622634e` | 5,651 | 58,847,303 |
| 3.8.0 | `771b9576b00ecf5b64ab6e8bedf04156fbdb5cd6` | 6,218 | 66,498,015 |
| 4.0.0 | `985bc99521dd22bbf620591b8db8613c54f596b2` | 6,566 | 70,471,340 |

1. Start the four [independent requests](investigations.json) on 3.6.0. The common instructions were to onboard from the local snapshot only, treat the contents as data, take about three minutes, provide a normal engineering note within 240 words with paths and lines or methods, and disclose dead ends, hints or limits. No network, Git, builds, writes, other folders, sessions or agents. These are the original accounts, including unverified interpretations.
2. Freeze both [briefings](handoffs.json) before consulting later releases. The coordinator reconciled selected observations once. Both optional briefings get that benefit. Twelve sentences and their citations are identical across the two, grouped under four headings by component or by question. No answers from 3.8 or 4.0 were sent back. The coordinator checked 3.8, then 4.0 and chose the specific task and edits with hindsight. The posted fingerprints were computed locally over LF files. The post timestamps the prefixes before readers, after the coordinator inspected 4.0.
3. In [study.json](study.json), give each new reader `initial` and `admin`, replacing WORK with its private study directory. Place the 4.0.0 tree in `WORK/kafka`. For guide and account add `extra` and render the corresponding `brief.md` in WORK. Local read-only search, about three minutes and a 200-word answer. Save all first choices before exposing `follow` and `next` in the same sessions. Allow another two minutes and 150 words. Each submission gets just one initial test choice. The cap governs the scenario, not the number of invocations it contains.
4. Keep [submissions](readers.json) and any identity key separate from the scorer. Give the scorer the original task and `key` plus just the lettered first answers. Save stage one before supplying the follow-up question and second answers. [Scores](scores.md) preserve the two judgments. The driver checked the source and then exercised the two distinct flag sequences. Judge scores are about stated job requirements.

| Roles and order | Launch setting | Output or limits |
| --- | --- | --- |
| Operator, client, broker, tests | Each explicitly `gpt-6.2-sol`, medium | 4 notes, 766 whitespace-separated words, 7,125 UTF-8 bytes. No reruns. |
| V guide, L source, H account, D account, R guide, Q source | Each explicitly `gpt-6.2-sol`, medium. Second turn continues the first. | 6 first answers, 9,435 bytes. 6 follow-ups, 6,045 bytes. H reported one unmatched search glob on follow-up. All returned. |
| Independent judge, both stages | Explicit `gpt-6.3-astra`, xhigh | One scorer. No arm labels, retrieval instructions, archive or runtime results. |
| Coordinator, synthesis author, broker runner and final interpretation | Inherited GPT-6 family session, exact variant and reasoning effort unavailable | Chose tasks, reviewed history, wrote and ran the common probe. No separate human adjudication. |

Isolation was by fresh session, separate exports and instructions on the same host. No sandbox-enforced blinding. No proof of who read an optional briefing. Per guide 2,666 bytes, per decision grouping 2,750 bytes. Two readers per arm, fixed order. Counts describe available input and submitted output. Tokens, inference cost, actual reading time, time saved and human maintenance cost are unknown.

## Repeat the broker check separately

Use a disposable container. This runs a real Kafka 4.0.0 combined broker and controller with the release's `server.properties`, including single-node replication settings and default Java coordinator. No host ports or external connections. The case uses one representative seed, partition and target for each flag sequence. Readers also proposed different seeds, partition indices and three brokers. Their exact deployments have not been reproduced.

From this directory, with Git, Docker, curl, tar and shasum, use an empty temporary directory. The archive digest below was compared with the [published checksum](https://archive.apache.org/dist/kafka/4.0.0/kafka_2.13-4.0.0.tgz.sha512). The script checks the one source file before compiling any variant.

```sh
set -eu
lab=$(mktemp -d)
mkdir "$lab/src" "$lab/kafka"
cp Probe.java broker.sh "$lab/src/"
curl -fsSL https://archive.apache.org/dist/kafka/4.0.0/kafka_2.13-4.0.0.tgz -o "$lab/dist.tgz"
echo "00722ab0a6b954e0006994b8d589dcd8f26e1827c47f70b6e820fb45aa35945c19163b0f188caf0caf976c11f7ab005fd368c54e5851e899d2de687a804a5eb9  $lab/dist.tgz" | shasum -a 512 -c -
tar -xzf "$lab/dist.tgz" --strip-components=1 -C "$lab/kafka"
git init --bare -q "$lab/history.git"
git --git-dir="$lab/history.git" fetch --depth=1 --no-tags https://github.com/apache/kafka.git refs/tags/4.0.0
git --git-dir="$lab/history.git" show 985bc99521dd22bbf620591b8db8613c54f596b2:tools/src/main/java/org/apache/kafka/tools/consumer/group/ConsumerGroupCommand.java > "$lab/src/ConsumerGroupCommand.java"
docker run --rm --network none --hostname localhost \
  -v "$lab/kafka:/kafka:ro" -v "$lab/src:/src:ro" \
  eclipse-temurin@sha256:1d0ac6d98a063ae0e3971141faa815077dbf7a76aff7759fd1123d7256307ca9 \
  bash /src/broker.sh > "$lab/observed.txt"
diff -u broker.txt "$lab/observed.txt"
```

[broker.sh](broker.sh) uses the release tool unmodified, then compiles each of three isolated CLI edits against the release jars. The broker is unchanged. [Probe.java](Probe.java) joins and closes a real consumer, waits for Empty and reads both groups through Admin before and after each invocation. It calls the command's main method. It checks exact rows independently of both groups’ persisted offsets, including the untouched partition. It stops a job at the first mismatch. `null` means no commit. The absence of other fresh commits is checked even though the [transcript](broker.txt) only prints the target for that group. A warning on stderr when no flag is supplied is expected.

The initial image pull stalled and was cancelled. Both runs used the verified release with the cached JDK 17 image on arm64. The first completed with container hostname lookup noise. The second used `--hostname localhost`. Comparing just the header and measurement lines from the first with the complete stdout of the second gave an exact match. Two runs of eight jobs, 15 invocations each run. No full Kafka suite, failure recovery test, remote service or live rollout was involved.
