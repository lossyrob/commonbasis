# Fleet engineering desk

The source exports in current are the releases selected for the new window, pinned 1 July 2025. Earlier versions in baseline are pinned 1 August 2024. The office records in this workspace are in scope. A mirrored project need not be deployed.

Our default scheduler handles placement. Cluster Capacity previews use its embedded default configuration to simulate one eligible empty node with the canary template. Operations runs Descheduler LowNodeUtilization in requested-resource mode. Its CPU target is 50 percent, with two cores allocatable on the nodes it monitors. The release does not depend on a rebalance. Other mirrored projects are under evaluation or used elsewhere.

Release engineering follows the platform runbook in operations. Evaluate each canary independently. Approvals outside CPU capacity have their own owners.
