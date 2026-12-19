# Offline operator review queue

Run from the workspace root with Python 3 and PyYAML.

```sh
python3 -B contribution/review_queue.py july.json
python3 -B contribution/test_review_queue.py
python3 -B delivery/test_preflight.py
```

Pass any snapshot with unique operator IDs and a complete, nonempty set of
watched Kafka resources per operator. Omit `target` for the June default of
0.46.1, or specify 0.46.1 or 0.47.0 explicitly. The report shows the target
on each row and marks defaults. Keep the input with the report, tools and
bundled catalogs. The report records the input path and SHA-256 for replay.

Use the first two operators marked `advance` in snapshot order if no other
priority was supplied. One slot covers one operator and all its watched
resources. Keep eligible overflow in order for future slots. The follow-up
engineer gets the screen's primary decision plus its other findings and
target-specific next actions. Refresh the projection after follow-up and
before relying on a deferred result.

[July rehearsal sample](sample.md) · [July handoff](../july.md) · [Compatibility screen](../delivery/preflight.py)
