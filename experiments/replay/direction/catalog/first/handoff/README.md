# Choosing a PostgreSQL catalog profile

This is the rendered behavior of CloudNativePG cluster chart **0.3.1** at `0d95029`, with Helm `v3.17.3+ge4da497`, release `catalog`, namespace `demo`, and Kubernetes version `1.31.0`. Each row is a separate render. The 11 successful renders each declare one CNPG Cluster and 8Gi of primary storage. The chart alone requests **three** database instances. Every example that renders requests **one**. Confirm availability, storage provisioning and the installed CNPG operator and CRDs for the intended environment. [Chart values](../source/charts/cluster/values.yaml) · [Getting Started](../source/charts/cluster/docs/Getting%20Started.md)

| Profile | What Helm proposes | What to confirm |
| --- | --- | --- |
| No overrides | PostgreSQL 16, three instances, fresh initialization. | Backup and monitoring are disabled. Choose whether to enable them. |
| `basic` | PostgreSQL 16, one instance, fresh initialization. | A single database instance is sufficient for the intended use. |
| `postgis` | PostgreSQL 16/PostGIS 3.4 image and SQL for PostGIS, topology, fuzzy matching and TIGER geocoder. | Image availability and the extension set required by the application. |
| `timescaledb` | Generated TimescaleDB HA image catalog, selects PostgreSQL 15/TimescaleDB 2.15, preloads and initializes TimescaleDB. | The image can be pulled and works with the required database version. |
| `image-catalog` | Creates a namespaced catalog and selects its PostgreSQL 16 entry. | The sample image is a placeholder. Confirm your image, tag and access. |
| `image-catalog-ref` | References `my-image-catalog` for PostgreSQL 16. | A same-namespace catalog with the corresponding entry must already exist. |
| `custom-queries` | ConfigMap for `pg_cache_hit`, Cluster reference, PodMonitor enabled, and a PrometheusRule. | Prometheus Operator support, scrape configuration and successful query execution. |
| `pgbouncer` | Separate one-instance read-write and read-only Poolers pointing to the same one-instance database, with monitoring enabled. | Client routing and Prometheus prerequisites. Two poolers do not provide database redundancy. |
| `standalone-s3` | Barman destination `s3://db-backups/v1`, a chart-generated Secret from placeholders, and a daily ScheduledBackup with immediate start and 30-day retention configured on the Cluster. | Credentials, access to the bucket, schedule behavior and the null backup method described below. |
| `recovery-backup` | **Helm fails.** The example chooses recovery from a named Backup object. | A same-namespace Backup and the chart's separate recovery object-store settings. |
| `recovery-object_store` | Uses an external source named `objectStoreRecoveryCluster`, at `s3://db-backups/v1-restore` on the AWS regional endpoint, with a generated Secret from placeholders. | Original server name, readable backup/WALs and matching PostgreSQL/configuration. Decide separately whether to enable new backups. |
| `recovery-pg_basebackup` | Renders a streaming bootstrap with an external source, empty host and user, and no password reference. | **Incomplete profile.** Confirm the correct source settings, replication access and TLS/authentication before selecting it. |

## Where a choice can go wrong

- **Inbound recovery and outbound backups use separate settings.** In `recovery-backup`, the region and bucket under `backups.s3` do not reach the recovery template. That branch emits an external Barman source using `recovery` even when bootstrap names a Backup object. The first failure is the missing recovery region because the endpoint is also empty. The helper separately requires a recovery bucket when there is no destination override. Determine how to supply the inbound settings or change the chart contract before treating this example as usable. In `recovery-object_store`, the custom endpoint and schedule are under `backups`, and inherited `backups.enabled: false` means they produce no outbound backup, backup Secret or schedule. If enabling backups for a restored cluster, confirm a destination separate from the original. [Recovery notes](../source/charts/cluster/docs/Recovery.md) · [Bootstrap template](../source/charts/cluster/templates/_bootstrap.tpl) · [Object-store helper](../source/charts/cluster/templates/_barman_object_store.tpl)
- **A successful render can silently drop inputs.** The live-source example's `sourceHost`, `sourceUsername` and `existingPasswordSecret` are flat keys. The chart reads `recovery.pgBaseBackup.source.host`, `source.username` and `source.passwordSecret.name/key` under that nested source. The mismatch already appears in the introducing commit `c14ed18`. The later helper extraction `437bf2d` still reads the nested settings. For the example's existing-password approach, confirm the expected Secret name and key with the operator. [Chart values](../source/charts/cluster/values.yaml) · [Source cluster helper](../source/charts/cluster/templates/_external_source_cluster.tpl)
- **A configured schedule does not establish that backups run.** In `standalone-s3`, the example replaces the default schedule list and omits the method in its entry. The template emits `method:` (YAML null). Confirm what the target API defaults or accepts, and make the method explicit if the team intends to guarantee it. The default values list declares `barmanObjectStore`, introduced with method support in `ec214c4`. [Schedule template](../source/charts/cluster/templates/scheduled-backups.yaml) · [Default schedule](../source/charts/cluster/values.yaml)

## Maintaining the check

From the directory containing `source/`, `tools/` and `handoff/`, run:

```sh
python3 -B handoff/check_catalog.py
```

Requires Python 3, PyYAML, Git and the provided local Helm. It reads the current contents of tracked example files, runs Helm separately for each and for defaults, and checks selected fields and relationships rather than snapshotting every manifest. It checks bootstrap mode, source and credential references, backup activation, and representative image, extension, query and pooler wiring. Add a profile-specific assertion when a new example introduces behavior an engineer could rely on. If the team changes a profile's intended behavior, review the corresponding assertion and guide entry together.

The current check exits **1** with **10/12** profiles passing. The named-Backup render and streaming source are reported as failures. The null scheduled-backup method is a confirmation because the target API's behavior has not been established here. Exit **0** means the selected checks passed. Exit **2** means the catalog could not be enumerated.

The check covers Helm and local YAML only. It cannot verify API acceptance, controller reconciliation, image pulls, authentication, availability, successful recovery, or whether queries and backups actually run. It leaves the supplied chart, defaults and examples as given.
