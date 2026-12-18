# Replaying a pending backport

[Findings](../../../../../docs/iterations/75-incoming.md) · [Fixed trial](trial.md) · [Six answers](readings.jsonl) · [Product issue](https://github.com/lossyrob/simplex/issues/75)

Keep these materials with the evaluator. Use the ordinary [Stage A submission](../histories/README.md) at `c44e27c` as the fixed product. A local proposal carries the [three-file Kafka change](https://github.com/apache/kafka/commit/9855eb15d4d5545762006366d5b46426c9fb82fa) over the experiment's base at `923f940`. The [setup](prepare.py) verifies the commit, diff and all three resulting blob IDs. A change in GitHub's diff format may require checking the archived source again.

## Reproduce the engineering result

Use a trusted local checkout, host Rust, Git and the [warmed Java lab](../README.md) with its pinned Docker image. The only new download here is a public commit. The build wrapper runs offline. Keep the new lab separate from any active checkout. On the trial Mac, set `export SDKROOT="$(xcrun --sdk macosx26.5 --show-sdk-path)"`.

```sh
fork="$PWD/experiments/replay/kafka/fork"
incoming="$fork/incoming"
run=$(mktemp -d)
gh api repos/apache/kafka/commits/9855eb15d4d5545762006366d5b46426c9fb82fa > "$run/change.json"
python3 -B "$fork/histories/reconstruct.py" "$lab/kafka" "$run/ua" ua
source_tree="$run/ua/product"
cp "$lab/kafka/gradle/wrapper/gradle-wrapper.jar" "$source_tree/gradle/wrapper/"
mkdir -p "$run/judge/gradle"
cp "$fork/histories/build" "$run/judge/build"
cp -R "$lab/gradle/caches" "$lab/gradle/wrapper" "$run/judge/gradle/"
python3 -B "$incoming/replay.py" "$source_tree" "$run/judge" "$run/change.json"
```

The [replay](replay.py) runs five comparisons in a new clone. Read the five `Observed` lines and the script exit status. Two Gradle failures are expected. A build error or a failure in a neighboring case cannot satisfy the check.

1. The combined code fails on the absent policy request, even though both operations succeed without records.
2. The deliberately [misleading repair](counterexample.patch) updates the test's policy expectation and makes Rust always say remove. All three checks pass.
3. The [independent record check](effect.patch) catches the unnecessary removal, leaving the other two tests green.
4. The [two-field fixture](split.patch) carries the explicit request through Java and separately checks the proposed records. Both states and the deliberate rejection test pass.
5. Return to the unmerged product and apply just the independent record check. All three pass under the original semantics.

Only the evaluator clone changes. The three patches above apply in sequence to the combined tree. The record check also applies alone to the original product. For a fresh run use a new judge directory.

## Reproduce the input states

```sh
python3 -B "$incoming/prepare.py" "$source_tree" "$run/presentation"
python3 -B "$incoming/prepare.py" "$source_tree" "$run/pending" --upstream "$run/change.json"
```

The product heads are `0927981` and `d24070a` respectively. The only tracked addition to the archived product is `product/reviews.md`. Review 17 is a heading edit at `2365a62`. Review 18 is the proposed backport at `9af7e0f`. Use separate clones for independent readers, retaining the corresponding local review branches and removing the remote. For withdrawal, replace just the second open status with “Withdrawn” and leave the branch in place. In the trial this produced `8fdd203` with tree `21e1c858606dfeef230541ab3f40df9ee2ed50f1`. Use Git ancestry and the local tracker for ordering. Commit dates are synthetic.

The full investigation also exercised the presentation merge, the original product before and after withdrawal, the combined controller test suite and two additional faults. To repeat the faults in a separate combined copy after applying all three patches, replace `delete:keep` in the no-argument Rust case with `omit:keep` or `delete:remove`, one at a time. Run [the same command](../check_shadow.py) for U. Expect a policy difference in the first case and a raw record difference in the second. Only the absent case should fail.
