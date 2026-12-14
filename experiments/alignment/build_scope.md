# Can two missing build numbers count as a match?

**Two blanks alone establish nothing about the build.** If we're deciding whether to ship r7 and the report says “passed” without naming a build, the agent should first look for the run's build identity. Until it finds that link or establishes that the result applies across builds, the release question stays open.

## A counterexample that changes the work plan

The [catalog](../catalog/catalog.json) has a successful run on server A for r7 and an older success on B for r6. We need both on the target build. I used that older result in place of the illustrative fresh test on B, leaving the successful manifest check, inventory and conflicting audit in the example.

| What the checker could see | Pair and fleet with the complete inventory | Work still requested | Two proposed README edits |
|---|---|---|---|
| Target r7, A on r7, B on r6 | Open | Retest B | Hold for review |
| Build removed from the question and relevant records | Both entailed | Nothing | Propose both |
| Same fields set to `unknown` | Both entailed | Nothing | Propose both |

The underlying runs stayed the same. Removing information erased the retest from the plan. This is the reverse of what we want for a build-specific release decision. The README effects concern the trial's suggestions in memory. The actual fixture, README and saved patch remain unchanged.

## Which distinction matters?

**The check needs to know which builds the promise covers and which the evidence supports.** Matching text cannot supply either answer. In a small example with just r6 and r7, I varied the visible labels separately from the promised and supported builds.

| Situation | Current behavior | Suggested judgment |
|---|---|---|
| Both identify r7 and the run supports r7 | Counts | Count for r7 |
| Builds differ or only one side has a build | Stays open | Investigate the mismatch or missing side |
| Both omit the build with no further evidence | Counts | Recover the requirement and run context |
| Both explicitly say unknown | Counts | Keep the unknowns separate until linked |
| Both omit it because the claim is independently established for both builds | Counts | Count within that documented range |
| Both say all builds, only r7 was tested | Counts | Seek evidence for r6 or justify independence |
| Both say all builds and both are supported | Counts | Count within the stated range |
| The plan asks about r7 and valid evidence covers both builds | Stays open | Count the r7 part if the other conditions match |

A condition that applies to every build can require **more** evidence. A genuinely build-independent claim can require less. For example, a fixed registry snapshot might establish which servers were enrolled regardless of the binary being tested. That alone says nothing about whether a particular binary reached each one.

## What the experiment measures

The [previous review](paired/README.md#what-happened) covered a field missing on one side. Here the [direct checker](../catalog/check.py) compares all keys present on either side. The [candidate search](impact.py) compares whole dictionaries. Both accept two identical gaps. In eleven deliberately chosen comparisons they agreed with each other. Against the trial's separately supplied interpretation, they counted three unsupported cases and left one supported case open. An earlier snapshot stayed excluded even when both build fields said `all`.

For the downstream trial I also exercised the [remaining-work calculation](../catalog/test_propagation.py) and [README replay](replay.py). The unrelated opening recommendation and installer question held throughout. A human supplied the intended build coverage. This test does not discover the coverage of a real source.

**Proposal only.** Preserve a reason for treating a dimension as irrelevant when the choice matters. Distinguish missing information from an explicit unknown so the next agent knows what to investigate. Neither justifies closing a build-specific decision on its own. Revisit if a manifest or other evidence can establish the exact build indirectly.

Run `python3 -B experiments/alignment/build_scope.py` from the repository root. This uses in-memory copies of the checker inputs from Crank 7. Python 3.9, 3.10 and 3.11 on macOS gave identical results.
