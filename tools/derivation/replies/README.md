# Which request did “Done” answer?

Can a maintainer cite [the workstream regression](https://github.com/lossyrob/commonbasis/blob/ff6d49d496ce53304cf5ae6176b5ed929e359117/tests/workstream.py#L139-L166) to illustrate [the return guidance](https://github.com/lossyrob/commonbasis/blob/ff6d49d496ce53304cf5ae6176b5ed929e359117/docs/workstreams.md#reconstruct-a-delegation)? A useful test must include an answer to the original request **after** the same question is asked on a revised proposal.

Read the fixture at lines 66–80, 106–115 and 139–166. O (72) asks “Confirm A” and A (107) answers it. N (139) asks “Confirm A” again. D (140) answers O even though it arrived after N. The explicit link at 147, full request map at 164 and earlier basis at 166 establish the expected assignment. Neither “Done” establishes that the comparison passed. The revised proposal still has no assessment at 165.

## Replay the question

From a trusted checkout with a local build, run the following command. On Windows substitute your Python launcher and the path to the executable.

```sh
python3 -B tools/derivation/replies/replay.py ./target/debug/commonbasis
```

This creates and removes a disposable local SQLite project. It records [the proposal](proposal.json) and saves [the uses](model.json), [observations](inputs.json) and [relationships](rules.json) as data. It previews and selects versions inside this example only. A new host looks up the question by source, reads it from the store and checks the guide with its prerequisite. The script uses the expected fixture behavior as evidence. It does not run the underlying workstream test.

| Reading | Late reply to O after N | Reply to N | What the guide needs |
| --- | --- | --- | --- |
| Source or repaired link | Supported | Excluded | Nothing further under these premises |
| Hypothetically assign D to N | Excluded | Supported | Recheck the late example |
| Withhold D’s link | Unknown | Unknown | Recover the link |
| Question D’s role as an answer | Conditional | Excluded | Verify the entry kind |

A always supplies an early response to O. The guide depends on the separate late example, so retaining that early response alone cannot settle it. Correcting the deliberate transcription error spares the late check and reopens the search for an answer to N. This is a controlled change to the model input. No native answer to N was submitted. Only the four entries in this fixture at the indicated lookup are covered. The limited reading omits one attribute during evaluation and does not restrict access to the original project.
