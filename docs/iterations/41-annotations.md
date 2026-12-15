# When a later reader notices something in an old decision

An editor approved an exception and assigned its delivery in the same message. The first interpretation captured only the exception. Adding the assignment later should leave the earlier record intact. The assignment alone cannot establish delivery.

The [discussion](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20428789) and our [later index edit](40-reading-budget.md) raised the same question. Which evidence existed at the time, and which interpretations are we choosing to include now?

## One decision, two readings

[Run the example](../../experiments/replay/README.md#read-the-same-evidence-with-later-annotations). This is an offline comparison using a single audience. Source availability determines the recoverable evidence. Both availability and capture determine which saved readings we can add. The output names both cutoffs. Historical mode remains the way to ask what the store had at a specific time.

| Evidence through | Interpretations through | What reaches the reader |
|---|---|---|
| 09:19 | 09:45 | No editor note, so neither reading based on it. |
| 09:22 | 09:26 | The editor's exception and its interpretation a2. |
| 09:22 | 09:45 | The same records plus a4, the assignment already in the note. No delivery confirmation. |
| 09:40 | 09:45 | The assignment and the separate confirmation, including a3 based on a2. |
| 09:50 | 09:55 | The editor corrects the team name. The original support for a2 and a4 drops out, as does a3. The editor's independent confirmation s5 is still visible. |

**Sharing a source and depending on another interpretation have different consequences.** With the note unchanged, removing a4 leaves a2 and a3. Removing a2 withdraws a3 but leaves a4. When the note itself changes, exact version matching withdraws all three interpretations. The editor explicitly kept the approved remedy. Losing the old interpretation does not revoke it or call for another publication. This is where a reader benefits from seeing other citations and comparing passages before deciding what to repeat.

## Checks and limits

The [tests](../../experiments/replay/test_annotations.py) compared the complete rendering before and after adding a4 and the correction, reversing input order too. All 129 earlier views matched across 43 minute cutoffs and three modes, including the annotated header. A separate comparison held old evidence fixed while allowing later annotations through 09:55. No full archive digest or hidden record count goes to the reader. Keep the input manifest with the investigator.

The Python and SQLite implementations agreed on membership for 100 pairs of cutoffs. The coordinator also compared 40 CLI outputs against [the prior version](https://github.com/lossyrob/simplex/tree/e0f3743f55884f491c225a5fb27512621c7c201a), covering 13 guide times and seven issue times in both original modes. All matched.

These checks cover well-formed inputs with declared support. A later reader can still import hindsight into words attached to a valid old source. The tool cannot check whether the text follows from that source. Keep attribution and inspect the original wording when the interpretation matters. We have no evidence here of a better working decision.
