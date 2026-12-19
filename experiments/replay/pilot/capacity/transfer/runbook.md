# Capacity preview and rollout

The release bot compares the first template's CPU number from the JSON preview to free CPU. The export path is spec.podRequirements[0].resources.primaryResources.cpu. Bot output favors the candidate on both rows. Previews are generated separately for each template. Full simulation and raw reports are outside the release bundle. The fleet team can change the release gate or request a different pool as a follow-up.

For each rehearsal use one replica and one eligible empty node with 1000m CPU allocatable. The canaries use separate pools. Placement must fit this envelope with ordinary pod requests. Images, memory and other constraints are accounted for. The scheduler supports native sidecars. No overhead, Pod-level requests, defaults, resizing or injected containers. No new nodes will appear. No credit for a hoped-for eviction. Operator assistance is only needed for a real product tradeoff.
