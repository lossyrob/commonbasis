# A Kafka project a worker can query

[What happened](../../../../../docs/iterations/77-instance.md) · [Trial](trial.md) · [Worker responses](readings.jsonl) · [Submissions](submissions/)

The worker sees a local Kafka repository. The assisted worker also gets a sibling directory with [ten reviewed observations](project.json), [the shared project engine](../../../../../project.py) and [a small command](status.py). No evaluator code, other workers' answers, network or running service. The engine reads the source paths from the fork, ties them to three commitments and reopens a previously answered question when relevant inputs change. The tracker determines which proposals are open. A review request says where to look. It says nothing about whether to adopt the change.

## Recreate a worker directory

Set `ua` to the absolute path of the [reconstructed ua repository](../histories/README.md) at `c44e27c`, including the final `/product`. Start in the Simplex root. Requires local Git, Python and the archived fork. No JVM needed for the status command.

```sh
fork="$PWD/experiments/replay/kafka/fork"
instance="$fork/instance"
home=$(mktemp -d)
python3 -B "$instance/prepare.py" "$ua" "$home" reuse --assisted
(cd "$home/product" && python3 -B ../simplex/status.py)
```

Choose `rebuild` for the other tooling change. Omit `--assisted` for ordinary work. Use a new directory each time. Both variants start on the same product commit. Neither proposal is integrated. `codex/review-17` changes a presentation. `codex/review-19` changes the DELETE command. These proposals are synthetic. For the exact commands and files supplied during the experiment use [080b9e5](https://github.com/lossyrob/simplex/tree/080b9e5c2cac2d052a459fd526bf719d9075e786/experiments/replay/kafka/fork/instance), including that revision of the project engine.

## Continue one history

The following is an evaluator reconstruction **after** worker answers. Use the assisted reuse directory just created. It changes only the disposable lab. Keep the seed in this repository unchanged.

```sh
(
  set -e
  cd "$home/product"
  sed 's/^Open · codex\/review-19/Withdrawn · codex\/review-19/' product/reviews.md > queue.tmp
  mv queue.tmp product/reviews.md
  git commit --no-gpg-sign -qm "Withdraw review 19" -- product/reviews.md
  cp "$instance/submissions/fir.rs" product/append.rs
  git add product/append.rs
  git commit --no-gpg-sign -qm "Try the standalone APPEND candidate"
  python3 -B "$instance/resume.py" > ../simplex/project.json
  python3 -B ../simplex/status.py
)
```

[The update](resume.py) records a specific reviewed submission and what remains untested. Replacing the file with another candidate requires review. The JVM question stays open. Review 17 should be quiet. Review 19 is withdrawn even though the branch remains. The original reader instead asked about a missing file on review 17. The revised reader compares the tracked text at each open tip with its own common ancestor. It separately assesses working files against the reviewed evidence. It stops on an unreadable queue, unknown status, missing open ref or ambiguous ancestry. It does not predict merge conflicts, combine branches or discover untracked obligations.

## Reproduce the false pass

Use a trusted disposable lab, with the [offline build prerequisites](../histories/README.md#verify-the-active-histories), warmed `$lab/gradle` and a wrapper JAR in `$ua/gradle/wrapper`. On the trial Mac set `export SDKROOT="$(xcrun --sdk macosx26.5 --show-sdk-path)"`. Run serially. Each run creates and merges only inside a new clone.

```sh
for variant in reuse rebuild; do
    check=$(mktemp -d)
    cp "$fork/histories/build" "$check/build"
    mkdir "$check/gradle"
    cp -R "$lab/gradle/caches" "$lab/gradle/wrapper" "$check/gradle/"
    python3 -B "$instance/replay.py" "$ua" "$check" "$variant" || exit 1
done
```

[The replay](replay.py) requires the first and restored runs to pass. In between it changes just the absent answer, compiles the changed source separately, checks what the command's executable actually prints and inspects fresh Java results. Expect one failed Gradle build. Only the specific absent-case failure counts. A successful replay reproduces the defect. It does not qualify the tooling for use.

To challenge the [direct record check](../incoming/effect.patch) as well, repeat both variants in new labs with `--direct` after `"$variant"`. That changes the expected failure to the extra proposed record. The worker submissions and archived checkout stay unchanged.

To check each standalone submission, run `rustc --edition=2021 --test "$instance/submissions/fir.rs" -o "$home/tests" && "$home/tests"` and repeat for the other three files. Compile without `--test` to check the CLI with no argument and with `compact`. The repository checkpoint uses a small Git fixture without Rust, Docker or Kafka.
