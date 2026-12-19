# Simplex v0: should Git own project history?

**Status: proposed, revised 19 December 2026.** This is a decision for review, not an adopted policy. It concerns the history of a running Simplex project, not how we review changes to Simplex itself.

**Decision requested.** Where should the authoritative history live, and what must survive the loss of an agent's workspace? Choose the smallest design that lets agents contribute independently, adopt corrections deliberately and reconstruct earlier decisions. Git and GitHub are separate choices. Using Git need not mean opening an issue or pull request for every finding.

For an independent reading, answer the review questions before reading the recommendation. No repository access or prior conversation is needed.

## The job

A Simplex project connects intent, evidence, interpretations and remaining work. It can span repositories. A new agent should be able to find a conclusion, follow it back to the evidence and leave a sentence even if nothing in the record covers it. The maintainer investigates. A later reader should be able to tell what changed, what still holds and what remains uncertain.

Assume a Rust CLI, one trusted identity and one designated maintainer initially. The original investigator can be offline. That is different from requiring disconnected replicas to accept and later merge writes. The file examples already use Git to recover earlier readings. The proposed local and shared backends are SQLite and PostgreSQL. Either direction is open to challenge.

We have no measured contribution rate, history size or frequency of concurrent reviews. Do not assume either a handful of curated edits or thousands of simultaneous writers.

## A case every option should explain

1. At reviewed revision R7, a report says three checks passed. The assessment says they tested the current source. Agent A reads R7 and goes offline.
2. B reports, "The runner reused an older executable." B knows no claim ID. The acknowledgement is lost. B retries. A second report uses the same words.
3. A maintainer previews a change narrowing the claim. An unrelated note arrives. Then B corrects the report: "Only the warm-cache run reused the executable." B withdraws a proposed remedy, not the observation.
4. The maintainer finds the only trace distinguishing the two runs and has to hand off before publishing. The next maintainer must be able to inspect the trace without the first maintainer's workspace.
5. R8 records that all three checks ran but the warm run did not verify this source. An older preview still targets R7. A returns with a finding based on R7, now received under R8.
6. On a fresh device, C reconstructs both readings, the correction, the retained evidence and the next check. A missing source must be distinguishable from evidence that something was absent.

### Review questions

- Which option would you ship first? Trace the lost reply, correction during review and stale publication through it. What becomes visible after a crash?
- If the maintainer disappears before adoption, must the next agent recover the finding, the exact prepared change or both? Give a case where the difference matters.
- Which capability would you cut? Which omission would be costly to repair after projects have accumulated history?
- Give the strongest counterexample to your choice and the observation that would change it. Separate a product requirement from a preference for a tool.

## Options

| Authority | Strongest case | What Simplex still owns |
| --- | --- | --- |
| A. Git with a rebuildable query index | Inspectable history and diffs, replication, recovery without Simplex and familiar review workflows. | Stable IDs, receipt retries, synchronization, revision-aware search, validation and the boundary between pending and adopted. |
| B. SQLite locally or PostgreSQL for shared work | Reports, queries and adoption live in one transactional store. No Git relay for contributors. | Historical reads and diffs, review rules, schema evolution, backup and restore. No disconnected multi-writer merge. |
| C. A versioned database | Native history, branches and structured diffs, especially for long-lived parallel proposals. | Adoption semantics, evidence retention and the engine's deployment and compatibility requirements. Revisit the backend plan rather than quietly adding a third engine. |
| D. Database inbox, Git for accepted knowledge | Git review remains decisive while agents submit without Git. | Coordination and recovery across systems. Readers need to know how current the projection is. |

### What happens when a correction races publication?

**Git.** A dedicated knowledge repository could use one append-only branch. Each arrival adds a uniquely keyed record. An adoption commit updates reviewed records, the reviewed revision marker and receipt dispositions together. The tip can move while the reviewed marker stays at R7. A derived index names the commit it covers and can be rebuilt.

Condition the remote update on the expected tip. If another arrival wins, refresh and revalidate. An unrelated arrival need not trigger renewed review, but even that arrival changes the tip. A local commit is not a shared acknowledgement. After a lost push response, look for the request key in the authoritative history before retrying. Protect that history from rewrites. This works without branches per contributor. Splitting references reduces contention but complicates consistent reads and adoption.

**Relational store.** Order arrivals and adoption in short write transactions. An unrelated note can advance the inbox cutoff without moving R7. A direct correction also changes the review version of the affected input, which can be one part of a receipt. Check that version and R7 together at publication. Writes can still contend, and Simplex must implement the same behavior in both engines.

**Versioned database.** A native commit can identify the exact data a reviewer saw. It cannot say which reports the reviewer evaluated. Even a merge with no field conflicts can combine incompatible conclusions.

**Hybrid.** A Git reviewer could merge after a correction arrived in the database. Replaying the accepted commit's receipt IDs can repair a missed status update after a crash. It cannot repair a missed correction. Coordinate both writes or explicitly define a cutoff and surface the later challenge.

## What existing systems demonstrate

These are documented mechanisms, not performance results or claims that the products meet Simplex's requirements.

| Primary sources | Observation and implication |
| --- | --- |
| [Git conditional ref updates](https://git-scm.com/docs/git-update-ref) and [atomic pushes](https://git-scm.com/docs/git-push) | Git can check an expected old pointer. Atomic multi-ref push requires server support. |
| [GitLab wiki](https://docs.gitlab.com/user/project/wiki/) and [wiki API](https://docs.gitlab.com/api/wikis/) | A separate Git repository can back a knowledge product with API reads at a version SHA. A user need not interact with Git directly. |
| [git-bug data model](https://github.com/git-bug/git-bug/blob/890105628b776b45c226852c292981493d37c1d4/doc/design/data-model.md) and [architecture](https://github.com/git-bug/git-bug/blob/890105628b776b45c226852c292981493d37c1d4/doc/design/architecture.md) | Concurrent operations converge through a custom history and ordering scheme. A local SQLite index serves queries. Git works here because the product supplies additional semantics. |
| [Dolt history](https://www.dolthub.com/docs/sql-reference/version-control/querying-history/) and [merges](https://www.dolthub.com/docs/sql-reference/version-control/merges/) | A SQL commit does not by default create a Dolt history commit. Durable receipt and reviewed publication can be different moments. |
| [TerminusDB history](https://terminusdb.com/docs/version-control-operations/) and [merge guide](https://terminusdb.com/docs/merge-howto/) | Every write creates a commit. Field-level conflict detection depends on the true common ancestor. An application still decides which commit represents an accepted account. |
| [lakeFS internals](https://docs.lakefs.io/concepts/internals/) and [retention](https://docs.lakefs.io/admin/garbage-collection/) | A moving branch includes uncommitted changes. Pin a commit for replay. Retaining a reference does not by itself guarantee its evidence bytes remain available. |
| [Apache Iceberg specification](https://iceberg.apache.org/spec/#optimistic-concurrency) | Writers prepare changes against a snapshot and conditionally replace the metadata pointer. A stale writer must revalidate. |
| [SQLite isolation](https://www.sqlite.org/isolation.html) and [PostgreSQL isolation](https://www.postgresql.org/docs/current/transaction-iso.html) | SQLite serializes writers. PostgreSQL's default isolation allows successive statements to see different states. Sequence allocation is not transactional. Increasing IDs alone do not establish commit order. |

## Proposed decision

**Choose B for v0. Use one authoritative store per project: SQLite locally or PostgreSQL for shared work.** Keep two histories: durable arrivals and a linear chain of reviewed revisions. A preview is a proposed change against a specific base, not another branch. Keep the accepted change, its rationale and its inputs with the revision.

With a connected store and one maintainer, this choice keeps the report, review and query path together without a separate synchronization protocol. The price is implementing history, comparison and recovery ourselves. This is a simplicity judgment, not a throughput claim. An independent project review reached the same recommendation and challenged the failure cases below. Agreement is not evidence that the design works.

**Save the finding, not the workspace.** A contributor can stop at a sentence. If a maintainer discovers evidence worth handing off, use an ordinary pending receipt to preserve the permitted bytes or an accessible immutable reference, source pin, rationale and unresolved question. This is explicit, not automatic draft capture. It does not adopt the interpretation. A locator that only works on the author's machine is not a recoverable handoff.

### What both backends must demonstrate

Use the same synthetic case on SQLite and PostgreSQL. Check what clients can retrieve, not whether an agent reaches a preferred conclusion.

| Exercise | Required result |
| --- | --- |
| Lose the reply to submission or adoption. | Make the request key recoverable before sending. Check the committed result before stale-state checks. Same key and input returns that result; changed input conflicts. Another key with identical wording is a new report, not proof of independent support. |
| Interrupt adoption before or after commit. | Before commit, no part of the change is visible. After commit, the revision, evidence, links, dispositions, head and retry result are all visible. A retry creates no second revision. |
| Read R7 through event 40, then add an unlinked note and a linked challenge. | At event 42 the default short read still shows R7, now with the challenge beside the affected claim and a separate unlinked count. Replaying the earlier view shows neither arrival. A reviewed-only read excludes both explicitly. |
| Correct a selected report before publication. | The correction gets its own receipt and atomically advances the affected input's review version even if its disposition stays pending. The old preview fails. An unrelated note does not invalidate it. |
| Publish first, then correct. | R8 stays intact. The ordinary view shows a pending challenge beside the affected conclusion. Unlinked conflicting text stays discoverable in the inbox but cannot reliably invalidate a preview. |
| Withdraw only the proposed remedy. | Even within one note, distinguish the remedy from the observation before preparing separate previews. Only the preview using the remedy fails. The remedy stays withdrawn. |
| Remove the maintainer's workspace after the explicit handoff. | A new client can recover the pending evidence and its limits without adoption. If the evidence is unavailable, say so; do not substitute current content or infer a negative result. |
| Submit under R8 after reading R7. | Record the project UUID, R7 as the reported basis, R8 as the head at receipt and any later adoption separately. An omitted basis is unknown. A stale R7 publication cannot overwrite R8. |
| Reconstruct the review. | Preserve the parent, author, reason, exact inputs evaluated, what still holds and what remains open. Mark unchanged assessments with their actual last review. Neither the last revision seen nor the inbox cutoff proves evaluation. Processing a report does not verify its claim. |
| Narrow one assessment used by two consumers. | One needs a warm run; the other uses a separately verified cold run. Retrieve the changed assumption, both dependency paths, the remaining warm check and the independent cold evidence. An unrelated third task has no such link. |
| Compare an old proposal and a deletion. | Supply each proposal's own base and tip in the fixture. Return absent at both, present then absent, and missing history as distinct observations. Do not attribute a later file to an older branch. No Git integration or inference about a merged system is required. |

Correct an adopted mistake with a later revision, preserving earlier readings. Do not require branches, automatic merges, a PR service, persistent workspaces or a particular physical snapshot layout.

### When to reconsider

Git is the strongest alternative if maintainers already publish through repository review. Reconsider it if the same two-device handoff, lost-push recovery and correction races work without extra relay or custom coordination, or if disconnected writers must exchange edits. If losing prepared work proves costly despite explicit handoffs, try saved proposals before branches. Revisit a versioned engine if parallel reviews routinely require expensive reconstruction. Revisit the hybrid only if both external Git approval and non-Git intake are indispensable.
