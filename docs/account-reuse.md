# Repeat an investigation without rebuilding all history

A [decision account](decision-account.md) with `history:true` reads the private, checked event history that a [full-prefix investigation](design-knowledge.md#resume-a-large-investigation) retains. Each such request used to decode every retained event and rebuild the whole search index. A request now decodes only the events it reaches, and an unchanged work comparison decodes none. Every answer has the content and size it would have from a reader that reconstructs each time.

No grant, route, search key or result changes. This page is about local work on the host. It makes no claim about elapsed time.

## What the host keeps

The host keeps two kinds of derived text beside the retained events in `design.sqlite`.

* **One lookup.** For the whole sealed history it records the event numbers at which each search key occurs, which events are publications and which events could not be read. The keys are the ones an investigation already used: receipt, source, reply, declared term, plain word, exact 64-character mention, claim and review. The lookup is sealed to the profile, to exactly the events it covers and to the Python runtime. It depends on no cutoff, request, journal, source label or answer. A read at an earlier cutoff uses the part up to that cutoff. It is kept as valid UTF-8 text, with one exception. An unsupported declaration can still declare a key, and that key can hold half of a surrogate pair, which is not valid text. The same JSON is then kept as bytes, with that code point encoded as any other is, so every key comes back exactly as it was read.
* **The interpretation at a cutoff.** A work comparison needs the design inventory at its cutoff. It shares the interpretation the design reader keeps, under the same seal and the same limit of two.

The host keeps one lookup at most. It replaces the lookup when a read reaches events the lookup does not cover. The lookup grows with the number of events and of distinct keys. Allow disk for it as well as for the history and the two interpretations.

## What every request still checks

Reuse removes decoding and indexing. It removes no check.

* The grant, view and head are checked as before, and again before anything is saved.
* The boundary event is compared with the store.
* Every retained event is hashed against the seal, including events after the cutoff. A difference refuses the read.
* The kept lookup and every kept interpretation are authenticated under the current runtime, whether or not the request uses them. A failed seal refuses every history read on that view, a design read included. Use a fresh private directory after that.
* A cutoff must name the number of publications among its own events. This still refuses a handoff that reports a wrong earlier cutoff.
* An event is decoded from text that was hashed in the same read, and must carry its own position.

Nothing kept holds a judgment. Each request recomputes the native work reads, source comparisons, adequacy prompts, watches, route inventories, coverage and holds.

A lookup that is absent, or was kept under another runtime, is rebuilt from the checked events. Two conditions refuse instead. The first is a failed seal. The second is a lookup table in the wrong shape: more than one row, or a row outside its slot, whichever runtime kept it. The shape is checked on every completed history read, before a lookup is used, and again before one is saved.

## What the lookup leaves to each request

Whether the interpreter can parse a deeply nested declaration depends on how much call stack its reader has left. Two requests can make different things of the same event, and so can the two readers. Keeping what one of them made would carry it into the others.

So the lookup lists, and leaves out, any declaration whose JSON opens more than 32 containers inside one another. This bounds what is reused. A project may still record such a declaration, and nothing about it is dropped: the original, its keys and any unreadable-event gap all remain. An upkeep declaration nests three or four levels.

* **Each request reads a left-out event itself.** It reads it in the frame, and in the form, in which a reader without a lookup reads every event, so it has the stack that reader had. The account builds its prefix in the same frame as before this change for the same reason. Each such event costs one `decoded` and one `indexed` in every history request of an account whose cutoff includes it. Every other event is still reused, including those after it.
* **A work comparison at such a cutoff keeps no interpretation and uses none.** It computes the design inventory from the lookup on each request, in the frame where it was computed before this change. That decodes the records the inventory reaches: the design findings, the records they refer to or that reply to them, and the inputs of claims that review them. It counts nothing under `rebuilt` or `reused`.
* **Earlier cutoffs still reuse.** A journal that stops before the event reuses the lookup, and the interpretation at its cutoff while that is kept.
* **An account does not displace what it cannot vouch for.** It keeps its interpretation only if that evicts nothing, or evicts one at a cutoff that the lookup covers and shows to hold no left-out event. Otherwise it keeps nothing, and a replay at that cutoff reconstructs each time.
* **Nothing decided by an exhausted stack is entered.** If the stack runs out while a request adds events to the lookup, the lookup stops before that event. That one request then reconstructs from the events, as a clean read does. Neither reader keeps an interpretation if the stack ran out while it indexed the events for it.

### The design reader at such a cutoff

The design reader follows the same rule. Where the events up to a cutoff hold a left-out declaration, it keeps no interpretation and uses none that is kept there. Each design history read at that cutoff reconstructs from the checked events, as a [forced clean read](#force-a-clean-reconstruction) does, and counts one `rebuilt`. The rule looks at the declaration and not at how it happened to read. A reading that succeeded only because one read had more stack is not kept either.

This costs reuse. One such record makes every later design history read decode and index the whole history up to its cutoff. A read at a cutoff before the record keeps and reuses as before, and so does every read of a history without one.

The design reader has no lookup to ask which events are left out. It counts the opening brackets in the text it has just checked against the seal. It decodes an event only if that text holds the declaration marker and more than 32 of them. An ordinary history has no such event, so a warm design read still decodes nothing.

* **Each way of starting the reader makes its own reading.** The one-request entry and the registered stdio server reach the reader at different depths of the call stack, so they can make different things of a declaration at the very edge of it. Neither now sees what the other made. A reference records the inventory of the entry that saved it. Rechecked through the other entry, where the two inventories differ, it holds. Each entry reports the read as unavailable or changed, and the reader's own reason is `old history changed or unavailable`. The hold keeps nothing and changes no later read through either entry. Recheck through the entry that saved the reference, or start a fresh comparison.
* **A comparison reconstructs the earlier cutoff where a direct read does.** It used to reconstruct that cutoff one frame deeper, so a declaration at the edge of the stack could read differently and the comparison held. The first read of a design request now reconstructs, in its own frame, each cutoff that the request compares with and cannot take from what is kept. The comparison still checks the sealed reference and the reconstructed inventory, and still holds when they differ.
* **An interpretation already kept at such a cutoff is never used.** Only a reader without this rule can have kept one. It is still authenticated on every completed history read, and a failed seal still refuses the read. It stays until another interpretation displaces it. A changed archive needs its own approval and a fresh private directory in any case, so it starts with none.

## What a request decodes

| Request | Retained events decoded |
| --- | --- |
| First history request on a view | All, once, to build the lookup |
| A history request after new events arrived | The new events, which are added to the lookup, and whatever the request itself reaches |
| `purposes`, `amendments`, `source`, `outer`, `clue`, `subject`, `reverse`, `receipt` | The matching events |
| `open` | The opened receipts and their immediate attachments |
| `all`, `sample` | All |
| First work comparison at a cutoff | All, once, to reconstruct and keep the interpretation |
| Later work comparison at that cutoff | None, while that interpretation is kept |
| `offer` | The watch and configured amendment matches, plus attachments when checking amendment scope |
| `refresh` | The originals opened so far with their attachments, and the matches of the recorded routes. A recorded `all` route decodes all. |
| Successor check | A contributed account named by receipt, named inputs and selected historical omissions with their attachments, watch and configured amendment matches, and attachments for checked amendment scopes |
| `weigh`, `screen`, `assess`, `trail` | None. These read no history. |
| Any history request whose cutoff includes a [left-out declaration](#what-the-lookup-leaves-to-each-request) | That declaration as well, each time |
| Work comparison at such a cutoff | The left-out declarations and the records the design inventory reaches, each time |
| Design history read at such a cutoff | All up to that cutoff, each time. A comparison decodes no more for its earlier cutoff. |
| Any other design history read | None while its interpretation is kept, except a marked declaration with more than 32 opening brackets, decoded to see how deeply it nests |

The successor check reads its earlier cutoff through the same lookup. It decodes each event once for both cutoffs and builds no second index.

## When the lookup cannot be saved

Keeping is optional. If the private file declines the write of the lookup or cannot complete it, as when the file is locked or its disk is full, the request still answers from the history it just checked, once the view and authority checks of a save pass. `unsaved` counts the failure. The next history request rebuilds the lookup and tries again. The same holds for an interpretation. A file that accepts the insert and writes no row has declined it too, and counts the same way.

Keeping a third interpretation displaces one of the two kept before. A file that lets that removal pass and keeps the row has declined the save as well. Nothing of the save is committed then. Both earlier interpretations stay, the new one is not kept, and `unsaved` counts it with no write and no byte. The request still answers once the view and authority checks pass.

Only that write is excused. A changed grant or view, damaged history, a kept lookup or interpretation that fails its seal, a lookup table in the wrong shape, a private file that cannot be read and a page that cannot be committed still stop the request.

## Force a clean reconstruction

For a paired check, set `design_scan.CLEAN` to true in the reader's process. Every history read then reconstructs from the checked events alone and keeps nothing. Nothing kept is loaded, authenticated, used, saved or replaced. The checks on the grant, view, boundary and retained events are unchanged.

No request, profile, flag or environment variable sets the switch. The [unit checks](../test_account_reuse.py) patch it. The [packed check](../tests/decision_case.py) starts the same archive through a launcher that sets it for one process. From the repository root, run `python3 -B -m unittest test_account_reuse`. With a trusted client, run `python3 -B tests/decision_case.py /absolute/path/to/commonbasis`, then the same command with `--clean`.

Add `--postgres` for the TLS case. `--clean` forces every single-request call of the exercise. The separate stdio session starts the archive directly and is not forced. Both runs should report the same number of participant requests and native calls. A difference is a defect.

The launcher puts extra frames under the reader. For a declaration nested near the interpreter's limit, that changes what parses. Do not use the launcher as the reference for such a history. Use the second archive below, started the ordinary way.

A paired check can use a second archive instead. Pack it from a copy of the sources in which the line `CLEAN = False` in `design_scan.py` reads `CLEAN = True`. That archive differs from the candidate by this one line. It needs its own profile and private directory, since a profile approves one archive.

Deleting the kept rows, or using a fresh private directory, also makes the reader rebuild. That goes through the ordinary path, which keeps the result again. A fresh directory fetches the history again as well.

## Measure the work

`--measure` reports the local work of a history request as `work.history`, beside the response. Read an absent `history` as unmeasured, never as zero.

| Work | Counted under | Counted elsewhere |
| --- | --- | --- |
| Decoding a retained event | `decoded`, once for each event in a request | The boundary event, under `continuity` |
| Parsing kept text | `reused_bytes` for an interpretation, `lookup_bytes` for the lookup. See below for its first line. | |
| Computing the search keys of an event | `indexed`, once for each event in each index or lookup update, and once for each left-out event in each request | |
| Hashing retained events against the seal | `hashed`, `hashed_bytes` | |
| Authenticating kept text | `checked_bytes` | |
| Reconstructing or reusing an interpretation | `rebuilt`, `reused` | |
| Keeping | `retained_bytes`, `retained_writes`, `unsaved` | Rows written with a fetched page, under `progress.writes` |

Not measured: the time of any single stage, serializing the lookup before it is written, traversal and ranking, SQLite reads and interpreter startup. A design history read also counts the opening brackets in each event it checked, to find a left-out declaration without a lookup. That pass is not counted. An event it must decode to decide is counted under `decoded`. `elapsed_ms` covers the whole request.

`lookup_bytes` counts the stored bytes of the kept lookup that a request parsed. A lookup that leaves events out begins with a line that lists them. Every completed history read parses that line as it loads the row, a design read included, and counts it then with its line break. The rest counts when a request first needs where keys occur. A request that parses both counts the stored row once. A lookup that leaves nothing out has no such line, and counts nothing until a request parses it.

A clean reconstruction of a successor check decodes each event once and counts two indexes under `indexed`, one for each cutoff.

A design history read whose cutoff includes a left-out event counts as a clean reconstruction does: every event up to the cutoff once under `decoded` and once under `indexed`, one `rebuilt`, and nothing kept. A comparison adds the events up to its earlier cutoff under `indexed`, and a second `rebuilt`.

A request whose cutoff includes left-out events counts each of them once under `decoded` and once under `indexed`, whatever else it reads. A work comparison at such a cutoff adds to `decoded` each record its inventory reaches that the request had not yet decoded. It adds nothing to `indexed` and leaves `rebuilt` and `reused` at zero. A successor check counts the left-out events under `indexed` once more for its earlier cutoff. A request whose stack ran out while extending the lookup counts as a clean reconstruction does, plus the events it had added to the lookup. A prefix built on a host that measures no read, as in a unit check, counts nothing.

Compare three stages of a work comparison separately.

1. **The first comparison at a cutoff** decodes and indexes every event up to it, as before. It also writes the interpretation.
2. **A repeat from the same earlier journal**, in a new process, decodes and indexes nothing and parses no lookup while that interpretation is kept. It still hashes every retained event, authenticates all kept text and parses the kept interpretation.
3. **A continuation from the latest journal** is a different request. A further comparison at the same cutoff behaves as the repeat does. A step that reads a route parses the lookup and decodes what it reaches.

The packed check repeats the first comparison from the journal it started with, twice in new processes and once with clean reconstruction forced. It requires the same answer, native call count and response size each time, and prints the local work of all four requests. Those three repeats stay out of the measured workflow. The check also prints the total local work of that workflow.

## Limits

* A read that adds events rewrites the whole lookup. That write grows with the lookup.
* A request that parses the lookup parses all of it, even to reach one event. Every history request still hashes all retained events and authenticates all kept text.
* `all`, `sample`, the first work comparison at a cutoff and a refresh of a recorded `all` route still decode every event.
* Kept text repeats one reading. A fresh private directory only repeats the reconstruction. To test the reading itself, [start independently](design-knowledge.md#start-independently).
* Plain words use the Python upkeep tokenizer. Under another runtime the lookup is rebuilt.
* A declaration nested more than 32 levels is read again by every history request whose cutoff includes it. A work comparison at such a cutoff computes its inventory each time, and a design history read there reconstructs each time. See [what the lookup leaves to each request](#what-the-lookup-leaves-to-each-request).
* What a read makes of such a declaration still depends on the stack it runs on. A reader started another way, or under another interpreter, can make something else of it. Nothing kept carries one such reading into another read.
* The limit assumes that a read has the stack to read a declaration nested 32 levels, about a hundred frames. Nothing checks this. A read started with less can make its own reading of an ordinary declaration, and can still be given an interpretation that a read with more stack kept.
* An interpretation that an earlier version of the reader kept at such a cutoff is no longer used. It stays, and is authenticated on every read, until it is displaced.
* These are counts of work. They are neither timings nor evidence that a workflow is cheaper overall.
