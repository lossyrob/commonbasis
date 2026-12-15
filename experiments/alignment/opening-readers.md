# What the two readers returned

Crank 29 · [Questions and criteria](../../docs/iterations/21-purpose.md#reader-questions) · [Text under consideration](../../docs/iterations/22-opening.md#proposed-opening)

The first readings below preserve the five answers from each session, with line numbers relative to the document each received. The access disclosures are summarized separately. Both first answers were complete before additional files were supplied. No evaluation feedback went to either reader.

## Current opening alone

1. Simplex is an experiment in helping people and agents work out what remains to achieve a goal, what evidence would show they’re done, and which decisions to revisit as things change (3–5, 9–13).
2. I’d have product describe the intended outcome and release share what it verified and under what conditions. Together they’d identify gaps and record when to reconsider decisions. That division of labor is my inference. The README encourages using ordinary work but says nothing about required tool changes, integrations, or how the teams would exchange information (5, 17–21).
3. With Python 3.9+, try the offline catalog checker, propagation example, and tests. They use synthetic observations and a small Boolean model. Someone must select relevant evidence. Don’t rely on automatic discovery or continuous checks (23–36).
4. Keep the old test result, compare what it covered with the changed design, and identify what still needs checking. I wouldn’t infer from ticket closure that the new goal is met. An agent can investigate. The operator sets direction, delegates authority, and decides whether to accept risk (9–13, 17–21, 25).
5. Who will notice that a change recorded in one team’s tool undermines a decision in the other’s, and how will it reach them in time? The example shows the checker can keep reporting success until someone connects the two (9–13, 25).

## Draft opening alone

1. Simplex explores how people and agents can compare plans against evidence, see what work remains and check whether past work still meets the goal. Today, a local checkpoint shows what an agent checked and proposes next (3–7).
2. The goal is for both teams to share intent, supporting evidence and unfinished work while keeping their own workflows. I’d expect each to make those facts understandable to the other. The README specifies no required tool changes or way to exchange updates (5, 20).
3. Try the offline catalog experiment with Python 3.9 or later. It uses synthetic observations to test assumptions and explore which checks might resolve uncertainty. Someone still selects relevant evidence. Don’t count on automatic discovery or continuous scheduling (25–38).
4. I’d compare the changed design with what the test actually covered, retain any results that still apply and investigate the gap. I wouldn’t treat ticket closure as proof. The operator sets authority and decides whether to accept remaining risk (11–15, 19–23).
5. Can an agent reliably notice that a change recorded elsewhere undermines an earlier conclusion before someone points it out? The example shows how a checker can keep reporting success while missing that change (11–15, 27).

## Prior context

Both readers reported one README open and no other file opens on the first pass. In separate disclosures they each reported seeing project instructions and relayed messages about Cranks 10–14. These mentioned design history, evidence, decisions and earlier evaluations. Neither reported seeing the alternative wording, this study's scoring guide or the other response. They were asked to put the earlier context aside. Their answers cannot establish how newcomers with no project context would respond.

## Current opening with additional sources

1. **Broader purpose.** Simplex aims to keep a shared understanding of the project accurate as people and agents choose designs, act, verify results, and revise what’s owed, even after delivery. It should also help them learn which review practices work and let operators challenge its conclusions (`docs/intent/README.md` 8–20, `docs/intent/design-review.md` 84–90, 136–146).
2. **Clearer participation options.** Product could consult the shared record while release uses its own tools to check changes and contribute evidence. Either could also run the Simplex processor to pursue outstanding work. Those roles are illustrative. Teams would need a common understanding of what each contribution establishes. The design lets them keep their workflows. Cross-platform operation and disagreement handling remain unproven (`docs/intent/design-review.md` 7–13, `docs/design/overview.md` 17–19, 25–37).
3. **More to try.** Alongside the offline catalog example, there’s a limited README alignment replay, a local checkpoint that proposes further work, and an on-demand check of one recommendation. People selected the mappings, sources, and checks. Don’t count on automatic discovery, background execution, or a working cross-platform processor (`README.md` 23–36, `docs/design/overview.md` 55–63).
4. **Same call, clearer test.** Check whether the design changed the obligation or how we satisfy it. Keep the old result scoped to what it tested. Explain why it still applies or seek the missing evidence, then make sure the release decision reflects the finding. The responsible operator controls delegation and accepts risk (`docs/design/overview.md` 11, 19, 27–35, `README.md` 17–21).
5. **Still unresolved.** Can a team using its own tools reliably spot a consequential change and get it into another team’s decision before they act? That’s an explicit aim with no demonstrated cross-platform result (`docs/design/overview.md` 19, 37, 59–63).

## Draft opening with additional sources

1. **Broader purpose.** Simplex aims to keep the team’s understanding of what exists, what it wants and what it still owes consistent as evidence and goals change. A new question can expose a gap even when no files change (`docs/design/overview.md` 11–23).
2. **More concrete.** Product could read shared findings and plan in its own tools. Release could contribute build-specific evidence and explain disagreements. Either could eventually run a processor to pursue outstanding checks. These are proposed levels of participation. Cross-platform operation remains unproven (`docs/design/overview.md` 25–37).
3. **More available locally.** Alongside the catalog experiment, try the alignment replay and local checkpoint. They work with selected evidence, mappings and tasks. Don’t count on them to find every affected decision or pursue work in the background (`README.md` 27–38, `docs/design/overview.md` 55–63).
4. **Same conclusion, clearer delegation.** Establish whether the old test applies to the changed design. Check uncovered cases within existing authority, even if the ticket is closed. Bring the operator a choice if scope is ambiguous or proceeding requires accepting risk. Record the decision and what would reopen it (`docs/design/overview.md` 11, 27–35, `docs/design/reconsideration.md` 19–25, `experiments/catalog/03-bootstrap.md` 27–31).
5. **Still open.** Can a fresh agent catch a consequential change when nobody supplied the right question or vocabulary? One replay missed a lost way to establish coverage while the overall answer stayed open (`docs/design/reconsideration.md` 27–33).

## Access record

The two sessions started separately without a conversation fork. The context disclosures above still apply. The current opening went to Tamarack and the preview to Sycamore by random assignment. Both first passes used one numbered copy of the assigned README. Both second passes listed filenames. Reader study filenames were visible to both and neither reported opening them. The current-opening reader encountered an earlier candidate in the [intent notes](../../docs/intent/README.md#first-readme-review) after the first reading. That text differs from the tested preview. Both read the [overview](../../docs/design/overview.md#how-factories-could-participate), which supplies much of the answer and an analogous build example.

| Session | Additional files, in reported order | Source bytes including README |
|---|---|---:|
| Current opening | `docs/intent/README.md` (7,550), `docs/intent/design-review.md` (14,344), `docs/design/overview.md` (10,080) | 34,851 |
| Draft opening | `docs/design/overview.md` (10,080), `docs/design/reconsideration.md` (3,631), `experiments/catalog/03-bootstrap.md` (3,732) | 20,534 |

Each reported three complete additional files with no repeated opens. Counts use the bytes of the indicated sources at `dcb31d1` and the assigned README. Listings, line numbers, supplied context, setup and messages are excluded. File contents were verified against the snapshots. The access lists are self-reports, with no independent audit of agent attention.
