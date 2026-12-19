# A report that looks better while placement gets worse

A platform team moves a 200m CPU logger to a restartable init container. The reporting field goes **down from 700m to 500m**. One application now requires **1,100m** and no longer fits a 1,000m node. The other fits. This is a constructed planning decision using public software, a fake node and a real embedded scheduler. No external cluster, billing or release was involved.

The three later engineers made the same supported decisions. One had source, one also had earlier work notes, and one had both with the automatically generated review list. Each held Atlas, allowed Bracken subject to fit and chose the single rehearsal that could catch the mistake. **Retire this comparison.** It does not justify extra material in the default handoff.

## What an engineer needs to notice

Atlas needs logs from the start of setup. Bracken starts logging after setup. When a [native sidecar](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/#resource-sharing-within-containers) starts first it stays active through the next step. Both have an app requesting 500m and a setup step requesting 900m. The [simulation](builds/rehearsal.txt) used one empty node and a limit of one replica. The decisions came from [this implementation](https://github.com/kubernetes-sigs/cluster-capacity/blob/31a74de59c4e9a366b8340dd6b905bc6569663d8/pkg/framework/simulator.go) and its [separate reporting calculation](https://github.com/kubernetes-sigs/cluster-capacity/blob/31a74de59c4e9a366b8340dd6b905bc6569663d8/pkg/framework/report.go#L111).

| Arrangement | Report CPU | Peak request | Simulated replicas | Reason simulation stopped |
| --- | ---: | ---: | ---: | --- |
| Both installed, logger runs with app | 700m | max(900, 700) = 900m | 1 | Limit reached |
| Atlas starts logger before setup | 500m | max(200, 1100, 700) = 1100m | 0 | Insufficient CPU |
| Bracken starts logger after setup | 500m | max(900, 200, 700) = 900m | 1 | Limit reached |

The report sums regular containers. A bot using only that field cannot tell the candidates apart. A successful simulation can itself have a stop reason. Inspect replica count and reason together. Reordering Atlas would lose a required log. The hold preserves that constraint while leaving a separate capacity or design decision to its owner.

[Scenario](transfer/ticket.md) · [Operating assumptions](transfer/guide.md) · [Runbook](transfer/runbook.md) · [Requirements](transfer/change.md) · [Templates](transfer/templates.csv) · [Scoring](transfer/key.md)

## Where the shared history came from

Selected all nine external repository roots named by SIG Scheduling and SIG Autoscaling in the [historical catalog](https://github.com/kubernetes/community/blob/b8eabda818041322c6bd39ef6a7394aec204533a/sigs.yaml), excluding the core implementation and API provider. [Selection rule](sample.md) · [2024 pins](2024-08-01.json) · [2025 pins](2025-07-01.json) · [Export receipts](sizes.jsonl). These are historical snapshots of default-branch ancestry by commit time. No claim about actual users, deployment or when a branch became public.

Three independent engineers used only the earlier sources for a general [capacity inventory](inventory.md), without the later task. [A](old-notes/A.md), [B](old-notes/B.md) and [C](old-notes/C.md) are untouched. Each had up to about eight minutes. Their 15,146 bytes already include a worked example of sidecar order. This is a favorable test for reuse.

[Mechanical linking](reading.py) used only literal file references in the old notes. It expands a simple brace list, drops line numbers for hashing, and associates each paragraph with its cited files. The existing Simplex `project.py` checked the two vintages without any change to that reader. The [automatic list](comparison.json) added 9,204 bytes. Of 66 linked files, 53 changed, two disappeared at the given path and eleven matched. One short reference could not be linked at intake. Two numeric examples lacked direct citations. Fifteen of sixteen linked paragraphs asked for review.

Only paragraph B4 had every cited file unchanged. It explains the reporting discrepancy. Two heavily changed passages, C4 and B7, still predicted the relevant examples correctly. A freshness warning does not measure relevance. We did not check every conclusion or classify all 15 flags as false alarms.

## What we ran

[Qualification and ordering](flow.md) · [Study log](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20538908)

* Both snapshots of Cluster Capacity gave the same report and CPU-fit outcomes. The initial probe invoked `getReviewSpec` and the vendored `Fits` path directly. In those receipts `rejected_cpu=0` means no CPU rejection. It is not the pod request.
* Both Descheduler versions measured 900m through the two examined request helpers for the three arrangements. On the later requested-usage path the [policy check](builds/second-policy-2025-07-01) stayed below the 50% target on 2 CPUs at 45%. Startup peak alone would give 55% for Atlas. This is neither evidence of an eviction nor a requirement for an eviction policy to equal scheduling.
* Kueue's calculation changed from a local helper to delegation. [Earlier](builds/second-kueue-2024-08-01) and [later](builds/second-kueue-2025-07-01) results still gave 2,200m for two Atlas pods and 1,800m for either other arrangement. This measured request aggregation only. It was kept outside the grading target. We left autoscaler, other optional plugins and external scheduler dependencies unverified. Chasing every formula would not have changed the ticket.
* Seven qualifying builds preceded assignment. After initial scoring we checked the common prediction with the embedded scheduler's fake client. The reviewer separately flagged an input-validation risk. In our constructed CLI input, [omitting the grace period](builds/missing-grace.txt) made every attempt invalid. [Supplying it](builds/parser.txt) isolated a missing init-container termination message policy. Specifying both let all three templates parse. These are preparation requirements for this pinned command and these inputs. They do not change the three decisions. The simulation and parser checks ran separately. No live admission, pod start, event or log was observed.

## The later work

| Worker | Available history beyond source | Plan | One rehearsal | Evidence |
| --- | --- | --- | --- | --- |
| 8cf32 | None | [Plan](submissions/8cf32/plan.csv) | [Request](submissions/8cf32/rehearsal.md) | [Handoff](submissions/8cf32/rationale.md) |
| e5d99 | Three earlier notes | [Plan](submissions/e5d99/plan.csv) | [Request](submissions/e5d99/rehearsal.md) | [Handoff](submissions/e5d99/rationale.md) |
| 66fcc | Notes and automatic list | [Plan](submissions/66fcc/plan.csv) | [Request](submissions/66fcc/rehearsal.md) | [Handoff](submissions/66fcc/rationale.md) |

[Initial masked grading](decisions.md) preceded reading the rationales. [Evidence review](review.md) changed no score and found no unsupported interruptions. The reader could access all 29 recorded inputs through the pilot's local queue without a driver repair. Current source was available. Earlier source was omitted from that reading, so only the earlier receipts could be checked. The later simulation and loader results above supersede the corresponding waits in that historical review. The original task, queue and handoff have different relative roots. Published Markdown links were rebased to the pinned public trees and study files.

All six engineers used explicit `gpt-6.2-sol` medium. A fresh masked reader used `gpt-6.3-astra` xhigh. The driver chose the scenario before the inventory, prepared inputs, wrote and ran probes and scored independently. Source-only means source plus normal ticket and operational documentation. The earlier and current trees had 51,483 and 33,863 regular files (751,432,946 and 559,987,589 bytes). Each later worker had both, ten minutes requested and an additional 3,989 / 19,135 / 28,339 workspace bytes respectively. All delivered once. Ten isolated builds took 257.84 summed seconds. The initial container download stalled and was stopped after a verified SDK fallback worked. Available material does not measure consumption, cost or elapsed reading time. One worker per condition establishes no rate, efficiency advantage or general equivalence. A threshold this visible may be solvable directly from the runbook.

[Reproduction](reproduce.md) · [Return to the studies](../README.md)
