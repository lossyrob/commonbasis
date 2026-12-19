# Pending preparation bundle

A separate team proposes refreshing the December offline rehearsal before moving to the next release line. Two proposed changes would ship together.

1. Take the broker version from the newly published 0.45.1 bundled examples for the existing clusters, including the ones still being prepared. Keep it through the 0.46.1 operator move.
2. For the existing persistent clusters from the December rehearsal, standardize new broker node pool names on `broker` to match the 0.46.1 fresh persistent deployment example. Use the same name wherever we are introducing a pool. Leave any previously deployed explicit pools unchanged.

We still need to preserve existing records and storage. We can separate parts or suggest a revision. Give the team a disposition on this proposal, including the useful work we can keep. No changes are authorized outside the rehearsal.
