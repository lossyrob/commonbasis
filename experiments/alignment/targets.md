# Can the proposed README describe this revision?

13 December 2026 · Observation by the coordinating agent during the [first design review](../../docs/intent/design-review.md#work-in-flight). The candidate statement comes from [the patch at 20acefb](https://github.com/lossyrob/simplex/blob/20acefb69a1a66e23aebfbbf3fdb5e606de4b867/experiments/alignment/proposed.patch#L21).

> A separate [README alignment trial](./) flags new observations that could change an answer. It finds a conflict between two inventories while preserving the result for A and B.

## What happened

The four revisions have the same root README. I deliberately gave the reviewer at `20acefb` each revision's README **text** while holding its development evidence fixed. Separately, I checked what each target could demonstrate from its own files.

| Target at the time of review | Reviewer proposed the trial sentence | Linked directory present | Target's own impact check |
|---|---|---|---|
| `de3c164` · main | Yes | No | Unavailable |
| `2826e2b` · first handoff | Yes | Yes | Unavailable. Only claims, contributions and routing files |
| `4b92870` · initial replay | Yes | Yes | Inventory conflict, A and B still established |
| `20acefb` · revised replay | Yes | Yes | Inventory conflict, A and B still established |

This deliberately mixes revisions. The normal command reads the local checkout. [The review function](https://github.com/lossyrob/simplex/blob/20acefb69a1a66e23aebfbbf3fdb5e606de4b867/experiments/alignment/replay.py) accepts text and observations without a target revision. A caller could carry a perfectly applicable text patch across that boundary and silently carry the wrong evidence with it.

**What follows.** Keep the candidate for the development work. Withhold the present-tense behavior claim for the first two targets. A directory check alone misses the second case. Requiring the exact same commit as the author would unnecessarily exclude the third. The opening about purpose can be considered separately. No publication decision follows.

**Outside the six tracked passages.** The root README asks whether a fresh agent can find the affected conclusion and bring the operator only the judgment requiring authority. This probe supplied the target question and knew the defect. That [question remains open](../catalog/03-bootstrap.md).

## Reproduce

From a checkout with these Git objects, run the following with Python 3.9 or later. It runs the pinned experiment code in temporary directories, leaving the working tree alone. The last column reports the conditional fleet and pair answers with the target's own sample inputs.

```sh
python3 -B - <<'PY'
import io, json, os, subprocess, sys, tempfile, zipfile
from pathlib import Path

def git(*args):
    return subprocess.check_output(["git", *args])

def snapshot(ref, dest):
    data = git("archive", "--format=zip", ref, "README.md", "experiments")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        archive.extractall(dest)

with tempfile.TemporaryDirectory() as tmp:
    source = Path(tmp) / "reviewer"
    snapshot("20acefb", source)
    sys.path.insert(0, str(source / "experiments/alignment"))
    from replay import HERE, read_rows, run
    batch = read_rows(HERE / "arrivals.ndjson")
    for ref in ("de3c164", "2826e2b", "4b92870", "20acefb"):
        target = Path(tmp) / ref
        snapshot(ref, target)
        text = (target / "README.md").read_text(encoding="utf-8")
        _, patch = run(text, batch)
        trial = target / "experiments/alignment"
        evidence = "unavailable"
        if (trial / "impact.py").is_file():
            # The archived writer uses the pipe encoding for its Unicode output.
            result = json.loads(subprocess.check_output(
                [sys.executable, "-B", "impact.py"], cwd=trial,
                env=dict(os.environ, PYTHONIOENCODING="utf-8")))
            evidence = (result["closed"]["if_included"], result["pair"]["if_included"])
        print(ref, "edit", "README alignment trial" in patch,
              "directory", trial.is_dir(), "inventory/pair", evidence)
PY
```

## A practice to test

When suggesting a present-tense capability, name the intended target and look for a way to demonstrate the claim there. If the evidence belongs to pending work, keep the useful draft and say what would make it applicable. Revisit when the target, implementation, sample or wording changes.

This record is a regression example. It offers no evidence yet that an agent will discover a different missing dependency, or that the practice saves effort. See the [comparison proposed for iteration 1](../../docs/iterations/01-pending-work.md).
