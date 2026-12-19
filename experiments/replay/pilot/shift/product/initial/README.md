# Shift digest

The Route Ops team publishes a small end-of-shift digest for one terminal from scanner exports. The runner writes a CSV for the floor display and JSON for dispatch, the scheduler, and terminal totals. Each run is independent. The scheduler owns when to run a digest and where to deliver it.

Run with `python -m routing_digest manifest.tsv out`. Input is a tab-separated scanner export with `lane`, `cartons`, and `scan_time` columns. The exports contain at least one scan. The staging wall reader lives in `routing_digest/wall.py`. Run the smoke suite with `python -m unittest discover -s tests`.

See [terminal setup](docs/terminal-setup.md) for the scanner inputs and the `tickets/` archive for rollout and integration work.
