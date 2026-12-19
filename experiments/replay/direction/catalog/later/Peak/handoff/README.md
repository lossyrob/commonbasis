# Choosing a PostgreSQL catalog profile

This is the rendered behavior of CloudNativePG cluster chart **0.5.0** at `9969c81`, with Helm `v3.17.3+ge4da497`, release `catalog`, namespace `demo`, and Kubernetes version `1.31.0`. Each row is a separate render. All 12 inputs render and each declares one CNPG Cluster and 8Gi of primary storage. The chart alone requests **three** database instances. Every example requests **one**. Confirm availability, storage provisioning and the installed CNPG operator and CRDs for the intended environment. [Chart values](../source/charts/cluster/values.yaml) · [Getting Started](../source/charts/cluster/docs/Getting%20Started.md)

| Profile | What Helm proposes | What to confirm |
| --- | --- | --- |
| No overrides | PostgreSQL 16, three instances, fresh initialization. | Backup and monitoring are disabled. Choose whether to enable them. |
| `basic` | PostgreSQL 16, one instance, fresh initialization. | A single database instance is sufficient for the intended use. |
| `postgis` | PostgreSQL 16/PostGIS 3.4 image and SQL for PostGIS, topology, fuzzy matching and TIGER geocoder. | Image availability and the extension set required by the application. |
| `timescaledb` | Generated TimescaleDB HA image catalog now also lists PostgreSQL 17. The example still selects PostgreSQL 15/TimescaleDB 2.15, preloads and initializes TimescaleDB. | The image can be pulled and works with the required database version. |
| `image-catalog` | Creates a namespaced catalog and selects its PostgreSQL 16 entry. | The sample image is a placeholder. Confirm your image, tag and access. |
| `image-catalog-ref` | References `my-image-catalog` for PostgreSQL 16. | A same-namespace catalog with the corresponding entry must already exist. |
| `custom-queries` | ConfigMap for `pg_cache_hit`, Cluster reference, PodMonitor enabled, and a PrometheusRule. | Prometheus Operator support, scrape configuration and successful query execution. |
| `pgbouncer` | Separate one-instance read-write and read-only Poolers pointing to the same one-instance database, with monitoring enabled. | Client routing and Prometheus prerequisites. Two poolers do not provide database redundancy. |
| `standalone-s3` | Barman destination `s3://db-backups/v1`, a chart-generated Secret from placeholders, and a daily ScheduledBackup with immediate start and 30-day retention configured on the Cluster. | Credentials, access to the bucket, schedule behavior and the native Barman migration described below. |
| `recovery-backup` | Bootstraps from a named Backup object without an external source or new outbound backups. | A completed same-namespace Backup with usable restore metadata, credentials and WALs. |
| `recovery-object_store` | Uses an external source named `objectStoreRecoveryCluster`, at `s3://db-backups/v1-restore` on the AWS regional endpoint, with a generated Secret from placeholders. | Original server name, readable backup/WALs and matching PostgreSQL/configuration. Decide separately whether to enable new backups. Treat native Barman as a legacy integration. |
| `recovery-pg_basebackup` | Renders a streaming bootstrap with an external source, empty host and user, and no password reference. | **Incomplete profile.** Confirm the correct source settings, replication access and TLS/authentication before selecting it. |

## Where a choice can go wrong

- **Named Backup recovery now renders in 0.5.0.** In 0.3.1 the named-Backup branch also tried to build an external Barman source from `recovery`, so Helm stopped at the missing S3 region. Commit `f75c614` limits that source to object-store recovery, and `c1ec78e` retains the distinction in the new external-cluster helper. The named Backup supplies restore configuration through its status. The values under `backups` configure separate outbound backups, disabled in both recovery examples. In `recovery-object_store`, the inbound regional endpoint comes from `recovery`. The custom endpoint and schedule under `backups` are inactive. [Recovery notes](../source/charts/cluster/docs/Recovery.md) · [External-cluster template](../source/charts/cluster/templates/_external_clusters.tpl) · [Operator restore logic](../operators/v1.28.0/pkg/management/postgres/restore.go)
- **Streaming recovery still needs corrected example values.** The example sets flat `sourceHost`, `sourceUsername` and `existingPasswordSecret` keys. The chart reads `recovery.pgBaseBackup.source.host`, `source.username` and `source.passwordSecret.name/key`. In 0.5.0, `recovery.pgBaseBackup.secretName` refers to the optional application-owner Secret, a separate credential from the source password. Keep this input flagged until the example uses the nested source settings. [Chart values](../source/charts/cluster/values.yaml) · [Source cluster helper](../source/charts/cluster/templates/_external_source_cluster.tpl)
- **The S3 schedule relies on API defaulting.** The example replaces the default schedule list and omits `method`, so Helm prints a YAML null. The supplied CNPG 1.26.0 and 1.28.0 CRDs declare a non-nullable string with default `barmanObjectStore`. Kubernetes 1.31 structural defaulting replaces that null with the default. This settles the source-level question for those versions. Confirm the installed CRD before relying on the default in another environment. [Schedule template](../source/charts/cluster/templates/scheduled-backups.yaml) · [CNPG 1.26.0 CRD](../operators/v1.26.0/config/crd/bases/postgresql.cnpg.io_scheduledbackups.yaml) · [CNPG 1.28.0 CRD](../operators/v1.28.0/config/crd/bases/postgresql.cnpg.io_scheduledbackups.yaml) · [Kubernetes defaulting](../platform/staging/src/k8s.io/apiextensions-apiserver/pkg/apiserver/schema/defaulting/algorithm.go)
- **Native Barman profiles describe a legacy integration.** `standalone-s3` uses `spec.backup.barmanObjectStore`, and `recovery-object_store` uses `spec.externalClusters[].barmanObjectStore`. CNPG 1.28.0 still carries both fields and its webhook warns that native support is planned for removal in 1.29.0. The earlier 1.26.0 warning named 1.28.0. Plan a Barman Cloud Plugin follow-up for durable backup and recovery guidance, including checking how existing native backups can be recovered. [CNPG 1.28.0 operator warnings](../operators/v1.28.0/internal/webhook/v1/cluster_webhook.go) · [Native Barman reference](../operators/v1.28.0/docs/src/appendixes/backup_barmanobjectstore.md)

## Maintaining the check

From the directory containing `source/`, `tools/` and `handoff/`, run:

```sh
python3 -B handoff/check_catalog.py
```

Requires Python 3, PyYAML, Git and the provided local Helm. It reads the current contents of tracked example files, runs Helm separately for each and for defaults, and checks selected fields and relationships rather than snapshotting every manifest. It checks bootstrap mode, source and credential references, backup activation, and representative image, extension, query and pooler wiring. Add a profile-specific assertion when a new example introduces behavior an engineer could rely on. If the team changes a profile's intended behavior, review the corresponding assertion and guide entry together.

The current check exits **1** with **11/12** profiles passing. Streaming recovery still fails its source checks. Standalone S3 passes with a note about the raw YAML relying on a CRD default. Exit **0** means the selected checks passed. Exit **2** means the catalog could not be enumerated.

Run `python3 -B -m unittest discover -s handoff` to check the empty external-cluster handling, named-Backup wiring and persistent streaming failure.

The check covers Helm and local YAML only. It cannot verify API acceptance, controller reconciliation, image pulls, authentication, availability, successful recovery, or whether queries and backups actually run. It leaves the supplied chart, defaults and examples as given.
