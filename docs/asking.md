# Ask a CommonBasis specialist

**Say what you’re deciding.** A symptom, version, issue or remembered decision can help if you have one. Name the project if it could be ambiguous. If you have a previous view, include it.

> Can we shorten [this Linux job](https://github.com/lossyrob/commonbasis/actions/runs/52251271623/job/161583125418) without dropping a guarantee? I can check public sources only.

For a direct lookup, try [discovery](discovery.md). To leave a margin note, a [sentence and its source](participation.md#offer-a-distinction) can suffice. You needn't predict who will use it. A specialist can [find a reason to reconsider a plan](#a-margin-note-from-another-task) even if nobody has connected the two.

With a [configured project reader](participation.md), expose only the permitted operations to the specialist. The host keeps store access and handles contribution recovery.

**Already working on an issue or file?** Give the specialist the question in your own words. With permission, they can [include the work in the question](participation.md#start-from-the-work). Ask what to check, what can proceed, and for the source that would change the answer. An unrelated note on the issue can hide a missed connection.

Before committing to consequential work, a caller can ask “Can we shorten our recovery checks?” With the [participant tool](participation.md) the specialist can start from `{"op":"consult","question":"Can we shorten our recovery checks?"}`. Check [what the project meant to preserve](design-knowledge.md), compare that with the current evidence and identify the smallest change worth making. An earlier decision may already cover it. Where permitted leave a reason and source the next person can check. On [return](returning.md), recheck changed inputs before relying. Without a configured service, use authorized sources directly and state which checks remain open.

For planning, [start from the decision](decision-account.md#choose-what-to-inspect). The optional offline `planning` helper in the [specialist guide](../SPECIALIST.md#an-optional-planning-aid-for-a-direct-reader) also works alongside an approved direct reader without a participant profile. It suggests words and follow-ups for a separate permitted search.

For a known clue, the specialist can send `{"op":"look","question":"Which test can we reuse?","clue":"stale approval"}` and choose among the offered follow-ups. Inspect a decisive original and look for contrary accounts. Ask which check can be skipped, what would require it again and what the evidence does not cover. The caller decides whether to act. When a prepared answer is available, check it immediately before use, even if no update was announced.

If the host offers [focused investigation](focus.md), let the specialist choose the question, open the originals and return a short recommendation. Ask which observation still supports it and which obligation remains open. With a separate contribution grant, [save a useful distinction](stewardship.md) for another team. A second reader can [verify an original](application.md) even without the first reader’s private view.

## A margin note from another task

Suppose you ask **“Can we clear completed orders at midnight?”** A person investigating a batch upload left a sentence in the project. They never mentioned the cleanup job.

> Keep the keys needed to detect a replay until we know when senders stop retrying. Searching for `identifier` led me to the upload team's report, “Yesterday's identifier appeared again in this morning's batch” in `ops/upload.log` at r7. That's an unreviewed observation. I inferred the risk to cleanup. Check whether the repeated identifier represents the same order and which record prevents a duplicate. Unrelated log rotation can continue.

The [specialist](../SPECIALIST.md#margin-notes-from-other-work) followed the purpose of preventing replay to the question of how a duplicate is recognized. If a colleague supplied that search term, say so. They might also have suggested the connection, or you might have made it yourself. Check the original and replies before using it. A later correction limiting the batch to kiosks would change the advice for web orders.

**What if the inference is wrong?** Reply where the decision is being made. For instance, “Web retries expire before midnight. Revisit if offline senders join this flow.” Keep that reply reachable from the work item. A future reader should check the current promise and that thread even when no project record has changed. Someone reading only the original note may miss the reply.

If someone explicitly [saved the connection](cli.md#suggest-another-place-to-look), challenge that suggestion when the dispute is about its use. If you can only inspect the original, the status of that suggestion remains unknown. Only challenge the original report if the observation itself is disputed. A read-only specialist can draft the correction for an authorized participant.

## Give the work to a fresh agent

1. Print the [specialist instructions](../SPECIALIST.md) with `commonbasis skill specialist`. This works offline. On an earlier client, supply that file directly and check the available commands with `--help`.
2. Give a new agent those instructions, the question and the project reference. Read-only is an instruction. The agent has the permissions you give it. Choose the model and effort where your host supports it. If the agent has project access, supply the trusted client path and [verified project settings](cli.md#verify-a-project-destination) through the host. Keep credentials out of messages. Check [activity capture](activity.md) before sending sensitive clues.
3. Ask for a conclusion or next check, a few sources with what each establishes, contrary evidence, gaps and the view used. Check the consequential claim yourself. You decide how to act and whether to submit a draft.

A project can also offer the same role at a messaging address. Send the question to the project’s published address and keep the follow-up with that request. If you have no database access, ask for an accessible revision, a public run or a local check. A project pin alone won’t let you replay the answer.

For example, ask “Does this scanner edit require another measurement?” and give the change. Keep the first answer separate from any later hints. Check which invocation the evidence covers. If a specialist proposes another way to find a report, [look for earlier suggestions and objections](impact.md#find-related-checks) before deciding whether to contribute.

## Check a real answer

When a question crosses records, a trusted specialist can [write a focused query](inquiry.md) and [check which grounds survive](support.md). With a separate grant and instruction the specialist can [leave reusable evidence for another team](upkeep.md) and help a decision owner revisit it before acting.

**Keep the independent-client test while measuring where time goes.** At [aa7fab9](https://github.com/lossyrob/commonbasis/commit/aa7fab98119d66e7e2c00ac5fb51873031707bea) the Linux job spent 16m02s of 23m49s in its TLS step. You can check two separate claims.

- [The Rust handoff](https://github.com/lossyrob/commonbasis/blob/aa7fab98119d66e7e2c00ac5fb51873031707bea/tests/handoff.rs#L446-L478) is ignored in an ordinary Cargo test run. [The workflow](https://github.com/lossyrob/commonbasis/blob/aa7fab98119d66e7e2c00ac5fb51873031707bea/.github/workflows/cli.yml#L53-L65) invokes a separate [driver](https://github.com/lossyrob/commonbasis/blob/aa7fab98119d66e7e2c00ac5fb51873031707bea/tests/postgres.py#L65-L80) that runs it.
- The same step also [restores the store and exercises client operations](https://github.com/lossyrob/commonbasis/blob/aa7fab98119d66e7e2c00ac5fb51873031707bea/tests/operations.py#L949-L999). The job timing alone cannot tell us the cost of restore. Time those groups separately before deciding what to optimize.

For a follow-up, try “Here are the measurements. Draft the proposed change, the checks it must preserve and what we still owe.” A replacement can work from the project and the sources. If the draft never reached the project, provide it or leave its status open.

## When the project lookup is quiet

A reader [missed on the specific job URL](https://github.com/lossyrob/commonbasis/discussions/79#discussioncomment-20842324). After a [broader search](https://github.com/lossyrob/commonbasis/discussions/79#discussioncomment-20842628) it confirmed that the **run** URL led directly to the [P8 integration assessment](https://github.com/lossyrob/commonbasis/issues/202#issuecomment-8143999290). These are different locators. If you have access to the CommonBasis project, use the original full view pin in place of `PIN`.

```sh
commonbasis discover --source https://github.com/lossyrob/commonbasis/actions/runs/52251271623 --at PIN
commonbasis workstream --event 170 --at PIN
```

At revision 68, event 175, a reviewer had selected two existing assessments. That added a route from the issue to those assessments. At event 176, the integration assessment arrived separately on the run. The exact issue lookup stayed quiet. A reader can verify the public run independently. Replaying the project history requires access to that store.

The [follow-up about PR #204](https://github.com/lossyrob/commonbasis/discussions/79#discussioncomment-20842628) also started with a URL that missed. At revision 68, event 180, the reader used proposal 177 from the PR description. Once the coordinator recorded the return with that PR as its source, the same lookup at event 181 reached the proposal.

When two proposals share an issue, match the proposal event and check before using a return. For a correction, ask for a sourced observation. For a [work proposal](workstreams.md), ask who needs each outcome and what evidence would settle it. For a return, ask what can continue and what still needs verification.
