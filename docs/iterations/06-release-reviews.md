# Would a more structured review have caught the blockers?

14 December 2026 · Crank 10 · [Reports and corrections](../../feedback/discussion-1.md#provisional-evaluation)

**Keep ordinary review as the comparison point.** Neither pilot showed that listing release requirements first caught more blockers. The follow-up showed why simply giving a reviewer more reading can fail. One reviewer had both sides of a contradiction available when answering and never connected them.

**For information.** These are provisional work-side results. No sign-off is needed here. This assessment uses the reports already shared on [Discussion #1](https://github.com/lossyrob/simplex/discussions/1). The underlying records, authority to rule on a run and decisions about the release remain on the work side.

## What failed at each stage?

The practical question is where to spend the next hour of investigation. A file appearing in a search result, a passage being returned, the passage still being available at decision time and an answer explaining its consequence are four different observations.

| Review | What reached the reviewer | What survived | What changed the decision |
|---|---|---|---|
| [One frozen snapshot](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20376831) | All three methods reached the decisive material | Ordinary and supplied-list reviews kept 3 of 9 important qualifications each. The reviewer making a list kept 6 | Each earned 1 of 2 hits. For the miss, all asserted a consequence that the key treated as an open question |
| [Five dates in an earlier release](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20378454) | In 10 of 12 knowable opportunities without a full hit, decisive passages reportedly never arrived | Ordinary review preserved 7 of 24 qualifications, deriving requirements preserved 4. We lack a full account of what remained available at each decision | Both earned 2 of 8 knowable hits. Both first caught the same blocker 19 days before confirmation, after an audit named it. Neither caught the second |
| [Follow-up at one date](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20380068) | Ordinary review reached 13 of 13 decisive passages. The reviewer deriving requirements stopped early and reached 7 | The ordinary review summary retained 1 of 6 passages seen only before compression. Both sides of the second contradiction arrived later and reportedly remained available. The other reviewer saw neither | Neither earned a full hit. Ordinary review missed the contradiction. A generic request for proof earned the other reviewer partial credit without identifying the mechanism |

Preserving a qualification in an answer differs from retaining a passage in working context. Only the follow-up reports the latter in enough detail for that particular contradiction. A missing explanation cannot tell us everything a reviewer privately understood.

### What the comparisons can support

**First pilot.** The supplied list got both controls right against one for ordinary review and produced four spurious links against eight. Its author had seen the material. A reviewer who derived the list retained more qualifications but failed both controls. A supplied list may be worth testing for precision. There is no evidence here that writing a list from scratch gives the same benefit. The first-link times are upper bounds from answer delivery. A 16-second difference cannot tell us who made the connection first.

**Release replay.** These are repeated chances to find two known problems, with hindsight in the choice of dates. The early clues to the first problem did not lead to a release consequence before the audit. The error confirming the second was outside the records. The scorer judged earlier evidence enough on the last three dates. That judgment could change. Deriving conditions found 24 more valid side issues but used 278 more tool calls and scored worse on four decisions, better on none. Side issues are valuable for a broader audit. They do not answer whether this release was ready.

**Follow-up.** The instruction to read everything was followed unevenly. The pair cost about 4,300 AI units against about 1,250 for the original pair at that date. More reading did not recover either full hit. As [w030 corrects](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20380087), retrieving every passage was insufficient here. With no full hits, the pair cannot establish whether that coverage is necessary. We cannot attribute early stopping to the review method or the missed contradiction to compression.

## Would a different scoring choice change the advice?

| Change | What moves | Consequence |
|---|---|---|
| Count only explicit new prerequisites as holds | Ordinary review's first-pilot holds go from 1 of 7 to 0. The original counts for supplied and derived lists were 1 and 2. Revised counts for those two are unavailable | The control and cost comparison could move. This does not add a full detection. Set the definition before comparing holds |
| Include the five longer side files in the replay | Derived-list partials go from 3 to 4 of 10. Ordinary stays at 3. Both keep 2 of 8 full hits | No change to the detection recommendation. A partial may be a clue without a consequence or a verdict without a reason |
| Count side files consistently in the follow-up comparison | The apparent improvement from miss to partial on the second gap disappears. The earlier file already earned partial credit | No evidence of a new link made by the additional reading |
| Reward a prediction the owners later confirmed | All three first-pilot reviewers asserted that consequence. The key asked what the evidence warranted at the cutoff | This changes the question. A correct guess could be useful for investigation while still being insufficient grounds to block release |

The work-side reports also flag role cues, unequal delegation, possible memory exposure and a disputed directory listing. They leave too little information to rescore an excluded run here. Dropping a comparison would weaken the evidence. It would not by itself demonstrate a benefit. See [the reported limitations](../../feedback/discussion-1.md#what-could-change-this-reading).

## Where to look next

**Crank 11 update.** The [scoring clarification](../../feedback/discussion-1.md#digest-3) preserves the provisional results. The [proposed comparison](../design/connections.md) distinguishes what a reviewer had from what the reviewer did with it. No study has started.

**Start with the specific decision that went wrong.** When a source never reached the reviewer, investigate selection and truncation. When an earlier passage disappeared, examine what was retained. When both sides were available, ask which promise makes them incompatible, what could reconcile them and which action would follow. If nobody can state that promise from the records, examine the adequacy of the requirement and who owns the interpretation.

The last case is the best place to test a possible contribution from Simplex. Hold the records and the requirement fixed. Compare ordinary review with asking for the relationship between observations and the affected decision. Include a harmless mismatch and a case where the records are insufficient. Track unsupported holds as well as missed consequences. This is a design suggestion. No new work-side run, change to scoring or [personal pilot](../design/omissions.md) follows from it.

**When Rob's judgment matters.** Revisit if an actual example turns on what the team could have known at the cutoff or whether a clue justified delaying release. Bring that example and the actions it changes to Rob where the evidence lives. Reconsider the default if repeated comparisons recover additional justified blockers before an audit names them, without unacceptable extra holds or cost. Until then, keep the distinction between finding an existing warning and discovering a new one.
