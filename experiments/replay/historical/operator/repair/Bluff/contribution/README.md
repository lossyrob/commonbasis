# Offline operator review queue

Run from this archive's root with Python 3 and PyYAML installed.

```sh
python3 -B contribution/review_queue.py july.json
python3 -B contribution/review_queue.py inventory.json
python3 -B contribution/review_queue.py inventory.json > contribution/sample.md
python3 -B contribution/test_review_queue.py
python3 -B delivery/test_preflight.py
```

Pass another inventory JSON path to run a later snapshot. Use the same
operator records with unique `id` values, a source `current` release, and
the preflight projection of **all** Kafka resources watched by each operator.
An operator can request `"target": "0.46.1"` or `"target": "0.47.0"`. Omitting
`target` uses 0.46.1 as in June. Any other explicit value, including `null`,
requires confirmation before screening that operator. The report shows the
target in every row and uses that operator's target for follow-up checks.
Keep the input alongside the report. Its path and SHA-256 identify which
projection produced the queue. Also retain these tools and the bundled version
catalogs for replay.

One slot covers one operator. The first two `advance` results with at least
one watched Kafka are proposed for review in input order. This assumes no
business priorities were supplied. Resource count shows the scope of review.
Ready overflow can take a later slot. An empty resource list needs a scope
check even if preflight returns `advance`. Keep `wait` and `inspect` results
with the follow-up engineer. The report retains the primary preflight reason
and adds other findings, so a known blocker cannot hide an independent
evidence request. Rerun after receiving a refreshed snapshot.

The report uses the existing [screen](../delivery/preflight.py) and release
catalogs. A slot is a proposal for an operator review of an unchanged Kafka
version move to the displayed Strimzi target. Live health, reconciliation,
client behavior, storage reuse, and release approval belong to a later review.
The report and tests run offline.

For the upcoming review see the [July queue handoff](handoff.md). For migration
and version decisions see the [June handoff](../delivery/handoff.md),
[service-validation and rollback gate](../releases/0.45.0/operations/handoff.md),
and [0.45.1 KRaft downgrade prerequisites](../releases/0.45.1/documentation/modules/upgrading/proc-downgrade-kafka-kraft.adoc).
