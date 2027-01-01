# Repeat an investigation without rebuilding all history

A [decision account](decision-account.md) with `history:true` reads the private, checked event history that a [full-prefix investigation](design-knowledge.md#resume-a-large-investigation) retains. Each such request used to decode every retained event and rebuild the whole search index. A request now decodes only the events it reaches, and an unchanged work comparison decodes none. Every answer has the content and size it would have from a reader that reconstructs each time.

No grant, route, search key or result changes. This page is about local work on the host. It makes no claim about elapsed time.

## What the host keeps

The host keeps two kinds of derived text beside the retained events in `design.sqlite`.

* **One lookup.** For the whole sealed history it records the event numbers at which each search key occurs, which events are publications and which events could not be read. The keys are the ones an investigation already used: receipt, source, reply, declared term, plain word, exact 64-character mention, claim and review. The lookup is sealed to the profile, to exactly the events it covers and to the Python runtime. It depends on no cutoff, request, journal, source label or answer. A read at an earlier cutoff uses the part up to that cutoff.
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

A lookup that is absent, or was kept under another runtime, is rebuilt from the checked events. Only a failed seal refuses.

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
| `offer` | The events its watches match |
| `refresh` | The originals opened so far with their attachments, and the matches of the recorded routes. A recorded `all` route decodes all. |
| Successor check | A contributed account named by receipt, the named inputs with their attachments and the watch matches |
| `weigh`, `screen`, `assess`, `trail` | None. These read no history. |

The successor check reads its earlier cutoff through the same lookup. It decodes each event once for both cutoffs and builds no second index.

## When the lookup cannot be saved

Keeping is optional. If the private file declines the write of the lookup or cannot complete it, as when the file is locked or its disk is full, the request still answers from the history it just checked, once the view and authority checks of a save pass. `unsaved` counts the failure. The next history request rebuilds the lookup and tries again. The same holds for an interpretation.

Only that write is excused. A changed grant or view, damaged history, a kept lookup or interpretation that fails its seal, a private file that cannot be read and a page that cannot be committed still stop the request.

## Force a clean reconstruction

For a paired check, set `design_scan.CLEAN` to true in the reader's process. Every history read then reconstructs from the checked events alone and keeps nothing. Nothing kept is loaded, authenticated, used, saved or replaced. The checks on the grant, view, boundary and retained events are unchanged.

No request, profile, flag or environment variable sets the switch. The [unit checks](../test_account_reuse.py) patch it. The [packed check](../tests/decision_case.py) starts the same archive through a launcher that sets it for one process. From the repository root, run `python3 -B -m unittest test_account_reuse`. With a trusted client, run `python3 -B tests/decision_case.py /absolute/path/to/commonbasis`, then the same command with `--clean`.

Add `--postgres` for the TLS case. `--clean` forces every single-request call of the exercise. The separate stdio session starts the archive directly and is not forced. Both runs should report the same number of participant requests and native calls. A difference is a defect.

A paired check can use a second archive instead. Pack it from a copy of the sources in which the line `CLEAN = False` in `design_scan.py` reads `CLEAN = True`. That archive differs from the candidate by this one line. It needs its own profile and private directory, since a profile approves one archive.

Deleting the kept rows, or using a fresh private directory, also makes the reader rebuild. That goes through the ordinary path, which keeps the result again. A fresh directory fetches the history again as well.

## Measure the work

`--measure` reports the local work of a history request as `work.history`, beside the response. Read an absent `history` as unmeasured, never as zero.

| Work | Counted under | Counted elsewhere |
| --- | --- | --- |
| Decoding a retained event | `decoded`, once for each event in a request | The boundary event, under `continuity` |
| Parsing kept text | `reused_bytes` for an interpretation, `lookup_bytes` for the lookup | |
| Computing the search keys of an event | `indexed`, once for each event in each index or lookup update | |
| Hashing retained events against the seal | `hashed`, `hashed_bytes` | |
| Authenticating kept text | `checked_bytes` | |
| Reconstructing or reusing an interpretation | `rebuilt`, `reused` | |
| Keeping | `retained_bytes`, `retained_writes`, `unsaved` | Rows written with a fetched page, under `progress.writes` |

Not measured: the time of any single stage, serializing the lookup before it is written, traversal and ranking, SQLite reads and interpreter startup. `elapsed_ms` covers the whole request.

A clean reconstruction of a successor check decodes each event once and counts two indexes under `indexed`, one for each cutoff.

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
* These are counts of work. They are neither timings nor evidence that a workflow is cheaper overall.
