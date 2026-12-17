# When is it worth updating a working note?

16 December 2026 · [Question](https://github.com/lossyrob/simplex/issues/48) · [Predeclared checks](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20468175) · [Reproduce the study](../../experiments/replay/kafka/maintenance.md) · [Fifteen readings](../../experiments/replay/kafka/maintenance.jsonl)

**Keep the date and sources on a useful note. Test whether showing the next worker what arrived since then earns its cost before scheduling routine rewrites.** Three new maintainers updated their notes correctly on the points we checked. Nine downstream workers made sound recommendations, including those given outdated guidance. All could easily find the new evidence by proposal number.

## What changed under a worker’s feet

The [previous trial](55-first-readings.md) relied on a researcher to identify exactly which recommendation a later message displaced. This time one agent per case wrote a note using early mail only. Another saw that note and an inbox of new discussion titles. We gave them no list of affected points. We kept their work as written.

| Proposal | What the earlier note said | What the maintainer did | What an engineer still needed to know |
| --- | --- | --- | --- |
| Kafka 251 | Use an index to select a child processor, or forward by name or to all children. | Removed index routing from the new API despite the old example in quoted mail. Preserved the other routes and timestamp support. | The author reported changing the proposal and patch. That left removal of existing overloads unconfirmed. |
| Kafka 253 | Removing partitions after a traffic spike was an open question. | Added deletion to proposed scope. Kept the ordering requirement for the same key and producer during expansion. | Reusing a partition count can defeat a stale writer check. A compacted partition may still contain a key’s only current value. |
| Kafka 250 | Preserve acknowledgment behavior. There was disagreement over which replicas count. | Kept the disagreement visible after another participant restated the latency and compatibility goals. | Test with one replica out of sync. The messages predict different behavior. The implementation mechanism remains open. |

For each case, three **different** workers then received identical current mail and the same implementation handoff question. Both scorers credited all nine on the current position, an independent point to preserve and an actionable recommendation. Neither saw obsolete advice or unsupported sign-off. The three fresh notes also passed the position and retention checks. These findings concern the participants’ proposals. We did not verify Kafka behavior, approval or delivery.

## What did the notes buy?

| What a worker got alongside search | Correct handoffs on the fixed checks | Requests | Bytes returned | Bytes including creation and upkeep |
| --- | ---: | ---: | ---: | ---: |
| Nothing | 3/3 | 24 | 79,054 | 79,054 |
| Earlier dated note | 3/3 | 21 | 89,541 | 154,739 |
| Updated note | 3/3 | 22 | 102,710 | 241,367 |

Drafting took 18 requests and 65,198 bytes. Updating took 11 and 73,459. The last column charges each alternative its own setup for one downstream use. The same three drafts served both aided conditions in the trial. No coordinator edits, corrective reruns or operator clarifications were needed. Selection, scoring, model reasoning, elapsed effort and the cost of keeping a real inbox current are outside this measure.

Even with drafting and maintenance free, the refreshed readers retrieved 23,656 more bytes in aggregate than search. Repeating these particular totals would never recover the overhead in bytes. Request counts favor the refreshed readers by two, which would take 15 such groups of handoffs to recover 29 setup requests if the notes stayed useful that long. Neither extrapolation estimates token cost. One reader per cell leaves individual variation unresolved.

**The older notes may have helped readers orient.** In proposal order 250, 251, 253, the complete new message opening first reached workers on calls 4, 3, 7 with search, 3, 3, 3 with an earlier note, and 4, 5, 5 with an updated note. All three maintainers, who also had incoming titles, got it on call 2. These are exploratory differences across small groups doing different tasks. A dated note can point to a gap in time even when its advice needs checking.

## A useful question that the scores missed

One worker (`8261`) asked how a processor supplying a timestamp should handle negative values. The new API passes that value to a producer (`f68ddbe0f3`). A separate discussion (`4694d937e9`) described a Java producer restriction and existing use of −1 for unknown time. This gives an engineer a concrete compatibility check. It grants no authority to change either behavior.

Neither thread named the other proposal number. The maintainer opened a short portion of the other discussion. Neither note carried the question forward. The worker searched for “timestamp” and opened a longer passage, including the quoted account of Java behavior. The updated note cannot take credit for supplying the connection. Another worker (`21D3`) recommended testing equality at a strict offset boundary in 253. Both scorers also noticed that `778F` overstated a participant’s continuing preference for one mechanism in 250. A favorable fixed score can coexist with useful differences.

[After seeing the timestamp case](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20468262), we tried matching words of five letters or more. Across the three inboxes, proposal numbers found seven messages. Matching earlier proposal titles against incoming titles added just the timestamp message. Starting with the earlier notes instead added four, including three matches on “state” about counting state stores. Searching full mail added 12 from titles or all 16 from notes. Even “allow” matched eight messages in an unrelated acknowledgment discussion. Those counts measure reading burden. We have no exhaustive relevance labels.

## What would change the recommendation?

On new public changes where an independently important dependency lives under a different identifier, compare ordinary search with a dated note and a short list of arrivals. Include a similar but harmless neighbor. Freeze the dependency and the action it should affect before testing. Count timely, source-backed changes to the handoff, extra reads, false interruptions and ongoing upkeep. Require at least one useful action that ordinary search misses before investing in broader routing. If merely supplying the date and same-thread updates works just as well, keep that simpler option. Keep these three exposed cases for calibration.
