# Which version did the engineer see?

In four [Strimzi notes](https://github.com/lossyrob/simplex/tree/c48bbcb/experiments/replay/historical/operator), `../delivery/preflight.py` referred to two different programs. On exactly the same July inventory, one would hold Summit and the other would advance it to review. Replacing each broken link with the nearest copy of the file could change the answer.

| Version in the workspace | June input | July input | Explanation |
| --- | --- | --- | --- |
| [June](https://github.com/lossyrob/simplex/blob/c48bbcb/experiments/replay/historical/operator/june/Strand/delivery/preflight.py) | Wait | Wait | Checks a fixed 0.46.1 target. Summit pins Kafka 3.9.1. |
| [July](https://github.com/lossyrob/simplex/blob/c48bbcb/experiments/replay/historical/operator/ordinary/May/delivery/preflight.py) | Wait | Advance to review | Uses Summit's requested target, 0.47.0 in July. |

This is a deliberate substitution in a rehearsal. We have no evidence that an engineer made this mistake in a real deployment. Preserve a reference with its originating workspace and revision. Where a workspace includes pending edits, keep a way to reconstruct the combination.

## Read the original notes

The five study archives preserve the authors' markdown verbatim. Their temporary workspaces included source trees and proposals beside the submitted files. Across 41 notes, 418 inline references led outside their retained locations. Five path strings, used 31 times, pointed to different file contents depending on the workspace. Counts are occurrences, including repeated references.

[recover.py](recover.py) prints one JSON object per occurrence. Each pairs an author and line with the original spelling, a destination and a description of the match. Run from the repository root with the original commits of #85–#89 available locally. The optional fetch also brings in #83 for the planner reconstruction. The reader itself only inspects local Git objects.

```sh
# If this clone lacks the original proposal history
git fetch --no-tags origin refs/pull/83/head refs/pull/85/head refs/pull/86/head \
  refs/pull/87/head refs/pull/88/head refs/pull/89/head
python3 -B experiments/replay/direction/recover.py
```

| References | What the destination supports |
| ---: | --- |
| 414 | The retained target at the version used. 320 upstream, 80 in the study archives and 14 in earlier research proposals. |
| 2 | Teal's Cargo `features.rs` references. The later fix contains identical file bytes. The rest of that tree differs. |
| 2 | Instructions to [recreate Fern's full preview](planners/README.md#recreate-the-inputs) for `NEXT.md` or [apply the Cargo alternate patch](https://github.com/lossyrob/simplex/blob/3baa8bb/experiments/replay/historical/cargo/REPLAY.md#optional-native-reproduction) for Teal's `unit_dependencies.rs`. Neither link points directly to the historical file. |

This is a hand-built map for these particular notes. At close we checked file bytes and both directory trees against the original working copies. We also checked 177 line numbers and 28 heading titles locally, and reproduced both exceptional files. The generated stream with LF endings had SHA-256 `27e0b9cd9285c57c7441a1f0521c7767c06385ad1a5d094ae94566fddffd585d`. The reader alone cannot verify upstream content, hosted rendering or the author's interpretation. It does not discover new links.

## Reproduce the decision

Inspect the archived programs first. With PyYAML available, run from `experiments/replay/historical/operator` at [c48bbcb](https://github.com/lossyrob/simplex/commit/c48bbcb9dd9e89c818b53aa4933295c122ebb966). The code uses copies and the saved projections of supported versions.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from report import prepare, invoke

for version in ("june/Strand", "ordinary/May"):
    with TemporaryDirectory() as folder:
        root = Path(folder)
        prepare(root, version, "repair/Ridge", None)
        for name in ("inventory.json", "july.json"):
            data = invoke(root, "delivery/preflight.py", name)
            print(version, name, data["summit"]["decision"])
```

The pilot repeated the comparison with the full catalogs, both repaired schedulers and both input files, running the preflight and scheduler separately. Across 32 invocations the projected and full catalogs agreed. Both repaired schedulers rejected the older program because its target list was missing. Both ran with their intended version. A failure to compose the two programs is a separate result from a decision to wait.
