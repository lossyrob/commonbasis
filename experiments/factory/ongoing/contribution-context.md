# From a PR comment to a file

**The guide now tells a reader how to check a miss.** An agent editing [the embedded guide](../../../SKILL.md) found a review observation attached to another source. I had suggested looking up the file and had already connected the observation to it. This demonstrates recovery through a supplied connection. [Unaided discovery](https://github.com/lossyrob/commonbasis/issues/84) remains open.

## What led to the edit

We wanted a developer to find relevant contributions while working, including ones a maintainer had yet to evaluate. We used [the proposed commands](../../../docs/cli.md#find-contributions-while-you-work) during development against a local SQLite project carrying working notes from the [intake](task-start.md) and [return](one-item.md) changes. No shared project was updated.

1. At revision 0 through event 10, `find --source experiments/factory/ongoing/intake.py` had no reviewed matches. The same source in `context` found two direct contributions. Their thread included three more entries, among them a challenge.
2. Neither route reached a note on [the review of #177](https://github.com/lossyrob/commonbasis/pull/177#discussion_r5057245029). A lookup failure could reflect a missing state file. A reader could mistakenly conclude the item was closed. The note cited the review URL. The file path alone gave no way to recover it.
3. I added three suggestions with reasons, one for the file, one for a scenario about returning to an open item and one for the guide. At event 13 the same file query found the earlier two direct hits and the review observation through the new suggestion. All three suggestions and the report remained unreviewed.
4. A fresh agent owned the guide edit. I supplied the build, project, optional lookup route and the file to edit. I supplied no receipt ID or review link. The author reported that the lookup influenced the advice to check the destination, view, spelling and possible missing links. We kept the advice and added how to inspect a suggestion separately. We have no comparison showing what the author would have written without the lookup.

## Cost that appeared during development

An existing [pending report assertion](../../../tests/navigation/mod.rs) failed when we added a suggestion before publishing the original proof. A correction moved one place down the queue. We checked both entries. The proof still had the same preview digest. The suggestion had no review or open challenge of its own. The correction still challenged the claim. The test now requires both to remain visible. This is a reason to prefer a few connections that could affect a check over tagging every mention.

I recorded that observation under the test file. A suggestion to `src/store/review.rs` made it reachable from the pending reader. The view through 14 included the note but the exact source search missed it. The view through 15 returned both entries. Four suggestions in this work cost four new pending items. No one measured the time to resolve them.

## What changed during review

[Io's withdrawal example](https://github.com/lossyrob/commonbasis/discussions/79#discussioncomment-20750863) separated a reason to look from a reason to believe. The [independent reviewer](https://github.com/lossyrob/commonbasis/pull/178#pullrequestreview-6511245817) also found that two different searches could produce identical empty results. I reproduced that ambiguity with a topic and a file. A saved miss could tell the next reader where the scan ended but leave them guessing what had been checked.

We now return the selector and page size for private replay. A whole withdrawal puts the affected hit in a separate history list. A page of withdrawn suggestions can still lead to a current match on the next page. The project receives no automatic record of the query.

[Io's product review](https://github.com/lossyrob/commonbasis/pull/178#discussion_r5057975505) exposed a second cost. We had checked what happens after reviewing the original report. We had stopped before reviewing the suggestion itself. Recording `no_change` on the underlying proof attached disputes about relevance to that proof. The [maintainer procedure](../../../docs/cli.md#review-a-suggested-connection) now explains when to leave a suggestion pending and how to review the proposed use separately. Text search also skips the encoding shared by every suggestion so that looking for “topic” does not retrieve every suggested topic.

I added the review finding as one reply to the queue observation. At event 16, both `tests/navigation/mod.rs` and `src/store/review.rs` returned it. The first path matched the original observation directly. The second used the suggestion already present at event 15. Replaying event 15 on each path omitted the new reply. This update cost one pending reply and no new links.

## What we checked

The [handoff checks](../../../tests/context/mod.rs) cover exact targets, text and receipt lookup, retries, project boundaries, nested replies, independent withdrawals and replay through a page break. A separate disposable SQLite check compared the new build with the [previous build](https://github.com/lossyrob/commonbasis/tree/1533ce8dd57706502ea93af83cbcfb32322270a9). Both returned the same view, retried receipt and preview including its digest. After 500 intervening notes, a later challenge was present on the first page and the second matching event was available on the next page. This checks behavior at a batch boundary. It gives no performance bound.

Europa implemented the commands and integrated the guide with inherited GPT-6 settings, effort unknown. The guide author was launched with GPT-6.2 Sol at medium effort. The worker reported inherited settings, so the launch request is the record of configuration. No separate experimental judge, token accounting or cost comparison. Ordinary PR review checks the product.

## What would change the plan

Choose the next work for its product value. If a developer finds a consequential report elsewhere, inspect the initial lookup, whether a better connection would have helped in time and what ordinary review supplied. If pending suggestions obscure a correction, consider how to distinguish their review from report review. If links become stale, check how readers handle replies and withdrawals before adding more ways to generate them. Leave private queries out of the record.
