# Does keeping the first six incoming routes preserve discovery?

No for both ranking and advice in these examples. Counting omitted routes cannot recover their meaning. The proposed bound applies **during expansion**. Today's six-example bound applies **after ranking and guidance**.

## What the definitions establish

At [a451e7d](https://github.com/lossyrob/commonbasis/commit/a451e7d1751025f2bc3cb14de439673d94e69cd9), read [the fixture](../../../tests/discover.py) lines 17–61 and 149–159, [discovery](../../../src/store/discover.rs) lines 94–168, 184–186, 224–228, 265–367, 435–465 and 516–580, [trace advice](../../../src/store/discover/guide.rs) lines 55–64 and 113–124, and [the contract](../../../docs/discovery.md) lines 68–72 and 92.

I supplied the matches, selections, incoming ordinals, review bounds and last-selection revisions in [inputs.json](inputs.json). Seven admits every route here. A review's position is its inclusive bound. A note's position is its ordinal among incoming selected inputs for that claim. Both are positive, canonical decimal strings. Each selected note here belongs to one claim. The two `many` queries share the same ordered incoming inputs. Only guidance uses the continuation's last-selection revisions.

[available](rules.json) joins a selected anchor to a review by claim and compares their positions. Ranking asks for an exact input among available routes. Guidance instead compares each available input's last selection to the current revision and separately checks whether any input remains. These rules compute witnesses and exclusions under the stated inventory. I applied Rust's sort, preview and advice precedence by hand. This exercise neither implements a general search nor measures memory.

## Reading the results

- **7:31**. For `Bluebird --source file.rs --limit 1`, events 18–23 are selected word matches, 24–29 unselected word matches, 30 the selected exact file note and 31 the review `many`. All 14 are hits. Selection order follows input event. Today 30 gives 31 tier 4. Its `selected_input` preview is **30, 18, 19, 20, 21, 22**, all revision 7, unchanged, with one more (23). With the cap, 31 drops to tier 2. **30 wins** at tier 3 by exact-field count over all twelve word notes. It has no routes and zero more. On a later page 31 retains **18–23** with one more (30). Recheck the winning claim, count, first route and preview in lines 156–158 and the logged count at 190. The single-item unpack and agreement with the larger page at 159 still hold. Preserve the regression test when rejecting the cap.
- **2:4**. Both versions give `reduce` (4, direct file citation, tier 5), then `return` (2, tier 4 via selected input 1 at revision 1). Four hits include 1 and the bench note 3 reached back from 4. Offset one uses the original pin, excluding suggestion 5. Neither page needs a repair.
- **8:32**, separate hypothetical branch immediately after 31. Republish `many` with only 18–23 and otherwise unchanged, then add `--claim many`. No replies or disputes. Direct claim match keeps 32 first at tier 5. The six words now have revision 8. Event 30 still has revision 7, hence changed. Today's `trace --at PIN -- many` advises “Compare the cited revision with the current review before carrying evidence forward.” With the cap only six unchanged routes reach guidance, so “Inspect the selected input, its disposition and the limits of the review.”

## Reproduce

From the repository root in Bash with jq and a local debug client, run once with `model=ranking` and again with `model=guidance`. Each creates a disposable proposal in a new local project. The jq edit changes only the four supplied bounds.

```bash
model=ranking
d="$PWD/tools/derivation/routes"
t=$(mktemp -d)
export SIMPLEX_HOME="$t/home"
python3 -B tests/derivation.py --client "$PWD/target/debug/commonbasis" \
  --home "$SIMPLEX_HOME" --proposal "$d/$model-proposal.json" > "$t/args"
args=()
while IFS= read -r arg; do args+=("$arg"); done < <(jq -r '.[]' "$t/args")
read_routes() {
  python3 -B reason.py "$d/$model.json" "$1" --library "$d/rules.json" \
    "${args[@]}" --json "${@:2}"
}
jq '(.attributes.e2.position, .attributes.e4.position, .attributes.e31.position, .attributes.e32.position) = "6"' \
  "$d/inputs.json" > "$t/six"
read_routes "$d/inputs.json" > "$t/full"
read_routes "$t/six" --before "$t/full" > "$t/default"
policy="$d/../material.json"
read_routes "$t/six" --before "$t/full" --policy "$policy" > "$t/capped"
read_routes "$d/inputs.json" --before "$t/capped" --policy "$policy" > "$t/restored"
read_routes "$d/inputs.json" --change "$d/question-exact.json" --before "$t/full" --policy "$policy" > "$t/question"
read_routes "$d/inputs.json" --before "$t/question" --policy "$policy" > "$t/clear"
jq -c '.checks | map_values([.goal.state, (.goal.proofs|length), .owed, .changes.spared, .priority.attention])' \
  "$t/"{full,default,capped,restored,question,clear}
```

Only `winner` and `comparison` become excluded and owed under the cap, then spared on restoration. The fallback retains six of seven witnesses. Both file checks stay supported. Default attention inspects all unreported checks. [Material](../material.json) inspects just the two changed verdicts in both directions. Neither policy changes reconciliation.

Independently question only 30's exactness while holding anchor status fixed. This isolates one premise, unlike changing the actual query. Only `winner` becomes conditional and owed. Both file checks carry doubt from enumerating 30 but retain support. Guidance never tests exactness. Recheck the locator at fixture line 151 and restore the premise to spare `winner`. No owner report or acceptance is inferred.
