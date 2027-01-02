# What would we miss if the whole plan passed?

Before choosing the next work, ask a specialist to recover the project's purposes and name one choice they could change. Give the specialist an authorized project and the proposed decision. A task ID is optional. With the [participant tool](participation.md#configure-once) and a project-wide catalog grant, start with one read.

```json
{"op":"design"}
```

Inspect the purposes before supplying the queue. Follow `next` until null at one `at` pin. The first pages favor different ideas. Read the unsorted history of one idea with the corresponding `reads` entry. Use `open` for exact contributions, sources, scope, review inputs and linked replies. A `claim` read shows each revision of a reached claim, including revisions that replaced every earlier input. Inspect `standing`, `replies`, `forks`, `gaps` and any `later` pin before relying on the result.

## Start independently

For an independent challenge, give a fresh reader the ordinary project entry, authorized cut and decision **before** sharing a curated list, prior verdict or this worked example. Have them record eligible sources, versions, competing readings, a plausible failure and what would leave the plan alone. Preserve that first account. Look beyond the links, especially at later qualifications and work outside the queue. If the project store is empty or unavailable, this route still works. Record which history or pending reports could not be inspected.

For a public checkout, one way to freeze an inventory is to keep the commit ID and list the paths before selecting sections. For this historical exercise use the pinned tree and its ordinary README and review links. These commands require the local Git object.

```sh
cut=00338a3762b65bc9b0dccfd55341da6e4b54e2e4
git ls-tree -r --name-only "$cut"
git show "$cut:README.md"
git show "$cut:REVIEW.md"
git grep -n '^## ' "$cut" -- docs/intent
```

To compare with the catalog, pass a map of exact permitted locators to independently checked revision **labels**, using null for unavailable sources. Include newly available sources even when you expect no link. A fragment and its containing document are different locators.

```json
{"op":"design","sources":{"docs/intent/conversation.md#u12":"00338a3762b65bc9b0dccfd55341da6e4b54e2e4","review/changed":null,"review/new":"r1"}}
```

`coverage` covers the entire reached set before filtering. Check `unseen` against the eligible list, `unavailable` against actual access and `changed` against the earlier receipt versions. Each item's `original` compares labels only. An omitted locator remains unchecked. Compare the actual source, including surrounding text, a superseding decision and whether the reader can recover it. The tool never opens a supplied locator. Silence about an original cannot establish that it still holds.

## Try a decision in different words

```json
{"op":"design","question":"Could we overwrite the bytes under the current key?"}
{"op":"design","idea":"resolution"}
```

The question ranks by word overlap and keeps unmatched ideas available. A specialist connects the [broad outcome](intent/design-review.md#progressive-resolution) to the [storage choice](design/conditions.md#when-a-relationship-needs-its-own-history). If someone must reconstruct yesterday's review after an edit, replacing the only copy destroys that option. Ask whether the old passage can still be opened. Rebuilding a disposable index over retained versions can leave that guarantee intact. A separate history browser can wait until a real retrieval problem warrants it.

Send the strongest question with the decision it could change, the reason to ask now, an example that defeats the proposal, a nearby exception and the smallest discriminating check. Let the owner judge applicability, priorities and risk. A missing link by itself warrants investigation only if that could matter to the choice.

## Compare with work

Give attributed reports, including other plans, capable alternatives and explicit deferrals. This example uses invented reports.

```json
{"op":"design","work":{"reports":[
  {"idea":"participation","state":"served","by":"example reader","source":"guide","revision":"r1","reason":"The guide already asks for feedback."},
  {"idea":"resolution","state":"deferred","by":"example planner","source":"plan","revision":"r3","reason":"Current storage is reversible.","revisit":"Before allowing replacement of the only copy."}
]}}
```

Use `planned`, `served`, `deferred`, `missed`, `weakened`, `misread`, `unknown` or `challenged`. Keep conflicts. Check each report's scope, authority, original and date. Distinguish a reachable source the investigator missed from one they read and misunderstood. A deferral needs a `revisit` condition. `work.unmapped` gives reached ideas without a report or declared link. `work.outside` gives reported or linked ideas absent from the reached set. A mapping can be wrong in either direction.

For a recorded [workstream](workstreams.md), add its exact proposal event, receipt and the investigator's proposed links to check IDs, replacing the example values.

```json
{"op":"design","work":{"proposal":17,"receipt":"00000000-0000-0000-0000-000000000001","links":{"learning":["effect"]}}}
```

At that pin the reader passes the named proposal's checks, prerequisites, claims and attributed results to [reconciliation](outcomes.md). Each check is considered as a use. Inspect `work.stream.consumers` for unproven checks, changed claims and unmapped dependencies. No single report, competing reports or a reconsideration prompt leaves the corresponding result unproven. Check `reports`, `results`, `other_claims`, `suggested` and the original proposal. A proposed check can be complete within its scope and leave a broader outcome open. A different proposal requires its own calculation.

For instance, the [README task](../work.json#L163-L168) concerns wording. The [maintenance guide](maintenance-practice.md#leave-a-return-checkpoint) already asks for reports of misses, impact and cost. What would show a lesson actually helped on the next use? For a new review source, [test a reply absent from the summary](design/overview.md#what-a-maintainer-inherits) and a feed that already includes every reply. Investigate whether a separate read changes a consequential decision and count its cost. Avoid adding a duplicate feedback form.

### Challenge an apparently complete plan

Imagine a plan whose sole check proves that a reader can reopen a disposable project. The evidence may establish exactly that. Would the work also keep a shared project usable after a correction? Would a successor find it? Start with the strongest applicable original and its later qualifications. Link the check to the intended outcome if that is what the planner meant it to serve. Leave out a genuinely absent outcome on the first comparison.

* `work.unmapped` names reached ideas still lacking a link or report. Investigate them against the original sources. An intention that never reached the store can also be missing from this list.
* `work.links_without_assessment` identifies mappings without a separate reading of adequacy. Even a check with no unproven prerequisites can cover only the disposable copy.
* After checking, give an attributed `weakened` report for a narrower substitute or `missed` for an omission. Explain what would still fail, where the authority comes from and who could decide. `work.concerns` preserves these reports alongside misread, unknown or challenged accounts, including when someone else reports success.
* Check a `served` report against the other effort's actual result and audience. Honor a genuine `deferred` decision until its stated condition arises. An unsupported claim of coverage can itself be challenged. The comparison creates no tasks.

Keep the first reading and the return after corrections. Compare the actual choice, the unchanged neighboring case and the evidence that would reopen each.

## Preserve a distinction

A sentence with its permitted source and attribution can remain pending without a task. A note containing the word “design” can be reached as a lead. For a stable subject, preview a [structured observation](participation.md#offer-a-distinction) with two subject strings. This example records a public question from the founding review.

```json
{"op":"preview","original":{"subjects":["design/1","idea:independent-challenge"],"source":"docs/intent/design-review.md#independent-challenge","revision":"00338a3762b65bc9b0dccfd55341da6e4b54e2e4","passage":"If we're using a cache, they're all telling themselves the same story, which can be a problem of its own.","conditions":["by:Rob","role:purpose","refers:Reusing a prior interpretation"]},"changes":{}}
```

When authorized, inspect the preview and send the returned `submit` object unchanged. Keep the request ID for `recover` after any uncertain outcome. Reconcile the same request before attempting anything else. With the receipt and a fresh pin, offer a separate interpretation of what this might mean for the current decision.

```json
{"op":"preview","mode":"alternative","at":"PIN","receipt":"UUID","changes":{"proposition":"Give reviewers original inputs separately from a cached verdict.","scope":"Investigations seeking a missing premise","rivals":["A routine replay may benefit from the prior answer."],"check":"Can the second reader derive the eligible inputs independently?","conditions":["by:example investigator","role:interpretation","commitment:proposal","because:Two reviews can share a blind spot.","counterexample:Both readers use a list missing the same reply.","exception:A byte comparison against a known digest."]}}
```

Use `correct` on the exact receipt for a successor. Narrow the scope explicitly. Keep independently revisable parts or relationships as separate findings, using `cite` to link them. A rival interpretation can use `alternative` on the same original. A second proposed successor produces a fork. Check objections, partial withdrawals, corrections and subsequent replies even when a newer record exists. A [separate review](upkeep.md#find-and-review-the-distinction) can publish an assessment within its grant. Reviewing the words cannot grant human assent, establish authority or settle another use.

The convention uses ordinary upkeep v1 fields. Add one `design/1` subject and one `idea:` slug of up to 64 lowercase letters, digits or hyphens, starting with a letter. Other subjects can suggest alternate vocabulary. In `conditions`, each optional label below may occur once.

| Label | Meaning |
|---|---|
| `role` | purpose, interpretation, qualification, relationship, question, evidence, proposal, decision or objection |
| `by`, `refers`, `authority` | Attributed origin, what a passage responded to and evidence of the relevant mandate. The recording account and reporter remain separate. |
| `commitment` | stated, endorsed, preference, open, proposal, deferred, disputed, withdrawn, outside or unexamined. Requires `by`. Deferral needs `because` and `revisit`. |
| `coverage` | Curator's treatment of a source as used, disputed, deferred, outside or unexamined. Give the reason in `because`. |
| `because`, `decision`, `question`, `counterexample`, `exception`, `revisit` | Curator's rationale, choice, possible failure, unaffected case and conditions for another look. |

Treat all labels as contributor reports. Preserve the original wording apart from the curator's explanation. A detailed proposal can be tentative and a broad direction firm. With private sources, use only an authorized reference and permitted extract. If even disclosing a reference is outside the grant, leave it at the source.

## Recheck and hand off

Repeat the read, supplying the previous complete `ref` as `before`, current sources and work, and omitting `at` to use the current cutoff. Keep your last **assessed** result separately. The reader reconstructs the old inventory, checks its sealed reference and reports added, absent and revised receipts plus changes to declared sources and work. A page of results cannot show which distinctions someone relied on. Check changed grounds against the actual decision, including unaffected work. On a new grant, build, restored history or changed generation, start fresh. Do not transfer seals between readers. Compare independently recovered versions and sources. After a reader upgrade, reconstruct the earlier cutoff with the new reader to establish a comparable reference. Keep the original assessment separately.

Both routes verify the native workstream and reconciliation pins. The work version includes the proposal basis, entries, assessment revisions, related claims, replies and results. It excludes the current read pin, navigation instructions and whether a claim was carried forward merely because the overall review head advanced. A new cutoff alone leaves `changes.changed` quiet. An unrelated arrival can still matter outside the declared work, so check the source inventory separately.

Six items fit a page. The catalog starts at the design subject and indexed word “design” and follows the [bounded links](upkeep.md#find-and-review-the-distinction). One passage can add many locators for labels, source, replies and citations. The reader divides each round into batches of up to 512 locators at the same cutoff. Linked input checks and participant `look`, `open` and structured previews use the same batching. It checks up to eight rounds with 8,192 distinct locators per trace and up to three passes for replacement claim inputs. Limits also include 512 reached receipts, 512 candidate events in one native lookup, 64 work reports or proposal checks, 128 KiB per design request and 256 KiB for a work comparison. Broad searches can stop earlier on index, unindexed tail or byte limits.

**An empty inventory with a gap is inconclusive.** A failed batch or an overfull lookup can leave no cards for the entire project. For example, 513 reports on the design subject already exceed a single native lookup. Plain notes containing “design” can also count. The `idea` filter on `design` applies after discovery, so it cannot shrink that search. Advice requiring the design sweep holds while the gap persists.

For one idea, bypass the broad search with `{"op":"locate","idea":"independent-challenge"}`. This reads the literal `idea:independent-challenge` subject directly, even if the global inventory is too large. Follow the offered `original` reads. These leads omit indirect links, so verify reviews, changes and standing separately. This lookup has its own 512-event limit. If it also fails, use a precise source or receipt, an earlier permitted cutoff for historical work, or the original documents. An earlier successful read cannot establish present coverage.

## Resume a large investigation

An approved [participant profile](participation.md#register-one-fixed-tool) with both `catalog` and `full-prefix` can read through the whole authorized event history. This retains project data in the host's private view directory. A catalog-only profile cannot start it. The trusted client must support the actor-bearing empty catalog read, pinned `changes`, and, for proposal comparison, `workstream` and `reconcile`. The empty catalog check first appears in [2f67a55](https://github.com/lossyrob/commonbasis/commit/2f67a55bd68631bfe7e02ca9a26e0ecc25f8b16f). Use the updated archive with a verified compatible client. The [96a2e5b7 client](https://github.com/lossyrob/commonbasis/commit/96a2e5b7dad72b2b9c15fe6f80130199b7732395) exercised this read path on both stores.

With an earlier client such as [e17b09a](https://github.com/lossyrob/commonbasis/commit/e17b09a4aae03a2964c39a7ddc5243e470176435), an independently authorized operator can inspect `history --at PIN --limit 100` and `inbox --at PIN --limit 100`. Follow each command's own `--cursor` to exhaustion at that pin. Check the combined events for gaps. That client lacks the participant account check and the newer writer protocol. Keep the direct investigation separate. A direct note needs its own authority.

```json
{"op":"design","history":true}
```

1. Save the **full** `at` from the first response. To make the first call repeatable even after losing the reply, start with `at` from `consult`. Each call checks at most 500 new events, reducing the page if necessary. While `progress.remaining` is positive, the ordinary continuation has `hold:true`, a gap and `next`. It contains no inventory, comparison or reference. Resend `next` unchanged. After interruption, repeat the last pinned request. A failed page rolls back and supplies `retry` instead. Check the failure and authority first. On any denied or failed read keep coverage open.
2. At zero remaining, inspect `gaps`, `forks`, `coverage` and `later`. The event scan is finished. Reading the results is separate. Follow `next` through the six-item pages. Select an `idea`, `question`, `claim` or reached `receipt` at the same pin to narrow the display. The receipt read includes the original event. Follow its related reads, including the latest inputs of a claim and objections to those inputs. The ordinary `open` or `claim` reader can still exceed catalog bounds.
3. Add `sources` and [compare work](#compare-with-work) as above. Keep the assessed `ref`. Send the returned `recheck` to compare with this reading at the latest cutoff. To use an earlier assessed result, repeat with `history:true`, its reference as `before` and no `at`. References belong to one route and profile. Compare separately across routes. Check any changed premise against the actual choice. A separate protected return requiring a bounded design sweep still holds if that sweep fails.

The reader verifies continuous receipt and publication numbering at a fixed cutoff, including unindexed events. It follows the design subject, declared upkeep keys, plain design words, replies, matching sources, references, reviews and replacement claim inputs until no new leads remain. Plain words use the Python upkeep tokenizer. Native and Python Unicode word boundaries can differ. Check a decisive original directly. The specialist still needs independent sources to identify missing or misleading accounts.

The host keeps a rebuildable `design.sqlite` in the dedicated private directory. It checks the saved boundary against the store and verifies the retained history against a profile-bound seal. It relies on the approved continuous history generation. Use a fresh private directory and approval after a changed profile, restoration or divergence. The reader never rebuilds the shared catalog. Allow memory and disk for the full history, two kept interpretations and the one lookup a [decision account](account-reuse.md) keeps, including later growth. The 128 KiB request, 512 source labels, 64 work reports or proposal checks, 256 KiB work result and 8 MiB transport limits still apply. Both design routes reserve request space for a full pin, offset and prior reference before offering follow-ups. If the reader asks you to split, keep the same pin for smaller groups of sources or reports and compare each group with its own earlier reference. A single oversized event or unusable proposal can leave a check open. Read the history without `work` to separate these questions.

**Every completed read checks all retained history.** The reader hashes each retained event against the seal, including events after the selected cutoff, and refuses the read if any differs. The answer still uses only events up to that cutoff. The first completed read at a cutoff reconstructs the interpretation from those events. The reader keeps it in the same private file, sealed to the profile, the cutoff, the history up to that cutoff and the Python runtime. A later read at that cutoff reuses it instead of decoding those events again. One case is excepted. Where the events up to a cutoff hold a declaration nested more than 32 levels, what a read makes of it can depend on how the reader was started. The reader keeps no interpretation at such a cutoff and reconstructs on every read, so a reference saved through one entry can hold when rechecked through another. See [the design reader at such a cutoff](account-reuse.md#the-design-reader-at-such-a-cutoff). A read still decodes the boundary event it compares with the store, and one original when a receipt is opened. Sources, question, selection, page, work comparison and an earlier reference apply on every read and are never kept, so a kept interpretation stays even when the request that built it later fails for another reason. Keeping or reusing an interpretation changes no returned response. Each has the content and size it would have from a reader that reconstructs every time. The host keeps two interpretations at most, preferring the cutoff being read and the one named by `before`. The reader reconstructs a missing interpretation, or one kept under another runtime, and reports it under `--measure`. If the private file declines the write of a reconstructed interpretation or cannot complete it, as when the file is locked or its disk is full, the reader still answers from the history it just checked. That interpretation is not kept, so the next read at its cutoff reconstructs again. Interpretations kept earlier stay. Only that write is excused. A changed grant or view, damaged history, a private file that is malformed or cannot be read, and a page that cannot be committed still stop the read. Each completed read also authenticates every interpretation kept under the current runtime, needed or not, and refuses if one fails its seal. It authenticates the lookup a [decision account](account-reuse.md) keeps in the same file on the same terms. Event text that was re-encoded is refused too, even where it would decode to the same event. Use a fresh private directory after either refusal.

**A reused interpretation repeats one reading.** It shares any omission in that reading. A fresh private directory only repeats the reconstruction. To test the reading itself, [start independently](#start-independently) and compare the native history and the original sources.

For cost checks, the operator can use `--measure`. Count native calls and bytes alongside `progress.added` events, `continuity` rechecks and `writes` to private tables. For a history read, `--measure` also reports the local work as `work.history`, beside the response. `decoded` counts retained events decoded to rebuild an interpretation, open a receipt or answer a decision account. The boundary event stays under `continuity`. `hashed` and `hashed_bytes` count the events and bytes checked against the seal, and `checked_bytes` the kept text authenticated. `rebuilt` and `reused` count interpretations, `reused_bytes` the kept interpretation text parsed, `retained_bytes` the text written, `retained_writes` the private rows changed to keep it and `unsaved` the saves that failed, of a reconstructed interpretation or of the lookup. `indexed` counts the events whose search keys were computed and `lookup_bytes` the kept lookup text parsed. `writes` still counts only the rows changed with a fetched page. The response carries none of this local work, so reporting it cannot push an answer past the 8 MiB result limit. `work.history` is absent when the request read no history, and when it would carry the measured line past 8 MiB. Read an absent `history` as unmeasured, never as zero. A reused interpretation still pays for the check of all retained history, for authenticating and parsing the kept text, which grows with the reached cards, and for ranking every reached card. While saves fail, a completed read at a cutoff with no kept interpretation reconstructs again, and a save can wait on a locked file before the reader gives it up. Measure each before assuming a repeat costs less. Native catalog counters exclude history paging. Count incomplete attempts, result pages read, source inspection, maintenance and operator decisions separately.

The [disposable check](../tests/design_scan_case.py) includes 513 matching receipts, a later correction, process interruption, a changed claim input, a withdrawal between reads and an unaffected installation check. `--all-pages` compares every returned receipt and finding digest with an independent native inbox. The claim history is checked separately. From the repository root with a trusted client, use a disposable environment with Docker available for the TLS case.

```sh
python3 -B tests/design_scan_case.py /absolute/path/to/commonbasis --all-pages
python3 -B tests/design_scan_case.py /absolute/path/to/commonbasis --postgres --all-pages
```

### What the resumable check measured

In a disposable run on each store, the reader checked 500 events, then stopped. A separate process exited after retrieving the remaining 20 events and before saving them. The pinned retry added only those 20. It found the correction beyond candidate 512 and kept the later withdrawal out of the earlier view. At event 521 the recheck exposed that withdrawal on a replacement review input. The original handoff required another look and the installation account stayed unchanged. All 516 reached finding digests matched the independently paged inbox. Both claim revisions matched native history.

| Completed exchange | Native calls | New events | Private row changes | Native response bytes on SQLite | Native response bytes on TLS PostgreSQL |
| --- | ---: | ---: | ---: | ---: | ---: |
| First page | 5 | 500 | 7,041 | 511,606 | 511,626 |
| Retry and compare | 9 | 20 | 235 | 23,987 | 24,057 |
| Recheck at new pin | 8 | 1 | 6 | 5,057 | 5,097 |
| Replay at old pin | 8 | 0 | 0 | 4,376 | 4,416 |

These four specialist requests and responses totaled 23,299 JSON bytes on SQLite and 23,314 on PostgreSQL in this run. Counts vary with identifiers and labels. This run predates kept interpretations. Each completed read rebuilt the local interpretation. Kept interpretations add no native call and change no response. A rebuild now also writes one private row, reported under `--measure` and left out of these row changes. Private row changes include auxiliary tables. The bounded catalog alone could not answer the same question, even after indexing all events. Comparing its lower cost as if both had returned an adequate answer would be misleading.

The check now reads the local work under `--measure` as well. The retry decodes the 520 retained events once. The recheck decodes 521 and reuses the earlier cutoff for its comparison. The replay and later pages report no decoded event, and an opened receipt reports its one original. Each of these reads still hashes every retained event. After one retained event outside the requested page is changed, the read is refused. These are counts of work. They are neither timings nor evidence that a repeat is cheaper overall.

A separate small project checks work versions on both the catalog and history routes. An unrelated audit note left the saved work unchanged. Replacing an observed assessment with a contrary one changed the work and reopened the check. In the larger fixture the withdrawal changed only the design inventory.

Count separately that small project, the interrupted read, three profile setups for the larger exercise, fixture entries, shared test index rebuild, opening original inputs, two independent native history routes and the second investigator's 86 result pages. No production index maintenance was required. The example supplies the adequacy judgments and the later correction. It cannot establish what a specialist will notice, what work a planner will change or whether total maintenance and operator effort will fall.

## Reproduce the public example

Use a checkout with local Git history through [the sample revision](https://github.com/lossyrob/commonbasis/tree/00338a3762b65bc9b0dccfd55341da6e4b54e2e4). The maintenance guide has changed since that revision. The example reads its original text from Git. A source archive or shallow checkout can lack that text.

From the repository root with a trusted native client and Python 3.9 or later, create a **new disposable** SQLite directory. Only a catalog reader is registered for the sample. Use the temporary directory and credentials solely for this exercise.

```sh
D=$(mktemp -d)/example
python3 -B tests/design_case.py /absolute/path/to/commonbasis --sample "$D"
export SIMPLEX_HOME="$D/project" COMMONBASIS_ACTIVITY=off COMMONBASIS_HOST_LOGGING=off
echo '{"op":"design"}' | python3 -I "$D/reader.pyz" participate --profile "$D/reader/profile.json"
```

The [curator](../tests/design_history.py) checks the normalized source files at [the public cut](https://github.com/lossyrob/commonbasis/tree/00338a3762b65bc9b0dccfd55341da6e4b54e2e4), including text around each passage. It contributes 12 founding excerpts, 26 design review sections, eight further qualifications and six linked interpretations. Event order records curation, not the dates of Rob's remarks. The example makes no claim to cover all discussions. Read the actual surrounding text for multiple ideas in one section.

The [controlled check](../tests/design_case.py) adds a synthetic proposal, reviews, a fork and a withdrawal. Run it once on SQLite and again with `--postgres` for disposable TLS PostgreSQL. Supply `--older-pack` for the previous trusted archive and `--older-client` for an earlier native writer. Without them it exercises the older operations on the current build. The check compares authoritative events after isolated restore with the original offline and after rebuilding the catalog. It reports setup and tool traffic. Count curation, interpretation, extra source reading and any missed coverage separately when judging whether the method helped.
