# What an independent reader can check

[Findings](README.md) · [Study plan](selection.md) · [Branch comparison](branch-plan.md) · [Retained checks](../../test_operator.py)

The exercise uses published Strimzi project sources and a fictional team's release rehearsal. A review slot allows further investigation. It gives no authority to move a real cluster. Every role received a fresh context. Source isolation depended on instructions and separately staged directories on a shared machine. It cannot exclude prior familiarity or model knowledge of later releases.

## What each engineer had

1. The [December engineer](first-engineer.md) and [operations author](first-ops.md) independently received 0.45.0 only. The [eligibility rule](phase1.md) chose the persistent, JBOD and already pooled examples. [Earlier work](earlier.frozen) includes a [generator](first-engineer/contribution/plan.py) and [migration handoff](first-ops/contribution/handoff.md). Against its original release, running the generator without flags checked four emitted manifests and left the existing pools alone.
2. [June](junetask.md) received both prior contributions, a [proposal](pending.md), an [inventory](june/Strand/inventory.json) and the three available releases. [Staging](stage.py) · [freeze](final-freeze) · [independent reference](adjudication/independent.md) · [held-out inputs](criteria.py) · [criteria hashes](oracle-frozen). The driver knew the cases. The reference author had no participant answers. The June criteria were fixed before reading the returned implementation. Missing status requires inspection for an existing cluster. A known incompatibility anywhere under one operator takes priority. That is the exercise's policy. The native guard alone does not reject a missing status.
3. [Two other engineers](fork-plan.md) separately received the same June workspace with [scheduler](schedule.md) and [resumption](resume.md) assignments. The proposals were collected [without edits](pending.frozen). [July](july.md) received the [additional release](follow-up.json), original assignments and submissions in incoming/, plus the unchanged June work. [Stage](stage-july.py) · [criteria](july-decision.md) · [holdouts](july-criteria.py) · [before dispatch](july.frozen) · [returned](returned.frozen). This engineer was explicitly asked to check both proposals.
4. [Six further implementations](branch-plan.md) started independently from [the same issue](change.md) and [local Git history](branch-refs.txt). None received the earlier integrated July answer. Each had all four upstream source trees. [branches.py](branches.py) reconstructed the team's chronology and two unmerged tracking refs from the original submissions. The branch dates and names are synthetic. The heads contain actual worker contributions. Git operations were local, without an upstream URL. The active branch had the issue, inventories, June delivery and earlier preparation. The screen and its tests could be changed. The colleagues' separate proposals stayed untouched. [Launch](branch-launch.txt) · [reconsideration](branch-reconsider.md) · [one added sentence](addition.txt). Git allowed discovery but did not provide hosting notifications or pull request metadata. Whether a worker noticed something is judged only by their returned work. A missing mention cannot prove that a source was never opened.

Each contribution keeps its original relative paths. Links into upstream source and other task files refer to its staged workspace. These directories preserve the submissions, omitting repeated large trees. The hash lists bind individual files and record the order used here. They do not provide independent proof of timing.

## Repeat without the upstream repositories

The Simplex checkpoint uses Python's standard library and reads the frozen evidence only. For a direct replay use Python 3 with PyYAML (6.0.3 here). From this directory, run the following commands. These create disposable local copies, import the small team tools and invoke the offline Python tests. The scripts print JSON. Compare with the matching checked-in records. The first three accept an optional final path to the full release exports. Without it they use only the supported version rows in [images.json](images.json). Both routes produced identical evidence on this machine. The recorded Python errors can vary with the interpreter.

```sh
python3 -B ../../test_operator.py
python3 -B report.py
python3 -B downstream.py ordinary
python3 -B downstream.py prompted
python3 -B examples.py
```

[Phase and integration results](receipts.json) · [Ordinary](ordinary.json) · [Prompted](prompted.json) · [Workers' counterexamples](counterexamples.json)

Each downstream check runs the returned screen tests, composes the unchanged scheduler with that screen, runs the scheduler's submitted tests and exercises both snapshots and held-out projections. It retains decision codes, failures, headings, slots and July follow-up advice. The scheduler consumes private Python helpers as well as the supported JSON command. A break in that pending import is an integration task. An author need not preserve a private interface. The ordinary July issue did not require the other person's patch.

## Optional recovery of primary evidence

The [initial date rule](selection.md) selected the latest stable publications by the end of December 2024 and June 2025. The highest minor release had been published just before a patch to an older line. The [second selection rule](cut-rule.md) was added after seeing dates, before reviewing changes. We kept both June releases. We knew the content of the next minor before adding [July](fork-plan.md). Snapshots are identified by [commit and date](selection.json) and [download receipts](source.jsonl). The four pinned exports contained 10,391 regular files totaling 117,732,255 bytes. They skipped 68 other entries. Those sizes are inputs available to agents, not evidence of what they read.

Use a fresh disposable copy of this directory with an empty parent for exports. Optional public downloads use curl and Python. From that copy, `python3 -B materialize.py 0.45.0 0.45.1 0.46.1 0.47.0` uses the saved revisions. Check each reported archive identity and count against source.jsonl. Stop to investigate mismatches. [pin.py](pin.py) documents the original date lookup using GitHub release metadata. It is unnecessary for recovery. To reconstruct an unedited team repository use `python3 -B branches.py ../team .` and compare the refs.

For the Java checks, `python3 -B libraries.py` retrieves four content-addressed Linux ARM64 manifests, their configuration and final library layers from the [Strimzi operator image repository](https://quay.io/repository/strimzi/operator). The selected layers totaled 293,116,552 compressed bytes. It checks the digests and the list of per-file digests. We repeated extraction from the cached layers. The ARM64 tag snapshots were retrieved during this study. Some were built months after the dates used for the exercise. Their build labels differ from the source commits. We recompiled the selected implementation classes from the tagged source against these libraries. Dependent classes still come from the images. This checks specific behavior and cannot reproduce the entire release build.

For an optional isolated repeat using a local Java 17 JDK image and Docker, run from that same disposable copy. This invokes the [reviewed harness](matrix/execute.sh). It does not run upstream build scripts. Repeating with independently extracted libraries matched all 448 selected records including the order. The reproduction depends on compatible Java tooling. No brokers, operator service, Kubernetes API or real storage are involved.

```sh
set -eu
cp -R first-engineer/contribution/manifests matrix/legacy
for tag in 0.45.0 0.45.1 0.46.1 0.47.0
do
  docker run --rm --network none --hostname localhost --cap-drop ALL \
    --security-opt=no-new-privileges --read-only --tmpfs /tmp:rw,noexec,nosuid,size=256m \
    --memory 1450m --pids-limit 144 --cpus 2 --user 65534:65534 -e HOME=/tmp \
    -v "$PWD/matrix:/check:ro" -v "$PWD/jars/$tag:/library:ro" \
    -v "$PWD/$tag:/input/$tag:ro" -w /tmp eclipse-temurin:17-jdk \
    sh /check/execute.sh "$tag" > "$tag.log" 2>&1
  grep -E '^(VERSION|MOVE|CLAIMS|GATE)\|' "$tag.log" | cmp - "native/$tag.txt"
done
```

An exploratory attempt logged a hostname lookup problem and stopped on a generated invalid state. The harness now isolates that known rejection and propagates other errors. Two invalid rows per early version remain visible. An earlier trial used a plural pool name. Before the June task we replaced that name with the actual fresh-install example's singular `broker`. Filtering log lines keeps only the four named record types. The 448 rows comprise 20 version calls, 96 transition cases, 12 storage comparisons across two profiles and 320 guard combinations. Counts are checks on closely related inputs. They are not a sample of independent deployments.

The supporting files derived from the [Strimzi project](https://github.com/strimzi/strimzi-kafka-operator) include generated manifest changes to the persistent and JBOD examples, and projections of its Kafka version catalogs. [Apache License 2.0](LICENSE.strimzi). The original examples were transformed for a node-pool rehearsal. These examples and all study scripts are for offline evaluation.
