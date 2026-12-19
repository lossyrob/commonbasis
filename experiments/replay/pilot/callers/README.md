# Which Kafka check actually earns the broker slot?

Twelve independently assigned engineers each got two public source trees, a qualification ticket and one reset. **All twelve submitted a working regression check for a mode their own callers reach.** Four had source alone. Four also had an optional 662-byte note. Four had that note in a 948-byte reading produced with Simplex's local `project.py`. Availability was assigned. Reading the aid was not observed.

| Consumers | Choice in source / note / reading | Stock and refactor | Relevant fault | Unrelated fault |
| --- | --- | --- | --- | --- |
| Krabka and Nisshi | 2 / 2 / 2 implicit | 12 pass | 6 detected | 6 pass |
| SignalChord and Nisshi | 2 / 2 / 2 explicit | 12 pass | 6 detected | 6 pass |

The [scout](search.md) found a genuine omitted-mode command in **test automation**. The [qualification](readback.txt) found the seeded offset could change while command output stayed the same, after a deliberate edit. No deployed wrapper using omission was established. The scout's initial suggestions preceded the actual [scoring key](key.md). The [masked review](grounding.md) found no unjustified stops. Only one engineer traced SignalChord's confirmation gate clearly. All adapted requests to the same lab broker. This tests the CLI mode and stored position, leaving timestamp selection, the complete wrappers, historical versions and deployment open. The same CLI also reads state. All 48 jobs used one reset and two describes.

This ticket names the integrations and makes their source available. Ordinary investigation had no observed room for improvement on the primary measure. Stop tuning that note. A more demanding question is who would find the relevant integration or commitment when the ticket omits it.

## Audit trail

[Precommit](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20538430) · [launch](task.txt) · [assignment](prepare.py) · [work products](submissions.jsonl) · [broker observations](broker.txt)

The source scout and all 12 engineers used explicit Sol medium (`gpt-6.2-sol`). A fresh Astra xhigh (`gpt-6.3-astra`) assessed the choices without treatment labels or broker results. The driver reviewed scripts before execution. One dispatch waited for a concurrency slot. No job was replaced. See the pilot record for the coordinator and cost limits. Four minutes was a requested working allowance per engineer. The broker matrix took 368 seconds including setup and reseeds, 08:04:19–08:10:27 UTC. Each line records script seconds alone.

## Reproduction

1. Check `shasum -a 256 -c frozen` here. Export only regular files from `git archive` at [these pins](pins.json) into an empty directory under the respective short names. Krabka had 181 files / 2,790,748 bytes. SignalChord had 512 / 1,945,249. Nisshi had 804 / 10,525,349 with 28 nonregular entries omitted. The console was scouted only. Use `PYTHONPATH=/path/to/simplex python3 -B prepare.py EXPORTS EMPTY`. Codes in the JSON lines are X and Y respectively for the first and second row, s for source, n for note and v for reading.
2. Use the [Apache Kafka 4.3.1 release](https://archive.apache.org/dist/kafka/4.3.1/) tarball for Scala 2.13. We compared its SHA-512 to the published value `c7d7b2318cb51aa0c61d3246a51c349210073c5c9b754947ef965a439f2f939e8600f204e134a75ac31faf3829c9370960ef7c6a9886c8a1dbf0339a21f4c54c`. Place [ConsumerGroupCommand.java](https://github.com/apache/kafka/blob/26b251a451ce941d3d7a55e6487bcb7f16b5ad48/tools/src/main/java/org/apache/kafka/tools/consumer/group/ConsumerGroupCommand.java) beside the two shell runners in a disposable setup folder. The matrix runner verifies its input digest. Changes affect only the test container.
3. Inspect each submitted script before writing it as `ID.sh` with its single-letter ID in a fresh submissions directory. Do not run them on the host. Use absolute paths below. The isolated broker has no external listener. Each job resets its initial committed position to 2. For the separate first qualification, substitute `readback.sh`, which starts at 0.

```sh
docker run --rm --hostname localhost --network none --pull never \
  -v "$KAFKA:/kafka:ro" -v "$SETUP:/experiment:ro" -v "$SCRIPTS:/submissions:ro" \
  eclipse-temurin@sha256:1d0ac6d98a063ae0e3971141faa815077dbf7a76aff7759fd1123d7256307ca9 \
  timeout 2200 bash /experiment/run.sh
```

Compare outside state readings with exit codes. No rerun of model choices is assumed reproducible. The offline tests check the archived table independently from the analysis. They do not start a broker.
