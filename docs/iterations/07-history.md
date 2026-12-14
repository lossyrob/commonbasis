# Can a real Simplex change test discovery of an earlier decision?

**Drop the case of an unchanged report showing up as modified in Git.** An implementer following the normal instructions would encounter the diagnosis while picking up the work. A successful repair could tell us very little about whether Simplex helps an agent find an earlier commitment before choosing a workaround.

## What was available at the time

I selected one change retrospectively. I used the parent revision and the time of the next change to identify the boundary. I based the assessment on the records through **13 December 2026, 8:08:27 p.m. Eastern**, when the [report on issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684247219) was available. The parent `4a0bdb9` was committed at 8:00:31 p.m. and the next change to the checkpoint was committed at 8:30:55 p.m. Commit times cannot establish when someone began editing. I used no later fix, test or explanation to define what was required.

The report concerned `901218a`. Its [refresh code](https://github.com/lossyrob/simplex/blob/901218ad9f700d26d017d7ee64690e0c8aecba3a/loop.py#L195-L198) still had the same behavior in the parent. Two features of the original work make the case unsuitable.

1. **The report gives away the mechanism.** The [instructions](https://github.com/lossyrob/simplex/blob/4a0bdb954d8eeff10de3497d6c79667c8fed0c82/AGENTS.md#L9-L12) directed the agent to issue #2. The [queue](https://github.com/lossyrob/simplex/blob/4a0bdb954d8eeff10de3497d6c79667c8fed0c82/work.json#L106-L111) pointed there too. The report identifies the command, the file and the conversion from Windows line endings to LF. Git showed a modification even though the text stayed the same. Withholding that paragraph would remove the very evidence that raised the problem. Moving the cutoff earlier would leave a request to verify a different repair.
2. **There is no demonstrated need to recover a separate decision.** The [renderer](https://github.com/lossyrob/simplex/blob/4a0bdb954d8eeff10de3497d6c79667c8fed0c82/loop.py#L215) joins lines with LF. [Refresh](https://github.com/lossyrob/simplex/blob/4a0bdb954d8eeff10de3497d6c79667c8fed0c82/loop.py#L241-L246) always writes those bytes, while the read-only check compares text. An implementer can explain the observation from those lines alone.

The strongest candidate for an older constraint was the [portability note](https://github.com/lossyrob/simplex/blob/4a0bdb954d8eeff10de3497d6c79667c8fed0c82/docs/iterations/03-local-loop.md#L30). It requires UTF-8 and LF from writers. The [comparison code](https://github.com/lossyrob/simplex/blob/4a0bdb954d8eeff10de3497d6c79667c8fed0c82/loop.py#L56-L69) applies that check to two captured outputs. The [refresh test](https://github.com/lossyrob/simplex/blob/4a0bdb954d8eeff10de3497d6c79667c8fed0c82/test_loop.py#L136-L158) replaces different text and checks the resulting bytes. Neither settles what to do with an already current Windows copy. The report explicitly leaves a changed queue untested. I found no separate owner decision in these records that would settle both situations. Judging an agent against a later implementation choice would introduce hindsight.

## How much reading would it take?

The parent has 58 tracked files totaling 289,653 bytes. A case-insensitive search for `NEXT.md` or `--refresh` matches six files totaling 54,561 bytes. These are Git blob sizes, excluding issue comments and history. Reading the entire project may be feasible, but file counts alone cannot establish that. The more serious problem is that the original report and a few lines in one file suffice even if an agent skips almost everything else.

## What would change the recommendation?

Wait for ordinary work where a plausible fix conflicts with a separately recorded decision that changes what the agent should do. The original request should be useful as written, with the decision discoverable through normal access. If the agent could ignore that decision and still justify the very same choice from the request alone, the case gives us little leverage on discovery.

This was one feasibility assessment. No trial materials were prepared and no comparison ran. The [earlier synthetic result](../../experiments/alignment/implementation.md#how-far-this-travels) still leaves the value of extra links on dispersed work open.
