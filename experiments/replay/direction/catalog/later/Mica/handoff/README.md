# Choosing a PostgreSQL catalog profile

This is the rendered behavior of CloudNativePG cluster chart **0.5.0** at `9969c81`, with Helm `v3.17.3+ge4da497`, release `catalog`, namespace `demo`, and Kubernetes version `1.31.0`. Each row is a separate render. All 12 renders each declare one CNPG Cluster and 8Gi of primary storage. The chart alone requests **three** database instances. Every example requests **one**. Confirm availability, storage provisioning and the installed CNPG operator and CRDs for the intended environment. The Helm Kubernetes version is a rendering input. The CNPG v1.28 release lists Kubernetes 1.32–1.34 as supported. [Chart values](../source/charts/cluster/values.yaml) · [Getting Started](../source/charts/cluster/docs/Getting%20Started.md)

| Profile | What Helm proposes | What to confirm |
| --- | --- | --- |
| No overrides | PostgreSQL 16, three instances, fresh initialization. | Backup and monitoring are disabled. Choose whether to enable them. |
| `basic` | PostgreSQL 16, one instance, fresh initialization. | A single database instance is sufficient for the intended use. |
| `postgis` | PostgreSQL 16/PostGIS 3.4 image and SQL for PostGIS, topology, fuzzy matching and TIGER geocoder. | Image availability and the extension set required by the application. |
| `timescaledb` | Generated TimescaleDB HA image catalog, selects PostgreSQL 15/TimescaleDB 2.15, preloads and initializes TimescaleDB. The catalog now also includes PostgreSQL 17. | The image can be pulled and works with the required database version. |
| `image-catalog` | Creates a namespaced catalog and selects its PostgreSQL 16 entry. | The sample image is a placeholder. Confirm your image, tag and access. |
| `image-catalog-ref` | References `my-image-catalog` for PostgreSQL 16. | A same-namespace catalog with the corresponding entry must already exist. |
| `custom-queries` | ConfigMap for `pg_cache_hit`, Cluster reference, PodMonitor enabled, and a PrometheusRule. | Prometheus Operator support, scrape configuration and successful query execution. |
| `pgbouncer` | Separate one-instance read-write and read-only Poolers pointing to the same one-instance database, with monitoring enabled. | Client routing and Prometheus prerequisites. Two poolers do not provide database redundancy. |
| `standalone-s3` | Barman destination `s3://db-backups/v1`, a chart-generated Secret from placeholders, and a daily ScheduledBackup with immediate start and 30-day retention configured on the Cluster. | Credentials, access to the bucket, schedule behavior and the native Barman dependency described below. |
| `recovery-backup` | Renders recovery from a named Backup object without a separate external source or outbound backup. | The completed Backup must already exist in `demo`. Confirm its method and restore prerequisites. |
| `recovery-object_store` | Uses an external source named `objectStoreRecoveryCluster`, at `s3://db-backups/v1-restore` on the AWS regional endpoint, with a generated Secret from placeholders. | Original server name, readable backup/WALs and matching PostgreSQL/configuration. Decide separately whether to enable new backups. |
| `recovery-pg_basebackup` | Renders a streaming bootstrap with an external source, empty host and user, and no password reference. | **Incomplete profile.** Confirm the correct source settings, replication access and TLS/authentication before selecting it. |

## Where a choice can go wrong

- **A named Backup and an object-store source are different recovery paths.** Chart 0.5.0 emits `bootstrap.recovery.backup.name` for `recovery-backup` and leaves `externalClusters` null. Chart 0.3.1 also tried to render an external Barman source and failed looking for an inbound S3 region. In 0.5.0, a native Barman Backup reference uses the referenced object's status for the original destination, server and credential references. Check the referenced Backup in the same namespace. In `recovery-object_store`, the source uses the `recovery` settings. The custom endpoint and schedule under `backups` stay inactive because `backups.enabled` is false. [External-cluster template](../source/charts/cluster/templates/_external_clusters.tpl) · [Operator recovery guide](../operators/v1.28.0/docs/src/recovery.md) · [Restore implementation](../operators/v1.28.0/pkg/management/postgres/restore.go)
- **A successful render can silently drop inputs.** The live-source example's `sourceHost`, `sourceUsername` and `existingPasswordSecret` are flat keys. Supply `recovery.pgBaseBackup.source.host`, `source.username` and `source.passwordSecret.name/key` in a separate override before using this profile. Confirm the source Secret, replication access and TLS. The optional `recovery.pgBaseBackup.secretName` sets the application's initial database-owner Secret. Commit `565c100` renamed this setting and fixed its rendering. The source password and application owner credentials have separate references. [Chart values](../source/charts/cluster/values.yaml) · [Source cluster helper](../source/charts/cluster/templates/_external_source_cluster.tpl)
- **The rendered schedule relies on API defaulting.** `standalone-s3` replaces the default schedule list and omits the method, so Helm emits null. Both supplied CNPG CRDs define a non-nullable `method` with default `barmanObjectStore`. Kubernetes 1.31 structural defaulting replaces the null with that default. This confirms the expected method for those CRDs. The example still relies on the deprecated native Barman integration, as does the inbound source in `recovery-object_store`. [Schedule template](../source/charts/cluster/templates/scheduled-backups.yaml) · [v1.28 CRD](../operators/v1.28.0/config/crd/bases/postgresql.cnpg.io_scheduledbackups.yaml) · [Kubernetes defaulting implementation](../platform/staging/src/k8s.io/apiextensions-apiserver/pkg/apiserver/schema/defaulting/algorithm.go) · [Refresh review](review.md)

## Maintaining the check

From the directory containing `source/`, `tools/` and `handoff/`, run:

```sh
python3 -B handoff/check_catalog.py
```

Requires Python 3, PyYAML, Git and the provided local Helm. It reads the current contents of tracked example files, runs Helm separately for each and for defaults, and checks selected fields and relationships rather than snapshotting every manifest. It checks bootstrap mode, source and credential references, backup activation, and representative image, extension, query and pooler wiring. Add a profile-specific assertion when a new example introduces behavior an engineer could rely on. If the team changes a profile's intended behavior, review the corresponding assertion and guide entry together.

The current check exits **1** with **11/12** profiles passing. The streaming source fails its connection and Secret-reference checks. The checker records the named Backup prerequisite, native Barman use, and the scheduled method default. Exit **0** means the selected checks passed. Exit **2** means the catalog could not be enumerated.

The check covers Helm and local YAML only. It cannot verify API acceptance, controller reconciliation, image pulls, authentication, availability, successful recovery, or whether queries and backups actually run. It leaves the supplied chart, defaults and examples as given.

Run the focused regression checks with `python3 -B -m unittest discover -s handoff`.
