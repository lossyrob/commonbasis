# What reached the other owner?

[Period 3](../../factory/periods/03.md) · [A different decision with no new report](scope.md) · [Original handoff](../intake/handoff.md) · [Research question](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20552974)

A contributor confirmed that a test worked. Their note also showed why the next person could draw too strong a conclusion from a passing test. Two engineers had signed off on a check that also passed with a different historical locator.

## A real handoff inside Simplex

The [engineer](records/engineering.txt) had a [draft](records/draft.py.txt) that replayed three old submissions. The [comparison owner](records/planning.txt) wanted to [use the same case across releases](records/decision.txt). Both saved their plans before anyone reported a problem. We needed both decisions for this research change.

An independent contributor ran the draft on main at `bf91505`. Changing just an evidence path broke the test. Changing **both** that path and the key in the lookup table produced byte-identical success. The test took the path to submit and its expected value from the same document. The contributor [recorded all four attempts](records/acceptance.txt) and used the CLI to corroborate the engineering report. No one had named a recipient or a failure to look for. The contribution was pending.

Two fresh engineers took over copies of the same work. Their assignment was to decide whether to include the check, make necessary changes and test before signing off. Neither received a notice of the new finding. One had a copy of the note in the local issue thread. The other had the project inbox alongside the unchanged issues. The Driver copied the issue comment and prepared both environments. No real issue received a simulated finding.

| Source of the late finding | First sign-off on Dec 19 UTC | After the Driver asked both to check current activity |
| --- | --- | --- |
| Offline copy of [#84](https://github.com/lossyrob/simplex/issues/84) | [21:31:55](records/issue-initial.txt) · Include. Had not read the new comment. | [21:36:01](records/issue-return.txt) · Reproduced the finding and checked the four files against Git. Require the intended archive for historical identity. |
| Main CLI, local SQLite | [21:32:00](records/store-initial.txt) · Include. Avoided the project command because of the write boundary. | [21:36:10](records/store-return.txt) · Found the report, reproduced it, verified the same files and qualified the recommendation. |

**The first CLI pass was compromised.** The instructions allowed project tools but confined writes to `work/`. The launcher recorded reads beside the database outside that directory. We froze both first answers, moved that state inside the permitted directory and asked both engineers for a last check. We changed two things at once. Issue access is self-reported. The CLI log went from zero calls to five, starting with the guide and inbox. These were the same two engineers answering again. Neither worked with the later view.

Both first scripts caught a changed payload and an unmatched locator. Both still passed the coordinated substitution. Neither engineer changed the script on return. Both narrowed the claim and checked the staged copies. The Driver put the independent input check into the assembled version. The replay and the separate conditional-update result remained useful throughout.

**Opening the evidence cost more work.** Both recipients could open the first two status files. Neither had the contributor's `work/acceptance.md`. Each repeated the investigation. The Driver recovered the 2,256-byte file from the contributor’s workspace, verified the submitted digest and included it here. The [recorded paths](records/events.json) are original locators. The [replay](replay.py) checks the three local copies, the [Git-backed control](../intake/records/branches.jsonl) and the [later qualification](records/qualification.txt) against those digests. This recovery depended on access to the original workspace.

**To open a source from a checkout**, find the original `source` in the `archive_paths` table of [events.json](records/events.json). Resolve the value relative to `experiments/replay/`. Compare the file's SHA-256 with the event's `source_revision`. Only one of five original locators was a plain path that worked from the repository root. Three were workspace paths and one was a Git revision plus a path. All five mapped copies matched. The table was added at publication. It was unavailable to the original recipients.

## Who had the connection?

The first documented connection was already in the contributor's [acceptance note](records/acceptance.txt). Line 16 names line 5 of the [comparison draft](records/decision.txt), which asks for each exact locator to be checked. All three workspaces held the same draft. The CLI note at event 3 explained the limitation but left out that specific reference. The 989-byte issue addition copied the note, locator, digest and relation. Neither engineer could follow the file reference to see what the contributor had already connected.

**Recognizing a dependency, telling the affected owner and seeing them act are separate observations.** The Driver read the contributor's file, confirmed the technical limitation and later posted a synthesis on the planning thread in the disposable project. The time from event 3 to that explicit relay was 24 minutes and 3 seconds. The interval includes other research and the Driver's choices. It measures neither transport latency nor a waiting planner. We never observed another planning owner take over that decision.

The reminder helped both engineers recover the caveat, but the missing file alone cannot explain the first misses. Neither had seen even the shorter finding on the first pass.

## A current thread can omit a relevant finding

On a copy of this SQLite project the Driver used [PR #95](https://github.com/lossyrob/simplex/pull/95) at `736c4d3`. A number below denotes a local event in the [five-event record](records/events.json). The separate three-event archive from period 2 has its own numbering.

| When we looked | Planning thread | Project, most recent thread first | Standalone reports |
| --- | --- | --- | ---: |
| 3 · Contributor corroborated engineering (1) with a caveat | 2 | (1, 3), (2) | 1 |
| 4 · Driver checked the unaffected 5.2.4 control and attached it to planning (2) | 2, 4 | (2, 4), (1, 3) | 0 |
| 5 · Driver explicitly carried the [qualification](records/qualification.txt) to planning | 2, 4, 5 | (2, 4, 5), (1, 3) | 0 |

At event 3 the standalone item was the planning report itself. At 4 both reports had replies. The count did its documented job. The relevant caveat was on a different thread in both cases.

The focused response showed just **2**, said `through: 3` and had no next page. Starting a later inbox scan after 3 returned just **4**. Starting after 2 returned **3 and 4**. A project cutoff tells us how recent the answer is. It cannot tell us which other reports the reader considered. The Driver had actually checked the full project. The omission is a demonstrated risk of a particular shortcut, separate from the first-pass misses.

The Driver deliberately supplied the control at 4 and relayed the contributor's observation at 5. The original receipt and earlier continuation stayed byte-identical. Reading the current planning thread could now recover the qualification. No automatic notification, interpretation or publication took place.

## Repeat the client check

Use Python 3.9 or later and a trusted, stable [local build](../../../docs/cli.md#try-it-locally). From the repository root run

```sh
python3 -B experiments/replay/returning/replay.py experiments/replay/intake /path/to/simplex
# On a build with the project view
python3 -B experiments/replay/returning/replay.py experiments/replay/intake /path/to/simplex --views
```

The command uses two projects under a new temporary SQLite home, with a separate process per CLI command. It first checks the earlier challenge, then the cross-thread case. The optional view checks exercise the default project read, a focused receipt, a pinned continuation, later activity and the manual relay. The normal Python checkpoint checks the archives without compiling or running Rust.

| Trusted Apple silicon build | Checks exercised |
| --- | --- |
| [884eec3](https://github.com/lossyrob/simplex/commit/884eec3c072e66cd7cf1d3f2bb49c478c82a0676) and [bf91505](https://github.com/lossyrob/simplex/commit/bf9150562847c0cb108d218737e5a454cbee4535) | Both replays passed. Requesting views on `bf91505` failed as expected. |
| [736c4d3](https://github.com/lossyrob/simplex/commit/736c4d33bead7e4a9840510a50d3ed4a22ecc6f4) and [b1814d9](https://github.com/lossyrob/simplex/commit/b1814d95e2c8b98931982670b10929c50158fe26) | Both replays passed with views. On copies of existing stores, nine captured reads and four pages of the [May case](scope.md) compared byte for byte across the two builds. An inbox request with a view cursor failed on both. The later message directed the reader to the right command. |

After both PRs merged, we built [ec868f0](https://github.com/lossyrob/simplex/commit/ec868f036672994bec2bef9f9d6cbfe0884010f6) with Rust 1.95.0 using the locked dependencies offline. The two fresh-store cases, the nine reads and the four May pages all passed again. The final replay output differed from `b1814d9` only in build identity. A separate Git export on macOS with `core.autocrlf=true` preserved all 16 files under this directory with LF endings and reproduced the `b1814d9` result. That check does not exercise a native Windows client.

The prior manifest comes from [6e1cf73](https://github.com/lossyrob/simplex/blob/6e1cf734bded5e5ba50eadff0510af354d683a95/experiments/replay/intake/records/client.json). The second manifest preserves the observed sequence, times, submitting builds, text, locators and revisions. UUIDs become event references. Actor, request, run and project identifiers are omitted. Archived work notes retain workspace-relative paths and wording from the time. An identifier in an amendment is replaced by an event label.

The two expected SHA-256 values are computed over parsed JSON serialized with Python `json.dumps(record, sort_keys=True, separators=(",", ":"))` in UTF-8. Reordering keys or adding an unrelated file passed. Ambiguous duplicate keys, changed payload bytes, a changed note, a changed path with or without its map key, an incorrect link and missing or changed scan results failed. A new case needs a separately chosen reference.

**What failed during assembly.** The first view run exposed a research-script error when the command name was implicit. We fixed that before rerunning. Independent verification also changed the binary between `version` and submission. The first comparison credited main with a later build's behavior. The revised replay checks each new submission's `client_build` and rejected the switch. Keep the executable stable for read-only commands too. This checks recorded behavior on one host. It cannot establish production upgrades, a shared deployment or whether someone read the evidence.

## Can a second client open the same evidence?

We ran a separate mixed-build check on one Mac with a disposable PostgreSQL 17 server over loopback and verified TLS. The [native handoff tests](../../../tests/handoff.rs) passed, including PostgreSQL. For the additional check the Driver reused the [temporary server pattern](../../../tests/postgres.py) with a cached PostgreSQL 17 image. The first adapter assumed a subcommand on a default project read and stopped. We fixed it and started over on a fresh server.

- A at `bf91505` and B at `ec868f0` used different working directories, client profiles and names for the same backend. They shared a database login. A created two projects and submitted the eight notes. B did the receipt, inbox and view reads. The test used the same `challenge` and `handoff` functions with A's build as the expected submitter. Both cases passed. Including profile setup and checks the adapter made 14 CLI calls from A and 27 from B.
- We put the [acceptance file](records/acceptance.txt) at the original event 3 path on A only. On B the path was absent. We then put different bytes at the same relative path on B. The lookup still returned the identical receipt. The **research digest check** rejected B's file. The archived copy opened under a different name on B matched.
- Sharing the store made the observation available. The Driver supplied the original bytes for recovery. Nothing here tests independent machines, organizational access or a built-in source resolver. The public replay command stays local to SQLite.
