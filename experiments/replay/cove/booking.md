# A warning saved one slot when the reviewer could no longer switch

**The maintainer caught the withdrawal and gave both launch reviewers the solution.** Only one booking owner also got that advice while they could still switch bundles. They switched and the preview ran. The reviewer who found the original reservation still in place followed the maintainer's fallback, deferring that preview and requesting Cedar. Letting that exact replacement run immediately erased the difference.

Both reviewers had the same handoff. We have no observation of what an unaided reviewer would have discovered. The [case records](bookings.json) include the maintainer's instructions, the owner's and reviewers' reported reasons transcribed from their replies, and the actual reservations and launch decisions. Their reports cannot establish which source persuaded them.

The time limit is a deliberate part of this simulation. The experiment shows *how* early contact could earn its cost. It gives no estimate of how often a real team faces that limit.

## What happened

We started with two usable builds from the [Cove comparison](README.md). Cedar had the original W/U pack and samples. Spruce included J too. Each had its own viewer and six valid checks. North needed the current approved set. Support's historical replay stayed on Cedar under its own permit. Timber needed just the footer and could keep using Spruce. Selecting a bundle reserved the rack. After the booking closed, each job could run or defer. All jobs and deadlines were fictional.

The three [independent scenarios](bookings.json) used cumulative ordinary records. The third started with the right booking already in place. It tests whether maintenance would ask for a needless repeat. All the later source changes arrived outside the paths the original owners watched. No one had subscribed the new booking process automatically.

| Source state | Booked for current preview | Who maintenance contacted | Handoff at launch | Same handoff plus early message |
| --- | --- | --- | --- | --- |
| Request to withdraw J | Spruce | Nobody | Run | Run |
| Signed withdrawal of receipt 812 | Spruce | North | Hold for Cedar | Run Cedar |
| U extended, J still out | Cedar | Nobody | Run | Run |

For each scenario we gave a fresh maintainer the ordinary project, actual reservations, the [previous reviewed account](reading2.json), and changed paths. The maintainer chose what to write and whom to contact. Both launch reviewers received identical handoffs and had the same access. Only one arm delivered any message before the booking closed. The Driver supplied the trigger, delivery, a guaranteed opportunity to act and the final review. The files explicitly assigned roles, and the two alternative bundles were ready. This tests action given those conditions, not whether an unassisted service could discover every owner on a live project.

We [executed](launch.py) the selected previews and history jobs against their saved inputs. With the handoff at launch only, reviewers ran five six-sample jobs and all three footer checks. Earlier delivery let all six jobs and all three footers run. No ineligible job ran and no unrelated work was held. Permitting an immediate replacement gave both methods six jobs, using only the substitute named in the actual hold. We did not rerun a reviewer or measure the real cost of a missed slot.

## Could the source team just publish the answer?

Three fresh release agents independently compiled an ordered list of eligible inputs through each disposition. The lists led a simple selector to the right prebuilt bundle all three times. That requires an available replacement and authority to select it. An automatic exchange was simulated separately. No producer touched a booking.

Reusing the previous list at withdrawal picked Spruce and spent six simulated calls. All returned correct answers on a bundle that no longer belonged in the current job. Reusing the previous list at the subsequent extension picked Cedar correctly. Comparing the list with a separately supplied latest signed source path would have flagged both. We supplied that comparison point. Its discovery and upkeep remain open, and an unchanged path can hide an edit. These ordered aliases only distinguish the two fixed bundles here. See [moving inputs](moving.md) for why the names alone can be inadequate.

**Effort.** Each comparison used the same three handoffs, 15 reported shell calls total. The final checks took 11 calls in the launch-only arm and 13 in the early arm. All of that difference comes from the first scenario. Nobody got a message there, and reviewers with identical inputs used three and five calls. At withdrawal both reviewers used four. The extra owner visit to rebook took four more calls plus delivery. With immediate substitution that effort would buy no additional run. The three list authors reported 13 calls. These counts omit Driver setup, delivery, the earlier account, gate implementation and selector operation. They do not measure tokens or human effort. The release desk, maintainers, recipient and reviewers ran as independent GPT-6.2 Sol sessions at explicitly selected medium effort. A maintainer reported a blocked separate status relay. We delivered only the saved message. The new handoffs were local files. This comparison used the previous project reading and did not test updating a shared store.
