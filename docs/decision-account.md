# Investigate a consequential decision

Ask the [specialist](asking.md) while the choice is open. For a routine lookup or a sentence and a source, continue to use [participation](participation.md). An account is optional. The participant never opens external locations or contacts anyone. Work in an authorized channel. Keep the investigation, including any proposed answers, there.

## Start with the choice

With a registered participant, send one JSON object per call.

```json
{"op":"consult","question":"What deserves attention?"}
```

Follow `account` for this choice. It offers `history:true` only with the existing full-prefix grant. That option retains authorized history in the host's private view. Set it to false for catalog only. The optional `affected`, `scope` and `timing` strings describe the work, use and decision window. Give `facts` and `beliefs` as separate lists of sentences. Supply these fields to `consult` or add them to the initial `account` request. A short question says nothing about what the caller already knows. While `progress.remaining` is positive, follow `next` verbatim. A failed read leaves a gap. Investigate the cause before retrying.

Keep the latest `journal` from each completed call. In a registered read-only stdio session, give the returned short string to `commonbasis_read` in the JSON request. The host retains the last four private journals in that process only. Earlier steps remain inside the latest journal. To inspect them in the authorized session, pass `{"op":"account","journal":"LATEST","trail":true}`. This returns the private trace without a reusable seal. For a single-request host, the journal is a sealed JSON object. The host returns it unchanged with the next request. No journal is needed for the successor. Use only the same approved profile for a continuing investigation.

```json
{"op":"account","journal":"LATEST","read":{"route":"amendments"}}
```

Replace LATEST with the returned string or object. Supply one step per call. Optionally include whole units of `remaining` time at the top level. The investigator chooses the units. A timed step in this account is a report. Nothing is scheduled.

`coverage.gaps` lists unresolved checks. `coverage.unresolved_routes` names the searches with gaps. Restart a failed or interrupted purposes, amendments or origin read and follow each offered `next` through the last page. A refresh can check membership without showing you any records. It cannot complete that walk for you. The private trail keeps earlier failures.

After a refresh, `coverage.inspect_routes` flags searches to inspect until you complete their explicit walks. A changed optional search can need attention even with no gap. Check the new matches before relying on that evidence. A match left unexamined on an action’s own watch holds the action. A configured amendment may also need a [scope check](#a-correction-without-a-reply).

Use the [offered related read](discovery-guide.md) where possible. In a [rare failure](https://github.com/lossyrob/commonbasis/pull/253#discussion_r5116106515), a receipt entered by hand fails its first lookup and later proves unreadable. Both retry and refresh can then be refused. Keep the gap and any affected advice on hold. Start a fresh account only for work you have established is independent of the unreadable original.

`coverage.amendments` distinguishes a configured route that is untested, incomplete or checked from one that is unconfigured. An untested or incomplete configured route holds the offer. Without a configured route, the owner and successor see the limitation even if you skip the read. There is no evidence of absence. When permitted, open the relevant alternative original, for example with `read` route `external`. Assess it, name its scope and current revision, and include the input in the affected action’s `required` list. Keep any explicit requirement to check a specific amendment route in `watch`. Unavailable required coverage still holds that action.

## Choose what to inspect

Read the [complete guide](discovery-guide.md#work-from-the-full-guide). Use each offered `next` for purposes, amendments and origin walks. Over 128 guide keys, look for `key_count`, `key_digest` and `guide_read` in planning search details.

Start with the offered `purposes` list. It places one lead per idea or source first, thinner groups before larger ones. Check the source pointers too. Consider older purposes and missing voices before reading the queue. Ask what could remain unmet even if every check passed. Look outside the most promising account again when the framing changes and before closing.

For planning, pass the consultation's `after_purposes` object as the next `read`.

```json
{"op":"account","journal":"LATEST","read":{"route":"planning"}}
```

This search uses the approved entry, the design vocabulary and ordinary purpose words. It tries words from the decision, affected work, scope and reported facts separately from words borrowed from the purposes and qualifications. Timing and beliefs stay outside the search. A further query looks for previous questions and saved lessons. Inspect `searched` for exact keys and match counts. A null count is a failed read. Use a suggested `narrow` clue when available. A narrower success leaves the broader gap open. Check the original, its `replies` and any recorded reviews before crediting a lead.

Follow `next` through each batch's pages and on to later terms. Each batch borrows from up to twelve purposes and searches at most 24 words per phrase. Automatic expansion uses words of 3 to 48 UTF-8 bytes, excluding numbers and common words. Use `clue` or a specific source for other wording. The `expanded_from` events identify the group and `why` shows the route and matched keys. A batch favors reported lessons, then overlaps between searches. Counts, position and reported origin frequency are local to each batch. A record can recur. Compare the distinct events in the journal. Refresh rechecks the batches visited. If the expansion changes, start at the first planning page again. When a former batch no longer exists, complete a fresh walk through every offered `next` at one cutoff. The final page lists `retired_batches`. A partial walk or a failure at any step cannot retire the missing batch. For a different ordering use `all` with history permission.

A `reported_lesson` can give the earlier specialist’s question, reason and exception. It comes from an ordinary contributed account or labels in a structured finding. Check `lesson_clipped`. Deliberately open the whole report and verify its attribution. Where present, `reported_inputs.read` offers up to sixteen of its claimed inputs. Inspect the rest and check external references independently. These leads can include withdrawn material and unreviewed interpretations. A contribution, a review of some part of it and an owner’s decision have different standing.

Suppose the booking desk cited `https://example.org/pickup`. Pass `{"route":"source","value":"https://example.org/pickup"}` as the account `read` or use the matching lead’s `related` request. A structured report can give that URL as its source even when stored under another locator. An `outer` lookup for the URL alone would miss it. Open the report and inspect its `conditions`. An older `revisit: if pickup also dispatches the installer` can change the recommendation even if the planning lesson omits it.

* For another page, use the returned `next` object as the next `read`. Keep the same journal chain. Pages accept `offset` from zero and `limit` from 1 to 64 (16 for planning). Positions start at one.
* Use `{"route":"source","value":"LOCATOR"}` for exact ordinary and structured sources. `outer` tests only the enclosing source. Other routes with a `value` are `subject`, `clue` (words), `reverse` (receipt), and `receipt`. Include `known` with a list of expected receipt IDs to test the native catalog at the same pin. A miss, failure and untested route are different. Compare with the authorized history when available. One match cannot establish sensitivity.
* `{"route":"all"}` reads the authorized history in event order, without ranking by the question. No list can establish coverage of unrecorded sources. A displayed preview is a pointer. Check the pinned original, scope, conditions and any related replies independently.
* For records you actually screened, pass `"screen":[1,2]` instead of `read`, using their event numbers. A history investigation offers `{"route":"sample","value":"untouched"}`, also `screened` or `excluded`, to draw up to six different reported origins for a separate reader. Origins group by execution or locator. Similarity is not proof of independence. Keep known test failures separate.
* For a deliberate opening pass the item's `read` or `{"route":"open","receipts":["RECEIPT"]}`, up to sixteen at a time. This returns complete originals and immediate attachments including declared links, replies and inputs from review history. Inspect those too. For recorded uses, check the separate rule, premises, deadline, standing, reopening conditions and reported gaps as applicable. Keep expansions separate from previews. For an independently opened original or check use `{"route":"external","id":"file","source":"LOCATOR","revision":"VERSION","passage":"WHAT WAS CHECKED"}`. The key is now `outside:file`. External checks and their scope are the specialist's reports.

Use `compare_work` with the existing [work comparison](design-knowledge.md#compare-with-work) input after exploring purposes. Inspect `adequacy.planned_only` even if the traditional work comparison shows no missing link or concern. Each entry names its reports and linked checks. A plan can coexist with passing checks that measure a narrower outcome. Ask what evidence shows the objective was served, and whether another team already supplies it. Distinguish reported service, deliberate deferral and mixed accounts. The prompt neither fails a check nor changes its standing. Assess comparisons against the original sources. Consider competing readings, work done elsewhere and deliberate deferrals. The inventory cannot tell which of them applies.

## Budget the next check

Keep a reversible option open. Send a warning immediately through the permitted route when necessary. No completed account is required. Price waiting, the better immediate action, delay, both kinds of error and competing combinations. Reserve delivery and mandatory checks before optional effort. Reconsider after material results.

```json
{"op":"account","journal":"LATEST","weigh":{"remaining":7,"delivery":2,"required":3,"now":"Keep the existing option.","alternatives":{"inspect":{"time":2,"tradeoff":"An original may settle scope."},"repeat":{"time":4,"tradeoff":"Another rehearsal could finish late."}},"choose":"inspect","because":"The source is available now.","reverse":"The owner already checked it."}}
```

Use `choose:"stop"` when further optional work would not improve the choice. A `warning` can state the time-sensitive consequence. A negative available budget holds the proposal. Supply the current `remaining` when offering an answer to check the delivery reserve again. A specialist can use the same comparison to decide which gap in the plan to investigate.

When credible, add a `model` inside `weigh`. Supply explicit `assumptions`, `checks` and joint `scenarios`. Use positive relative weights. Each scenario gives the result of every check and the total loss for every immediate action, accounting for dependence and shared losses once. Each check consumes whole time units and adds its own loss, including effort or delay. A check can list prerequisite check names in `needs`. Keep the action labels and observations consistent across scenarios. The solver enumerates affordable contingent sequences, splitting on observed results. It prefers stopping on a tie. It reports expected loss by first check, including any later checks, and the best immediate action.

```json
{"assumptions":"A one-unit definitive inspection. Relative loss units include effort.","checks":{"inspect":{"time":1,"cost":1}},"scenarios":[{"weight":1,"observations":{"inspect":"needed"},"loss":{"keep":0,"omit":20}},{"weight":2,"observations":{"inspect":"unneeded"},"loss":{"keep":6,"omit":0}}]}
```

Use at most six checks, sixteen actions and 64 scenarios. Arithmetic uses rational values before display rounding. Each check has a fixed duration and a fixed additive cost. The model assumes **all the same actions remain available after every check**. If a late result could remove a precaution, secure the option first or compare the actual loss of expiry separately. Test sensitivity to alternative inputs.

Suppose a precaution now costs 6, checking costs 2 and the check finishes on time half the time. An on-time result eliminates the remaining loss. Keeping the precaution available on a late result gives expected loss `2 + 0.5 × 6 = 5`. If a late result forces omission with expected loss 20, checking costs `2 + 0.5 × 20 = 12` in expectation. Take the precaution now in the latter case. Adding an average penalty may correct the initial comparison while still recommending an unavailable action on the late branch. Check that each suggested action is feasible when it would be taken.

## Check what reaches the owner

Each opening starts unassessed. Use the receipt or external key. Include `by`, `because` and a `state` of `support`, `conditional`, `contrary`, `open` or `exclude`. Give the exact proposed standalone `clause` for each material reading, and a `next` check for an open item. Say `checked:"original"` or `checked:"direct"` only after checking the applicable source or execution. For each returned condition, in order, include one `parts` entry with either its proposed `clause` or `exclude` and the grounds. Give excluded findings an `on` list of affected action names. Exclusions need `basis`, a list of opened, separately verified supporting keys. A justified exclusion cannot discharge a required check.

```json
{"op":"account","journal":"LATEST","assess":{"INPUT":{"by":"specialist","state":"support","because":"Inspected the dated evidence.","checked":"original","clause":"The source supports this scope."},"OTHER":{"by":"specialist","state":"contrary","because":"Inspected the alternative.","checked":"direct","clause":"An independent check remains necessary."}}}
```

Then supply the proposed `answer`. Use actual lines for the action, fallback and material clauses so the reader can compare them exactly. Lead with the consequence. A separate `warning` can preserve a time-sensitive option. Include the current external `sources` map. Use null for unavailable and omit an unchecked locator. Replace the example inputs and records throughout.

```json
{"op":"account","journal":"LATEST","offer":{
 "by":"specialist",
 "answer":"Keep the limited check.\nWait if that check fails.\nThe source supports this scope.\nAn independent check remains necessary.",
 "sources":{"A":"v1","B":"v2"},
 "actions":{"review":{
   "do":"Keep the limited check.","fallback":"Wait if that check fails.",
   "because":"The narrower check still covers this use.",
   "alternative":"A broader rehearsal protects new uses and would win if scope expands.",
   "reopen":"Before adding a use.",
   "required":["INPUT"],"challenge":"OTHER","independent":"Separate observation on another route.",
   "watch":[{"route":"source","value":"A"}],
   "tracker":{"source":"TASK","revision":"v3","state":"open"}
 }},
 "lesson":{"question":"What does the route cover?","because":"Similar labels differ.","exception":"A checked equivalent route."}
}}
```

Use separate actions for changes and keeps. Optional `covers` lists idea names assessed in `compare_work`. Include each covered report’s own source revision in `sources`, even if the proposal has no changes. A tracker state can also be `answered` with an `answer`, or `unavailable`. Inspect `issues` before using the returned `owner` text. A held action retains its fallback. Other supported actions retain their matched clauses. Missing assessments leave their scope uncertain. A correct quote can still have been misread. A necessary condition supplies no permission. An owner decides whether to rely and accepts risk. No reply is required.

### Which fallback applies now?

Use `owner` for the proposed advice. The specialist’s `answer` still contains the exact action, fallback and material clause lines for checking. A fallback is active when its own action is held. For a supported action the reader displays that same text under an explicit condition. For example, if only East is held, these two lines can appear together.

```text
Hold (east). Keep the delivery check and the existing copy.
Only if west is on hold — Keep the delivery check and the existing copy.
```

West’s current action and its limitations still apply. Check `issues` on an offer and `changes` on a return for the reasons. If an action or evidence clause has exactly the same wording as a fallback, the reader also identifies that role. The specialist still checks the meaning of the evidence, the warning and the rest of the prose.

### Give the owner a short opening

When the owner might need to redirect the plan, optionally include an `opening` inside an action. Use a brief `do` line and `reopen` condition. The specialist chooses which limit matters, which source supports it and why the existing approach could still win.

```json
{"direction":"before","purpose":"Keep both shifts running.","proceed":"Installation can continue.","without":"Without direction we retain the reversible trial.","keep":"The current job still tests recovery.","limit":"An independent check remains necessary.","evidence":"OTHER","check":"Compare pickup times with expiry."}
```

Use an opened input of this action for `evidence`. Copy its assessed clause or a condition's clause into `limit`. The complete answer must still carry every applicable condition. The `check` gives the smallest useful verification. It is optional unless the direction is `fact`. The owner can inspect the cited project event at the answer’s pin or ask about the specialist’s external label. Verify that the recipient may see every reference. The first paragraph is included in `owner`, followed by the proposed answer with conditional fallback labels and coverage. Recheck that exact text on return. If any action is held, the opening keeps warnings, the holds and their fallbacks and the supported action lines. It omits auxiliary text such as `proceed` because it could speak for a different action. Check the surviving clauses in the full owner answer. On return, `reported` is historical. When a new hold affects this kind of draft, use the updated opening and owner text. A conflicting old draft that cannot be reconstructed requires a fresh check. Send a time-sensitive warning through an authorized route before waiting on investigation.

| Same proposal | Direction | Consequence without an answer |
| --- | --- | --- |
| Verify early pickup. | `now` | The reservation expires at 08:00 without the owner's approval. Keep installation running. |
| Verify early pickup. | `before` | The reservation is already covered. Use the reversible trial unless the owner redirects it before dispatch. |

Use `optional` when no reply is needed. With `fact`, give the specific lookup in `check`. A missing fact can often be recovered without a ruling. In the [fictional order exercise](iterations/46-successor.md#six-variations-on-the-guide) the task changed from ordering to checking addresses. The same exception could wait. In another pair the exact spelling arrived, removing the need to ask. Start a fresh account on a changed task or changed facts. Verify the scope, authority and current tracker before carrying any earlier advice forward. These judgments come from the specialist and require verification. No message is sent.

### Keep an expiring choice separate

Suppose installation is on hold, but the dispatcher can still preserve tomorrow’s pickup. Confirming the slot would send an installer. Asking the booking desk for an extension would not. **Check that distinction with the supplier before recommending either.** If time is short, warn through the authorized route immediately. A complete account can wait.

Use a scoped offer when an instruction depends on another action or the time available to decide matters. Inside `offer` supply the task, the time you checked and the verified role for each request.

```json
{"choice": {
  "task": "Keep tomorrow's pickup option.",
  "now": "2027-01-08T13:00:00Z",
  "authority": {"slot": "Dispatcher"}
}}
```

Keep each independently changing instruction in its own action. For `slot` use `do` of “Seek a non-dispatching extension.” Give the tracker the same `use` as the request. Add these fields to the ordinary action above.

```json
{
  "tracker": {"source":"booking/9","revision":"r1","state":"open","use":"morning pickup"},
  "request": {
    "mode":"decide", "role":"Dispatcher", "use":"morning pickup",
    "evidence":["TERMS"], "deadline":"2027-01-08T15:00:00Z",
    "verify":20, "delivery":10, "reserve":60,
    "loss":"losing the early slot."
  }
}
```

Replace TERMS with the opened support for the booking, authority, timing, cost of waiting and any side effects. Include every necessary receipt in `required`, name the applicable ones in `request.evidence`, challenge with another origin, and watch the sources. Verify the specialist’s claims against each original. Membership and revision checks cannot establish meaning, actual authority or the supplier’s behavior.

| Mode | When to use it |
| --- | --- |
| `decide` | A decision is needed by a verified cutoff. |
| `redirect` | The default still works. The owner can choose an alternative before the cutoff. |
| `protect` | Keep a confirmed option available while checking whether a ruling is needed. |
| `verify` | Check with the stated role now. A supplied deadline is tentative. Omit it if no date is defensible. |
| `secured` | The opportunity is covered. Supply just mode, role, use and evidence. Check any remaining choice separately. |

Give absolute UTC timestamps with seconds. The earliest work runs sequentially here. The supplier must receive the instruction by 15:00 UTC. Allow 20 minutes for verification, 10 for delivery and 60 for the owner to decide and return instructions. Start by **13:30 UTC**. With an explicit zero reserve, the latest start becomes 14:30. Without a known reserve omit it. No safe start follows. At the cutoff, verify current options before acting. The time and assumptions are supplied by the investigator. There is no clock watcher, contact or automatic permission.

Name the first task in the checked `do` line. For an offline map, keep the download paused and start checking this archive’s index by 13:30. A funding decision matters only if that check fails. Keep the condition in the timing warning too. At 13:40 the unverified case is already at risk.

Charge only the work still owed. After a verified failure make a fresh offer with `"verify":0`. Start sending the result to the budget owner by **13:50 UTC**. Delivery and the owner’s response still take 70 minutes. The download stays paused while the owner chooses whether to fund a rebuild or defer. State both facts in `do`. While the request is current, the full answer gives a conditional `fallback` to keep the download paused until fresh advice. A timing hold shows the risk warning without repeating that fallback. Give any instruction that must survive the hold its own checked action. A matching pass removes both the lookup and the funding request. Put the decisive finding in the opening beside any caveat about earlier checks.

Put `"needs":["install","slot"]` on the action that would dispatch the installer. A hold propagates through related actions. A request, a status and an answer all leave dependent commitments waiting for separate permission. A refusal can be an answer. Verify authorization in a fresh offer before allowing dispatch. Keep independent preparation and a non-dispatching check with the booking desk in their own actions with their own grounds. If contact or timing is in dispute, include only what the independent check supports.

In this form the opening and full answer use the same actions. Put every instruction, including a warning that should survive a hold, in a checked action. A separate unscoped `warning` is refused. The renderer leaves out auxiliary opening prose and unassigned text. It groups shared evidence by action. The opening includes challenges, conditions, contrary and conditional clauses and any assessed opening limit. Put a decisive qualification there even if the body also explains it. The full answer adds supporting detail and conditional fallbacks. Check every surviving line against each action it implies. Declare shared dependencies or split mixed wording. A hidden implication can defeat the check.

### Revisit the opportunity

On `revisit-account`, include the current `choice` beside `shown`, `sources` and `trackers`. Recheck the task, clock, authority and tracker yourself. The earlier deadline stays fixed. A time warning is recomputed at the current time, even if the first offer already had too little time. A verified new revision answering the same open tracker and use moves that request to `retired`. A mismatched answer cannot settle it. For a changed task or a missing choice, withhold earlier permission. Follow `comparison.fresh` when offered, check the current purposes, reassess the facts and prepare a new offer. Even if the old tracker is quiet, an offline download may need a local index that was irrelevant to the hosted map.

To carry a deliberate omission, first open and assess its source. Put up to sixteen [reason selectors](discovery-guide.md#leave-one-reason) in `offer.omissions`. Only explicitly selected, authorized reasons belong there. The successor sees the attributed reports and source checks under `comparison.historical`. They remain leads. An omission cannot discharge an action prerequisite. Check the exception and the original, follow the related run for corrections and compare each reason with the new use. Also look for purposes absent from the earlier account.

An older reader can refuse a draft with a scoped choice or amendment judgments. Start a fresh account with its approved reader and verify the actual decision from originals. Never remove fields to force acceptance. A current reader can still check the earlier labelled or unlabelled display. When an older opening lost timing under a hold, verify the remaining window independently.

### A correction without a reply

The reader checks configured amendments even without an explicit action watch. A refresh compares membership. Check `coverage.inspect_routes` for changed searches. A change to an optional search calls for inspection. Its preview size never decides which actions to hold. Restart any interrupted amendments read and follow each new `next` through its last page. A `checked` route can still have unopened or unassessed hits.

An unassigned hit withholds advice pending a scope check. On return, `pending_scope` lists actions awaiting classification separately from work already reopened. The reply previews up to sixteen `amendments`, putting unfinished checks first, then affected actions. For an incomplete or longer list, `amendment_check` gives counts, a digest of the verified judgments and a `read` selector for the complete route. Pass its `open` selector when present to inspect up to sixteen unverified receipts. Follow the route through every page for the rest. A failed route remains a gap.

Open each original and verify the current document. A source lookup can find notices at several revisions. Keep the **one current revision** per source in `sources`, for example `{"desk/changes":"r2"}`. In `offer` or `revisit-account` supply a judgment for each otherwise unassigned notice under `amendments`. Replace the receipts and current project cutoff in this example.

```json
{
  "EARLIER_RECEIPT":{"by":"reader","at":"CURRENT_PIN","recorded":"r1","current":"r2",
                     "on":["east"],"because":"The earlier East date dispute still applies under r2."},
  "LATER_RECEIPT":{"by":"reader","at":"CURRENT_PIN","on":[],
                   "because":"The new notice at r2 concerns only paper supplies."},
  "UNDATED_RECEIPT":{"by":"reader","at":"CURRENT_PIN","recorded":null,"current":"r2",
                     "on":["west"],"because":"This note names no revision. I checked r2 and the West date is still disputed."}
}
```

`recorded` must match the reopened original. `current` must match the version of that source you checked today. Omit both only when those versions match. Recheck at a new cutoff or changed current revision. A successor must supply fresh judgments even if the earlier ones travelled with the handoff. An older notice can still put a decision on hold. To rely on a claim for action, verify current supporting evidence separately.

A participant can leave a sentence with a source and no revision. Open the receipt, check the current document and explain what the note affects today. Give `"recorded":null` only if the original shows null. If a native note instead stored an empty or whitespace string, copy that string exactly. In either case give a nonblank `current` matching the checked revision in `sources`. The short form cannot clear the note. If you cannot check the current source, leave scope pending. This check can settle scope only. The note still lacks a usable version for positive support.

Give every affected action. Use `on:[]` only for a checked, unrelated notice. Verify the rationale, conditions, attachments and independence. An opening used solely to classify a simple notice can stay outside the action inputs. Changed openings, unresolved conditions and linked evidence need separate attention. Other holds remain in force. A new match on an explicit watch still requires that action to be checked, even if the amendment is unrelated. A reply disputing the entire saved handoff still requires broader review. To settle a disputed action, open and assess its current grounds and offer the revised advice.

Supply all judgments together at the same cutoff. The reader reopens receipts in batches of sixteen. An incomplete batch remains unverified. Include only authorized material and keep the judgments within 1 MiB. If that is impossible, withhold the advice and check independently. Splitting the question does not narrow the configured route. The [packed exercise](../tests/choice_case.py) runs the unversioned sentence, changed revision and 17- and 81-record recovery cases separately with `--notices`.

### Challenge an unchanged headline

When the owner sees the same recommendation again, check the underlying account before accepting or repeating work.

* If a limit was dismissed, inspect the attributed reason and its supporting original. Challenge the premise when that original does not establish the exception. A structurally complete report can still be mistaken.
* If the investigator recognized the condition but lost it from the answer, repair the handoff. Recheck the actual wording.
* If the material was opened without an assessment, the judgment is unknown. Distinguish that from a lead never returned, or returned and never opened.
* If a separate check covers the affected use, retain the justified exclusion. Preserve the fallback and unaffected work. Compare the actual decision artifact before claiming an effect.

## If another note arrives

Reads stay at the original cutoff until you ask to move. A later project event, including saving a note yourself, can make an offer stale. A stale offer returns an unverified warning, fallbacks, the journal and a `resume` step. No favorable draft survives that check. Pass the step with the returned journal.

```json
{"op":"account","journal":"LATEST","refresh":true}
```

The reader checks deliberate openings, attached history, proposal versions and membership of previously read routes at the new cutoff. The earlier readings and cutoff stay in the private trail. `changed_routes` compares membership with the last explicit reading and lists routes with outstanding gaps. A completed purposes, amendments or origin walk stays complete if membership and readability hold. An incomplete walk still requires a fresh read from the first page, even if an automatic refresh could fit every remaining result. Inspect changed routes and consider new evidence before proposing advice. A sample stays historical. Repeat a known-source probe separately when it matters. For each receipt in `reopen`, open and assess the current original and any new links. Repeat `compare_work` for objectives in `changed_work`. Unchanged readings can be reused.

Recheck external sources, time and the owner's tracker independently. Send an updated `offer`. It checks the action's own watched routes at the refreshed cutoff. If another event has since arrived, preserve the fallback and refresh again. An incomplete read cannot authorize reliance.

## Revisit from another profile

Share only permitted material. Add optional `save` with a `source` and `revision` inside `offer` to prepare a draft for the existing contribution route. Inspect the full payload, including tracker text and proposed assessments. Check previous entries. Pass the returned `draft` to an authorized writer only when allowed. It is a pending ordinary note. Review and contribution recovery retain their existing grants. The 16,000-byte draft limit includes the rendered owner text. The reader returns `split` if the draft would be too large. For a large or sensitive account use a sentence and an authorized reference to the decision artifact instead.

Use a separately authorized reader for the same project, audience, destination and history generation. Find a contributed note through the planning search or by a known locator. Give the actual displayed text as `shown`, fresh external versions and the current tracker reading for each action. Use the original history option.

```json
{"op":"revisit-account","receipt":"NOTE-RECEIPT","shown":"EXACT OWNER TEXT","history":true,"sources":{"A":"v1","B":"v2"},"trackers":{"review":{"source":"TASK","revision":"v3","state":"open"}}}
```

Use the receipt of the original ordinary account note. A structured interpretation can quote that entire note. Its receipt belongs to the interpretation. A return using that receipt stops without current advice. Open the original via the references, check its author and version, then use its receipt or start a fresh investigation.

Compare the exact earlier display even when an old reader showed an unlabelled fallback. The reader checks that display against the corresponding proposal, then rechecks the sources and tracker. Giving it a relabelled version of the earlier text as `shown` holds the advice. A completed comparison returns a current `owner` even without an opening. Keep `reported.owner` and `reported.answer` as historical records. Do not pass them on as current advice. If a check stops before returning current text, keep the warning and fallback and get a fresh offer.

Alternatively use `handoff` with the approved object instead of `receipt`. A contributed handoff identifies its receipt, locator, revision and contributor in `contribution`. A portable object has no such attribution. This comparison reopens the named inputs, replays matching routes and compares external labels and the owner's tracker. Inspect any new matches, missing references, changed conditions and tracker answers before contacting anyone. A still-applicable answer can spare another request. Check new purposes and alternative coverage even when nothing changed. The handoff is a report. Verify against the originals and any separate [protected return](returning.md) immediately before use. The product cannot observe delivery or actual effect from a draft.

## Check this reader on disposable projects

Use Python 3.9 or later in a trusted checkout. The second case needs Docker for the disposable TLS server.

```sh
python3 -B -m unittest test_decision_account
python3 -B tests/decision_case.py /absolute/path/to/commonbasis
python3 -B tests/decision_case.py /absolute/path/to/commonbasis --postgres
python3 -B tests/planning_case.py /absolute/path/to/commonbasis
python3 -B tests/planning_case.py /absolute/path/to/commonbasis --postgres
python3 -B tests/planning_case.py /absolute/path/to/commonbasis --standalone
python3 -B tests/choice_case.py /absolute/path/to/commonbasis
python3 -B tests/choice_case.py /absolute/path/to/commonbasis --postgres
```

The [scripted investigation](../tests/decision_case.py) uses more than 512 receipts, independent views and a contribution through the ordinary writer. A separate five-read control checks a catalog retry after a rebuild at the same cutoff. The case also checks a project change during the investigation and a second offer after refreshing. A link back to the shared purpose requires a recheck of that purpose. The link alone cannot establish whether installation is affected. The successor opens the new report at the same cutoff and checks its scope. The investigation counts that read and both updated answers in its total and reports their cost separately. It reports request and response bytes for an actual registered stdio exchange and separately counts the single-call host journey, including continuations, a lost condition, repair and return. Count provision of the profiles, sample data, source inspection, external decisions and upkeep separately. The example supplies the investigator's choices. A matched clause can misstate the source. Test discovery and meaning with an independent reader before drawing conclusions about ordinary work or savings.


The [manifest case](../tests/planning_case.py) checks an ordinary note past event 512, a missed purpose despite passing restores, a separate copy for one shift, and a later challenge reopening only that use. It includes a narrow native discovery and a separately authorized example writer. The printed totals cover measured participant investigations. They exclude setup, direct discovery, the contribution, catalog rebuild, owner effort and decisions. The optional `--reference PATH` runs another trusted archive on the same sources under separate approved test profiles and compares final replies at every step, excluding journal timestamps and seals. Keep measurements from different workloads separate.

The [history reuse measurements](account-reuse-checks.md) used the earlier owner display. The conditional lines and current reply on return add text. Saving an account also changes the size of the stored contribution and of later reads. Compare reconstruction with reuse on the **same** display version. Use the [second archive](account-reuse.md#force-a-clean-reconstruction) with only `CLEAN=True` as the planning reference. Earlier totals describe their original workload.

The [owner exercise](../tests/choice_case.py) checks scoped decisions, a changed task and a changed fact, then reverses the order of the offline task and the archive correction. Use `--reference PATH` for a forced clean reconstruction pack and `--legacy PATH` for the [f7108d60](https://github.com/lossyrob/commonbasis/commit/f7108d60dacb6c2187a0f547203f6a299d0a2eed) pack. The legacy comparison uses a shorter path and checks compatibility separately. To show just one current text, add `--episode 4 --view opening` or `--episode 4 --view owner`. Choose episodes 1–12. Keep the other views and earlier answers away from a first reader. The counts omit setup, example writes and human work. For the [manifest exercise](../tests/planning_case.py), `--standalone` uses unlinked notes. Add `--postgres` to repeat it on TLS.
