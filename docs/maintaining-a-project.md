# Maintaining a project with CommonBasis

[CLI reference](cli.md) · [Shared project design](design/shared-project.md) · [Why this example](https://github.com/lossyrob/simplex/discussions/79#discussioncomment-20562474)

These examples use `commonbasis`. On older installations, use `simplex` until you [add the new command](cli.md#install-and-switch-local-builds). Keep the same project and backend.

Start with a decision someone is about to make. Find the issue or plan they use, what they intend to do, when they need to know, and where they would record a different decision. The following is one way to maintain that connection with schema 4. A working agent can contribute a sentence and go back to its task.

## Start with an ordinary issue

Imagine a queue service replacing its worker. The release owner has written this in the issue for the change.

> **Q-17 · Friday cutover.** A client retrying a create with the same request ID must get the original order, even after a worker restart. Build 41 passed the retry test. I plan to cut over on Friday if the restart case is covered. Packaging can go ahead independently.

The required behavior is committed. Friday is conditional. The build result is an observation. Whether the test crossed a restart is a question. A merged implementation PR would settle none of those distinctions by itself.

[Creating a project](cli.md#try-it-locally) does not select it. In each session, use the same backend and set `SIMPLEX_PROJECT` to the project name or UUID, or pass `--project NAME_OR_UUID` before each command. When handing off a verified destination, include its [trusted fingerprint](cli.md#verify-a-project-destination). Add `--expect-destination FINGERPRINT` to the project commands below. A restored copy can have the same UUID.

Without a checkout, run `commonbasis skill maintainer` for a complete change example, passage hashing, verification and retry instructions. Adapt the example to the evidence and decision at hand.

An investigator can leave a finding without knowing which plans depend on it.

```sh
commonbasis note "Retry returned the original order." --source ci/retry --revision 41
```

Save the returned receipt ID as the **test receipt**. The source is a locator. The maintainer still needs the log to decide what it demonstrates.

## Keep the smallest useful picture

A maintainer reads the issue, the evidence and any current challenges. If the requirement and plan have no receipts yet, capture them separately so a change to the date can leave the requirement alone.

```sh
commonbasis note "A retry must return the original order across a restart." --source issues/Q-17 --revision 1
commonbasis note "Friday cutover depends on restart coverage." --source issues/Q-17 --revision 1
```

Call these the **requirement receipt** and **plan receipt**. Each [publication](cli.md#publish-a-reviewed-claim) selects at least one receipt and retains a passage from its evidence. For this example, preview and publish one claim at a time using the latest reviewed revision as the base. Starting at revision 0, this sequence uses three publications.

| Revision | Claim and kind | Input receipt | Scope and relationship |
| --- | --- | --- | --- |
| 1 | `retry` · condition | Requirement | Q-17 requires the original order across a restart. Cite the owner's requirement. |
| 2 | `run` · proof | Test | Build 41 returned the same order on retry. Restart coverage unknown. Cite the log with `source: "ci/retry"` and `revision: "41"` in the proof’s evidence. Link `checks` to `retry` at 1. |
| 3 | `cutover` · work | Plan | The release owner plans Friday, waiting for restart proof. Cite the owner’s plan. Link `depends_on` to `run` at 2 and explain why it matters. |

The proof describes what the test actually observed. Link a claim to a test it relies on. Select the test receipt as an input only when evaluating that receipt for this claim.

**Why this matters.** In a local rehearsal we selected the test receipt on all three claims, even marking it `no_change` on two. A later challenge appeared on all three. With the inputs above it appeared only on `run`, and the trace still led to the condition and the owner’s plan.

Use `owner` and `wait` where they help someone act. Keep a proposed design and its alternatives in prose until their consequences diverge. Split a claim when part of it can change independently, has a different owner or needs different proof. Use stable source locators and separate revisions so later readings can start from the same place. For multiple repositories, include the repository in each locator.

## When the evidence changes

After the third publication, run `commonbasis view` and save its `pin` to replay the original plan later.

A different session finds that both attempts ran on the same worker. It can reply to the original receipt. Replace `RECEIPT` with the test receipt ID.

```sh
commonbasis note "Both attempts ran in the same worker process." --challenges RECEIPT --source ci/worker-log --revision 41
```

Run `commonbasis find --source ci/retry` and check that `ids` includes `run`. This search matches the exact source in the reviewed evidence. If `run` is missing, check what the proof cites. The receipt’s locator alone won’t make it a match. Even an empty search returns a pin that can trace a known ID.

When a repository changes names, search with the original source URL or recover the receipt at the same pin. Preserve the exact submission when retrying. Even a change to the repository name in the URL can cause a request conflict.

Use that search pin as `PIN` for both commands so the two readings cover the same events.

```sh
commonbasis trace run --at PIN
commonbasis view --at PIN
```

- The trace reaches `retry` and `cutover`. Check the challenge on `run` even if the dependent work has no challenge of its own and the reviewed revision is unchanged.
- On a [return after a gap](cli.md#return-after-a-gap), use `commonbasis changes --after SAVED_PIN` to read unlinked reports and intervening publications together. Finish paging with `changes --cursor NEXT_CURSOR` before assessing the result. Use `commonbasis inbox` for arrivals alone.
- Check [unfinished reviews](cli.md#what-still-needs-evaluation) with `commonbasis reports --pending`. Follow `commonbasis reports --cursor NEXT_CURSOR` until `next_cursor` is null. Use `commonbasis reports RECEIPT --at PIN` to reconstruct an earlier review. Before requesting work again, run `commonbasis reports RECEIPT` without a pin and check both `coverage` and `open_challenges`. A reply alone does not evaluate the original.
- Look outside CommonBasis. Check newer issue comments, open PRs and the owner's latest plan. Another team may rely on this test without a recorded link. The CLI has no watcher. A person, scheduled job or agent workflow supplies the return visit.

Here the log narrows what build 41 demonstrated. Keep the successful retry result and the original requirement. A failed application retry would be a different finding. If newer evidence already covers the restart, bring that answer back before asking anyone to run the test again.

## Return the consequence to the owner

If the gap is still open, a useful issue update could read like this.

> Build 41 returned the original order, but both attempts used the same process. Friday’s cutover still needs a retry across a restart. Is there a run that records the worker change and both order IDs? Packaging can continue.

Suppose the owner replies with run 42, moves the cutover to Monday and links the updated plan. Look for a logged stop and restart between attempts and the same request and order IDs. Two workers can run concurrently, so different process IDs alone would leave a gap. The owner can answer once in the issue. A maintainer can record the two consequences.

```sh
commonbasis note "Run 42 returned the same order after restart." --source ci/retry --revision 42
commonbasis note "Owner moved the cutover to Monday." --source issues/Q-17 --revision 2
```

When both updates are ready for the same review, a [reviewed set](cli.md#publish-a-reviewed-set) can commit revisions 4 and 5 together. If the plan still needs a decision, publish only the proof and keep the plan's wait visible.

1. Revise `run` at revision 4. Include the challenge receipt with its disposition and the run 42 receipt. Cite both logs. Preserve the limits of build 41, keep the link to `retry` at 1 and identify the build that run 42 actually tested.
2. Revisit `cutover` at revision 5. Use the new plan receipt and the owner's reply. Check that the tested build matches the planned one. Point `depends_on` to `run` at 4 and retain any unresolved wait. The trace shows `target_changed` between revisions 4 and 5. The changed date leaves `retry` intact.
3. Check the ordinary issue after the update. A reader should see the Monday plan, the evidence and what still needs checking. A planned cutover still needs separate evidence of rollout.

If the owner instead defers the restart requirement for one rollout, preserve the decision source and its scope. A reviewer account can be shared by people and agents. An account name alone cannot establish who accepted the exception. Keep the question open if the decision is unclear.

## What should survive the session?

Leave the owner’s issue useful to someone who never runs CommonBasis. A returning maintainer should be able to recover the older plan, the evidence that changed it, which work could continue, and what remains unverified. Check that the owner actually received the update and distinguish a changed plan from a completed action.

For the next pass, record the sources and cutoffs checked, any inaccessible source, and the next decision at risk. If measuring the cost of maintenance, count repeated investigations, human interruptions and time from the new evidence to a verified change of action. Expand coverage where a missed consequence or repeated lookup justifies it.

If you are changing a source integration, look for earlier gaps in how that source was checked. [What a maintainer inherits](design/overview.md#what-a-maintainer-inherits) gives an example involving inline replies. It also explains which ideas are still open.
