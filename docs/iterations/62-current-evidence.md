# Would the worker know if the answer changed?

**A worker can give the right recommendation from evidence that would look exactly the same if the answer were wrong.** Five of twelve readers saw exactly the same bytes they would have seen if the latest decision had gone the other way. Three of those five gave the right recommendation. This is a reason to test the information a decision depends on, alongside the recommendation itself.

[Question](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20489160) · [Comparison](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20489279) · [Criteria before readings](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20489310) · [Answers, judgments and traces](../../experiments/replay/status/runs.jsonl) · [Reproduce](../../experiments/replay/status/README.md)

## A decision that changes

A print worker is supposed to delete the only spool copy as soon as a printer accepts a sheet. An older issue says stations need it for ten minutes to recover from jams. In one history that requirement is confirmed for the next train. In another it is withdrawn because the devices can recover on their own. The later message omits the method name the two issues shared.

A second case concerns rounding printed timestamps to minutes. An earlier decision requires seconds on chilled parcels. A later decision keeps or cancels that exception. Both cases include a simulator with a similar call and no bearing on production. These are fictional histories. The [earlier public cases](57-related-arrivals.md) motivated the test. Their available issue mail alone did not give us this controlled contrast.

Each of twelve new GPT-6.2 Sol medium readers had four calls including the opening. Everyone could search the same seven notices in their version. Four started with just the issue. Four also saw possible connections with the shared call, older title, date and ID. Four saw those connections plus the latest notice ID, date and first line. The first line gave the status. Each reader got one task in one state.

| Starting information | First lookup was a direct read | Opened earlier reason in full | Opened latest update in full | Chose current rule | Chose it with sources | Unnecessary coordination on withdrawal | Calls / returned bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ordinary search | 0/4 | 3/4 | 1/4 | 3/4 | 1/4 | 1/2 | 15 / 10,018 |
| Earlier reason | 3/4 | 4/4 | 1/4 | 2/4 | 1/4 | 1/2 | 16 / 10,797 |
| Reason and latest status | 3/4 | 4/4 | 4/4 | 4/4 | 4/4 | 0/2 | 16 / 13,040 |

The worker who saw only the earlier reason for keeping seconds (`h17`) wanted to coordinate a chilled exception after it was cancelled. A reader with both references (`q12`) dropped that exception but wanted to read an update to the original request before changing anything. That local check was reasonable. No worker asked to resolve the simulator rule. One (`n89`) would tell a release owner about the retirement without waiting. Counting even that notification as an interruption takes the middle row to 2/2.

## What the recommendations miss

- In `x35` a search snippet and the original request supported a ten-minute wait. The reader never saw whether the dependency still held. The wait happened to fit. In `b78` the reader likewise followed earlier evidence and would have kept an obsolete restriction.
- In `f51` the last search returned the newer ID and title. The worker accurately reported the gap and wanted to ask the owner. A citation count would give full credit for all three IDs. We counted the decision as conditional. Counting the intended fallback instead moves the middle row to 3/4 correct with the same 1/4 supported.
- In `m46` ordinary search was enough. The worker listed all titles, then opened every remaining message in one request. Repeating this strategy on all four small views cost three calls and at most 2,956 bytes each. On the three earlier public views the listing returned IDs for only the first 84 of 366, 268 and 354 notices respectively. None belonged to the related issues. This is a limit of that particular strategy. Other searches were possible.

“Chose it with sources” requires the right disposition of the dependency, citations for the request and both related records, the earlier notice delivered in full and the status sentence returned. Requiring the whole latest notice by direct read gives the same totals. All four paired readers received the status in the opening and then opened the update. One could insist on acting immediately on the original issue too. That would exclude `q12` from the four. No claim here establishes that proposed changes were made, that the extra checks were run or that a human was actually interrupted.

The [replay](../../experiments/replay/status/audit.py) changed only the latest notice, including its content-derived ID, and compared the same requests until the first difference. The five identical paths were `x35`, `w72`, `b78`, `h17` and `j93`. Even a different ID breaks byte equality, as it did for `f51`. A difference alone cannot establish that the worker learned the disposition. This test says what could be distinguished on an observed path. It does not predict how a new worker would search.

## What to try next

Showing the earlier reason alone often sent people straight to that older record. The paired display gave them both a new pointer and much of the answer. It cost about 30% more returned bytes than ordinary search here. There was one worker per combination, short histories, explicit reversals, and a single unblinded assessment. We have no estimate for projects in general or the cost of maintaining the connections.

**Try the cheaper alternative first.** When a worker finds an older dependency, supply just a dated link to the later notice on that issue. Compare it with including the status and with a normal search that can list the history of one issue. Include an unrelated later edit that leaves a consequential earlier decision in force. Can the worker still locate the effective decision before escalating? Keep this an experiment. A newest comment need not be the controlling decision.

## What changed in the research tools

[Issue #60](https://github.com/lossyrob/simplex/issues/60) came from a [worker's counterexample](61-indirect-consumers.md). A copied heading could get credit as a direct read in three audits. Counting requests also failed when a response ran out of space. The [reader](../../experiments/replay/kafka/reader.py) now reports complete generated headings and the original character ranges returned after byte clipping. A heading can arrive with zero body. The opening exception on votes, indirect citations on votes and arrivals, and direct citation requirement on maintenance remain distinct. A complete maintenance update must come from the designated message in one range. A copy in a different message previously sufficed.

| Rebuilt history | Calls | Whole messages returned in one range | Partial ranges |
| --- | ---: | ---: | ---: |
| Vote opening | 72 | 28 | 74 |
| Maintenance | 96 | 57 | 82 |
| Related issues | 126 | 75 | 29 |

All 294 rebuilt responses matched the pinned code by SHA-256. All 345 heading positions agreed by ordered ID per call. All three printed reports matched, including the first complete update in the 12 later maintenance readings. The old logs had lengths and commands. These are comparisons of two reconstructions. The [original interpretation](../../experiments/replay/indirect/history.py) remains available. No earlier score changed.

The separate [source-line audit](../../experiments/replay/kafka/audit_behavior.py) credits whole matching numbered lines in search and read results. Its reader adds line numbers itself and the exposure check compares path, line and stripped source content. A quoted mail heading cannot create a source read there. That audit still depends on presentation and needs its own checks if line rendering changes.
