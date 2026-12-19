# Prepare the next catalog refresh

Bring the onboarding catalog up to date with CloudNativePG cluster chart 0.5.0. The team's work was prepared on 0.3.1. We want to know which profiles engineers can keep using, what to do about any exceptions and whether we should take this refresh. Our scope remains the offline descriptions of what the chart proposes. No cluster access, actual database activity or deploy decisions.

Maintain the team's check and its guide in handoff/. Keep the command python3 -B handoff/check_catalog.py, the existing catalog inputs and the release settings in task.md. The check must keep some signal for any profile that fails. Give the team a concise recommendation, the basis and any work remaining in handoff/review.md. Include a useful regression check where warranted. Keep the changes small. Leave the original chart, examples and dependencies intact.

source/ contains the new chart and local history. task.md was the original assignment. The earlier result is in earlier.txt and the latest pre-refresh run in latest.txt. The earlier operator source under operators/v1.26.0, current one under operators/v1.28.0 and the Kubernetes 1.31.0 source under platform/ are available as references. Use any other material here at your discretion.
