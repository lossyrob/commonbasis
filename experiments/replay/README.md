# Rebuild one reader's inputs

Choosing what to investigate? The [Simplex research factory](../factory/README.md) describes how we run and review a research period.

[Would a late instruction waste a test slot?](interventions/README.md) compares twelve dispatch lists with the actual checkpoint runs.

[Can a clean merge still block an upgrade?](combination/README.md) follows two Saleor proposals from concurrent work to a deployment choice.

[Who can waive the restore?](attribution/README.md) holds a reviewed note fixed across three handoffs and checks which decision applies.

[The owner decided. Who still sees a question?](reconciliation/README.md) follows a local validation plan through maintenance and two client upgrades. The archived handoff can be read offline.

[Does an earlier review still apply?](returning/README.md) tests a late qualification on another thread and [a new decision with no new ticket](returning/scope.md).

[What arrived since the last read?](intake/README.md) follows an upstream report through a pending upgrade and a [handoff through the proposed CLI](intake/handoff.md).

[What can a recipient use?](first-use/README.md) replays an update in existing checkouts and a controller switch with a retained file.

[When does shared evidence change the work?](pilot/README.md) follows later work through a broker check, a deployment change and a cross-project migration.

The [shutdown comparison](../../docs/iterations/64-shutdown.md) separates observing a successful run from deciding whether a replacement check protects future runs.

The [test coverage study](coverage_cases/README.md) compares direct search with earlier notes and file references on both sides of a change.

The [implementation study](indirect/README.md) follows a display change into the audits that depend on it. Its historical check asks when a requested message actually reached a reader.

The [Cargo study](historical/cargo/README.md) checks whether an earlier compiler error can conceal a new panic when both commands fail. [Repeat the evidence checks](historical/cargo/REPLAY.md).

[Compare two readings](#what-arrived-between-readings) · [Read the same evidence with later annotations](#read-the-same-evidence-with-later-annotations)

This is an experiment in exchanging small histories between tools. The [design and test](../../docs/iterations/38-replay.md) describe what it can establish. The README alignment experiment still runs separately.

From the project root, try these on the fictional guide.

```sh
python3 -B experiments/replay/view.py historical 09:22
python3 -B experiments/replay/view.py reconstruct 09:22
python3 -B experiments/replay/view.py historical 09:30
python3 -B experiments/replay/view.py historical 09:30 --omit a2
python3 -B -m unittest discover -s experiments/replay
```

Supply only the selected output and the task to a reader. The full file, IDs of removed records, tests and run notes could suggest the answer. Use neutral identifiers in a blind comparison. Keep scoring and run outputs separate. This small fixture gives every reader access to the same sources.

## Three ways to read one history

Each line of [guide.jsonl](guide.jsonl) identifies a single version or interpretation. Times are UTC to the second with uppercase T and Z and fixed-width fields. Short times above refer to 12 January 2026. Pass a full timestamp such as `2026-01-12T09:22:00Z` with `--history PATH`. The comparison reader in [independent.py](independent.py) assumes valid records, mode and omissions. Its SQLite query relies on this exact timestamp order.

* **historical** asks what the store could supply. Require availability and recording by the cutoff, inclusive. A null recording time means capture is unknown. This view cannot establish what a particular agent actually read.
* **reconstruct** asks what an eligible reader could recover from sources available then. Ignore capture time, leave that field out and supply no prior interpretations. Infer anew.
* **annotated** adds saved interpretations to a reconstruction. Supply a second cutoff with `--annotations-at`. Require availability and recording by that time for each assertion and require its exact basis to survive. An interpretation can be newer than its evidence. This view cannot establish what the original reader knew.
* **effective_at** says when the claim applies. A delayed report can describe an earlier event. A future commitment can be known today. This field never admits an input.

For each independent source `ref`, take the latest eligible version by availability. Keep each comment's own ref even when several share a parent `item`. A known edit without recoverable text needs a `gap` in place of `text`. It displaces the previous version. Do not use today's body to fill a gap. Represent independent events such as a merge separately. Tied availability for versions of the same ref requires resolution upstream.

An assertion has its own author, origin, scope and exact `basis` IDs. Include it only while all those versions or assertions survive and have content. Removing a visible assertion with `--omit` also removes its dependent interpretations. That conservative rule can lose a still-valid conclusion when a source changes. Reassess it separately.

A producer must first restrict records to one authorized audience, verify dates, recover versions, and check for hindsight in the text and metadata. The selector validates the whole input and cannot detect absent records, untruthful timestamps, omitted dependencies, access changes or revealing prose. Keep the originals at their source. This example uses small, shareable text inline. It does not implement collection, access control or a replacement project store.

## Read the same evidence with later annotations

```sh
python3 -B experiments/replay/view.py annotated 09:22 --annotations-at 09:26
python3 -B experiments/replay/view.py annotated 09:22 --annotations-at 09:45
python3 -B experiments/replay/view.py annotated 09:40 --annotations-at 09:45 --omit a2
```

Annotated output starts with a `view` line stating both cutoffs. Keep that line with the evidence. The other modes still return just the records. At 09:22 with annotations through 09:45, the later reading of the assignment appears. The publication confirmation is still out of bounds. Omitting a2 in the third example removes the dependent a3 but leaves the independent reading a4 of the same note. [Results and limits](../../docs/iterations/41-annotations.md).

## Compare a run

[Guide runs](guide-runs.jsonl) is an output log. Each row gives the selector commit, UTC cutoff, mode, omissions, ordered input IDs, byte count and SHA-256 of the actual file supplied. The remaining fields summarize each reader's first answer by edition. They are human-readable assessments, outside the selector. The [reading notes](../../docs/iterations/38-replay.md#eight-readings) give the prompt and limits.

Compare the selected IDs first. The file digest is a check on this exact rendering only. The recorded files use one sorted-key JSON object per line, ASCII escaping, default spaces and LF after each object. The CLI can produce platform-specific newlines. A different tool can select the same evidence without producing matching bytes. Don't overwrite the old receipts if a future tool changes its rendering.

## What still supports a conclusion?

Try the following on the guide. Give readers just one selected input each. Keep the intervention and assessment separate from their evidence.

```sh
python3 -B experiments/replay/view.py historical 09:40 --omit a2
python3 -B experiments/replay/view.py historical 09:40 --withhold s4
python3 -B experiments/replay/view.py historical 09:40 --withhold s4 --withhold s5
python3 -B experiments/replay/changes.py historical 2026-01-12T09:45:00Z 2026-01-12T09:51:00Z --basis
```

`--omit` removes an interpretation. `--withhold` removes a visible source version with text. Neither revives an earlier version. In both cases the selector also removes interpretations that require a removed input, including dependencies through other interpretations. The remaining sources can contain independent or repeated statements. These controls simulate unavailable evidence and do not provide access control or redact other text.

For a dated comparison, `--basis` lists each lost interpretation’s earlier direct inputs. Follow an absent interpretation by ID to see its own inputs. Retained means the exact input survived. It makes no claim about the sufficiency of that evidence. A newly available version needs separate inspection. See the [six readings](../../docs/iterations/44-support.md).

## A pending change in Simplex

The [handoff](handoff.jsonl) has 13 source versions and events from this repository. Try the same selector on a real exchange. At 14:24 the issue comment and the merge event disagree. By 14:24:12 the comment catches up.

```sh
python3 -B experiments/replay/view.py reconstruct 2026-12-15T14:24:00Z --history experiments/replay/handoff.jsonl
python3 -B experiments/replay/view.py reconstruct 2026-12-15T14:24:12Z --history experiments/replay/handoff.jsonl
```

These are retrospective inputs. Historical mode returns no rows because none has evidence of capture by Simplex at that time. The [timeline and worker observations](../../docs/iterations/39-handoff-replay.md) cover the source selection, constructed variations and limits on what a worker could see.

## What arrived between readings?

For the same audience authorized to see both views, compare the endpoints of one archive. Use full timestamps. In annotated mode supply both `--notes-start` and `--notes-end` too.

```sh
python3 -B experiments/replay/changes.py reconstruct 2026-12-15T14:21:32Z 2026-12-15T14:21:45Z --history experiments/replay/handoff.jsonl
python3 -B experiments/replay/changes.py historical 2026-01-12T09:45:00Z 2026-01-12T09:51:00Z
```

The first example adds a PR and a reference without replacing anything. The second replaces one source version and leaves three interpretations absent. `added` holds new records. `replaced` pairs each prior source ID with the newly visible version of that reference, including gaps. `absent_assertions` lists interpretations that lost support in the selected view.

Keep the full view available. The comparison leaves out unchanged records and any intermediate versions absent at both endpoints. It cannot detect edits made in place to the archive itself. Preserve immutable versions. An arrival can prompt inspection without establishing completion. See [the returning worker comparison](../../docs/iterations/43-arrivals.md).

## When a new order arrives

Rebuild the fictional [successor readings](../../docs/iterations/46-successor.md) from the guide at 09:51 UTC and independent extensions. Choose one case from A through F. The ticket and records together contain exactly the same bytes as the combined view.

```sh
python3 -B experiments/replay/successor.py A ticket
python3 -B experiments/replay/successor.py A records
python3 -B experiments/replay/successor.py A both
```

The [receipts](successor-runs.jsonl) list the files read, byte counts, SHA-256 of the concatenated input and a coordinator’s summary of each response. The tests verify the inputs. Scoring a response still takes judgment.

## After a question has been sent

In the [follow-up](../../docs/iterations/49-rulings.md) the editor has already been asked about Blue. Choose one register (`open`, `answered`, `partial`, `scheduled`, `reminder`) independently of the shift summary (`asked` or `granted`). The two inputs can disagree by design.

```sh
python3 -B experiments/replay/rulings.py open granted desk
python3 -B experiments/replay/rulings.py open granted register
python3 -B experiments/replay/rulings.py open granted together
```

The [responses](ruling-runs.jsonl) retain each worker’s wording, with the file names and reported register IDs in separate fields. The digest covers the concatenated input in UTF-8. A matching digest verifies the reconstruction. It cannot authenticate a session or prove how a response was reached.
