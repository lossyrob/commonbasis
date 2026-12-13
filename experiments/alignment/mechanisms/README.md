# Can an explanation predict the next miss?

13 December 2026 · [Design question](../../../docs/design/mechanisms.md) · [Plan and predictions](predictions.md) · [Replay](run.py)

**The useful distinction was what we could predict before looking.** With an explanation in hand, we could name a new test and its controls. To develop an explanation, we varied one side of a handoff at a time, then tested the explanation on other decisions. One of those tests exposed a further gap.

## Apply a known mechanism

The [encoding repair](../../../docs/iterations/02-relevance.md#what-the-wider-search-changed) makes redirected reports UTF-8. What if the **reader** assumes cp1252? Decode the same bytes twice and compare what arrives.

All five predictions held. The catalog report changed. Both JSON reports parsed successfully but five question strings in each were corrupted. The remaining fields, including verdicts, matched. The saved patch and propagation output were unchanged. A consumer checking only the exit code, JSON validity or verdict would miss the damage. A reader explicitly expecting UTF-8 recovered the text. This was an intentionally mismatched reader.

## Discover a mechanism

The [opening paragraph](../claims.json) should receive finding `c01`. What explains an empty queue and no finding on the paragraph? We kept the finding and edit instructions fixed.

| Change | Pending | Receipt on opening | Passage state |
|---|---|---|---|
| None | No | Yes | Propose |
| Delete the routing entry | Yes | No | Unchanged |
| Rename just the sender or just the receiver (two runs) | No | No | Unchanged |
| Give both the new name | No | Yes | Propose |
| Change just the text anchor | No | Yes | Locate |

The anchor control separates a missing passage from a broken handoff. The matched rename restores delivery. In [the pinned replay](https://github.com/lossyrob/simplex/blob/29e5d7d2372fb231fef3c809b672640408303436/experiments/alignment/replay.py#L24-L69), assignment removes the receipt from the pending list. Each passage independently looks up a signal by name. A route can therefore consume a receipt without any passage receiving it. The original note remains in the inbox file.

## Apply that explanation elsewhere

Before trying other handoffs, we [predicted](predictions.md#predictions-after-the-opening-experiment) the effects of seven changes. The original [reviewed edits](../edits.json) supplied six expected receipt–passage pairs independently of the wiring being varied. A pending receipt counts as visible unfinished work. The explicit dismissal of `c04` has no required destination.

| Broken handoff | Receipt missing everywhere? | Expected links missing |
|---|---|---:|
| Send `c05` to a dead end | Yes | 1 |
| Send `c05` to instructions instead of combinations | No | 1 |
| Disconnect both selection passages | Yes | 4 |
| Disconnect only the selection example | No | 2 |

Checking for a receipt anywhere caught **2 of 4** losses. Checking each intended destination caught **4 of 4**. Neither flagged the unchanged, coordinated rename or explicitly pending controls. Both `c05` failures left the proposed patch byte-for-byte unchanged.

These are constructed cases. The stronger check assumes we already know which decisions depend on the receipt. It cannot discover a missing obligation. A legitimate change in obligations would require reassessing the expected destinations.

## Challenge the stronger check

Reversing the meaning of `c05` in place kept every link, report and patch unchanged. Supplying both versions together raised a conflict. We then tried the [documented correction procedure](../../../docs/design/agent-protocol.md#leave-a-note) in an additional exploratory test.

Adding a new receipt `c06` with `corrects: c02` produced the **same report and patch** as adding it without the correction link. The new receipt was pending in both runs. Both passages relying on `c02` still proposed edits. In contrast, changing a structured inventory observation under a stable ID caused the conditional fleet result to change from conflict to entailed.

**Proposal for review.** When a correction arrives, surface the existing recommendations that rely on the challenged evidence. Preserve the previous assessment and investigate the correction before deciding whether to revise it. Ordinary new notes can remain in intake. This trial leaves the replay behavior unchanged.

## Reproduce

Run `python3 -B experiments/alignment/mechanisms/run.py` from a checkout with Git object [`29e5d7d`](https://github.com/lossyrob/simplex/tree/29e5d7d2372fb231fef3c809b672640408303436). It works in a temporary copy. Python 3.9.6, 3.10.17 and 3.11.12 gave identical results. One investigator had source access and authored the perturbations. The experiment tests predictions and program behavior. It cannot measure autonomous discovery, relative agent performance or savings.
