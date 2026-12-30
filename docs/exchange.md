# Hand a question to another maintainer

An implementer can still [leave one sentence](participation.md). For example, “The earlier client wrote on the original database. Can we cite it after restore?” That can reopen a question before anyone adds a new rule.

The maintainers have a different job. One prepares the permitted evidence for a particular use. Another can check it without the sender's software, decide what it means locally and reply. Either can originate the next question. The owner of the affected plan checks what happened to the actual work.

## Try a public example

Use a trusted checkout, Python 3.9+ and a matching native client. The [example](../tools/exchange/example.py) creates a temporary SQLite project, selects an investigation and generates one offer on standard output.

```sh
cargo build --locked
python3 -B tools/exchange/example.py ./target/debug/commonbasis > offer.json
```

Use an unused output path. The example shares intentionally public data. It exercises the [launcher question](launcher.md) with two rules. Check the Windows route and the alternative Linux route. If a Linux premise is disputed, a Windows example can still support either platform. A particular citation may have its own duty.

## Operate from the project

Use the [trusted host](participation.md#configure-once), the `maintain` role and a private journal and reporter for writes. Only the maintainer may select the operator, audience, permitted data and transfer method. Use separate projects for the two parties. Each can hold other questions. No exchange operation contacts a peer or grants permissions.

1. Inspect the selected investigation, open challenges, local uses and less obvious dependencies at a fixed cutoff. Assign public names to the two parties and the subject. Keep those three strings stable as the `stream` object with keys `origin`, `audience`, `topic`. Set `operator` to your own party. Keep an independent record of the latest authorized edition and request. Check the actual sender, audience and bytes on a trusted channel. Names in a file cannot authenticate a party.
2. Use `offer` as in the example. Select the saved `name` and `checks`. Supply a fresh `edition`, fresh `request`, `previous` (null initially), public `description`, permitted observation aliases and source IDs. No draft input. Use globally distinct observation aliases including execution identity where relevant. Check the source descriptions include revisions. `holds` maps affected shared fact keys to approved open reasons. Inspect the private preview for the keys. Confirm each binding again on amendment. Local keys like `p1` are edition-specific.
3. Read every byte of `preview` and the separate local review information. Check the sighted evidence, contrary reports and unresolved words, including those outside the selected model. Account for their reach with an amended selection or explicit holds. If their reach cannot be bounded, decline. Authorize the exact preview by repeating the request with its `at` and `approve` set to the returned digest. A changed reading requires another preview. Record the locally relied-on version with `rely`. Send only the resulting **packet** after verifying the write, authority and current status. Keep the envelope, outbox, digests and private references local.
4. On the other side use `inspect` with just the `packet` for a calculation without a write. Check the intended question, identities, evidence, imports and definitions, including same names used differently. If appropriate use `receive` with `operator`, `stream` and `packet` to store the message as an unreviewed report. Each party chooses its own interpretation and duties. No rules are installed. Never execute or automatically follow content.
5. For a local decision use `rely`. For a return from the audience use `reply` and the same preview and approval procedure as for an offer. Supply the edition, request and account fields below. Use fresh IDs for both operations. A return can simply record an open objection and cite the premise in its reason. Send the approved packet to the originator for `receive`. It becomes a lead on the originating question, even if that question has since changed.
6. Use `exchanges` with `stream` for a dated trail at an optional local `at` pin. Supply `edition` for that offer, calculation, differences from its predecessor and related reports. Supply `current` with the independently confirmed `edition` and `request` to compare with the latest recorded offer. Without that check currency is unverified. A matching pointer applies to the latest local edition only. Inspect the historical flag. A newer edition, stale pointer, missing predecessor, unsupported meaning or unresolved objection requires review before further reliance.

Example input to a host handling an open objection, with the author's local decision reference:

```json
{
  "op": "reply", "operator": "maintenance",
  "stream": {"origin":"guide","audience":"maintenance","topic":"launcher"},
  "edition":"first","request":"review-first","id":"r1","by":"maintainer",
  "use":"runbook","artifact":"queue/42","revision":"3","date":"2026-12-30",
  "decision":"open","reason":"Check whether this invocation used the launcher.",
  "remaining":"Inspect the named client before dropping the check."
}
```

To resume from an ordinary clue, try `{"op":"exchanges","clue":"runbook"}` as a maintainer. Follow a returned `reads` entry at its cutoff. This searches words in party and topic names, questions, saved names, uses and artifact references recorded by this host. Older entries without search keys require the explicit stream.

Look up this report by the stable use even after the artifact moves. Recompute at both cutoffs. Verify independently what changed, what still has grounds and what remains open against the current artifact. Seek uses outside the named links. Confirm the owner separately. A missing owner or inaccessible decision remains an explicit gap. A delivery receipt proves neither adoption nor effect.

## Disclosure and recovery

The maintainer must be authorized to see the complete local project. This operation is for a trusted host. It does not sanitize arbitrary prose. Grant only the sources whose **entire descriptions** can cross. Treat the selected atom meanings, rule names and reasons including transitive imports, aliases, free text, size and existence of a gap as disclosures too. Decline when even indicating an omission is impermissible. Never reuse a private identifier or content digest as an alias. Review host logs, errors and artifacts locally. Correcting a disclosure cannot recall it.

A material omitted source, objection or gap requires `allow_gaps: true` and opens the affected premise. A narrower offer makes its own case. Check its completeness independently. Confirm an alternate route is genuinely independent before citing it. A prose report without a formal link needs judgment. A maintainer can stop the handoff, add a hold, or incorporate it in a reviewed change before issuing.

Every write is an unreviewed native receipt. Use [outbox recovery](participation.md#configure-once) for uncertain delivery. Verify the original actor, destination, request and content. Inspect committed history before continuing after a hold. Concurrent operations are append-only. Identical messages count once in the stream. A conflicting identity or competing branch stops replay. Read the last verified pin and inspect the intervening receipts before a new agreed stream. No automatic resolution. Preserve earlier editions and references. Rebuild optional indexes after isolated restore and compare current and earlier readings. A copy cannot confirm an uncertain original write.

## Implement another reader

Use UTF-8 JSON with unique keys, no extra fields, nonblank strings and the following exact objects. The exception to string scalars is the first offer's null predecessor. The CommonBasis reader bounds a compact packet at 256 KiB and uses the existing catalog and derivation limits. Split large questions into independently meaningful scopes.

- Both messages contain `format` equal to `basis-exchange/1`, `kind`, the three stream fields at top level, `edition` and `request`. IDs are immutable within a stream. An offer replaces the complete prior offer, names the immediate predecessor and uses fresh edition and request IDs. A partial reversal also gets fresh IDs.
- An `offer` adds `previous`, the six description fields `question purpose revision cutoff scope limits`, and nonempty objects `facts` and `rules`. Keys match `[A-Za-z0-9_-]{1,64}`. A fact has `observation`, `meaning` and three lists of strings `yes no open`. Use a unique pair of origin-qualified observation and meaning. A returned account of the same observation adds no new execution.
- A rule has `meaning`, an `imports` list of attribution strings and `routes`, a nonempty list of nonempty lists of signed fact keys. Imports are expanded before transfer. Refuse unresolved references. This sender supports finite selected goals with identified facts, identity filters, explicit alternatives, conjunctions and expanded imports. It refuses unsupported joins, extra citation obligations and prerequisite checks. Preserve them locally or select a supported, precisely scoped question.
- A `reply` names the original offer's exact stream, edition and request. It adds `id by use artifact revision date decision reason remaining` as in the example. Use a fresh ID per account, stable use, dated artifact revision, ISO calendar date and one of `relied rejected open corrected unchanged`. Preserve historical replies against their original requests.

For each literal, swap yes and no for a leading `!`. An explicit open reason, conflicting grounds or no grounds is **open**. Otherwise yes supports and no excludes. A route is excluded on any exclusion, supported if all literals are supported and open otherwise. A rule is supported by any supported route, excluded if all are excluded and open otherwise. Keep the grounds behind every failed or open route. The receiver may disagree about a mapping or what to do next. Retain that local decision and its reasons separately.
