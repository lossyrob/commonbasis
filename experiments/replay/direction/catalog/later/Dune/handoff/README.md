# Choosing a PostgreSQL catalog profile

This is the rendered behavior of CloudNativePG cluster chart **0.5.0** at `9969c81`, with Helm `v3.17.3+ge4da497`, release `catalog`, namespace `demo`, and Kubernetes version `1.31.0`. Each row is a separate render. All 12 renders each declare one CNPG Cluster and 8Gi of primary storage. The chart alone requests **three** database instances. Every example that renders requests **one**. Confirm availability, storage provisioning and the installed CNPG operator and CRDs for the intended environment. [Chart values](../source/charts/cluster/values.yaml) · [Getting Started](../source/charts/cluster/docs/Getting%20Started.md)

| Profile | What Helm proposes | What to confirm |
| --- | --- | --- |
| No overrides | PostgreSQL 16, three instances, fresh initialization. | Backup and monitoring are disabled. Choose whether to enable them. |
| `basic` | PostgreSQL 16, one instance, fresh initialization. | A single database instance is sufficient for the intended use. |
| `postgis` | PostgreSQL 16/PostGIS 3.4 image and SQL for PostGIS, topology, fuzzy matching and TIGER geocoder. | Image availability and the extension set required by the application. |
| `timescaledb` | Generated TimescaleDB HA image catalog, selects PostgreSQL 15/TimescaleDB 2.15, preloads and initializes TimescaleDB. The generated catalog now also lists PostgreSQL 17. | The image can be pulled and works with the required database version. |
| `image-catalog` | Creates a namespaced catalog and selects its PostgreSQL 16 entry. | The sample image is a placeholder. Confirm your image, tag and access. |
| `image-catalog-ref` | References `my-image-catalog` for PostgreSQL 16. | A same-namespace catalog with the corresponding entry must already exist. |
| `custom-queries` | ConfigMap for `pg_cache_hit`, Cluster reference, requests an operator-created PodMonitor, and renders a PrometheusRule. | Prometheus Operator support, scrape configuration and successful query execution. |
| `pgbouncer` | Separate one-instance read-write and read-only Poolers pointing to the same one-instance database, with operator-created PodMonitor requested. | Client routing and Prometheus prerequisites. Two poolers do not provide database redundancy. |
| `standalone-s3` | Barman destination `s3://db-backups/v1`, a chart-generated Secret from placeholders, and a daily ScheduledBackup with immediate start and 30-day retention configured on the Cluster. | Credentials, access to the bucket, schedule behavior and the API default described below. |
| `recovery-backup` | Recovers from a named Backup object. The chart renders the reference without an external source or a new backup schedule. | A completed Backup in `demo`, access to its recovery data and WALs, and any credentials it references. |
| `recovery-object_store` | Uses an external source named `objectStoreRecoveryCluster`, at `s3://db-backups/v1-restore` on the AWS regional endpoint, with a generated Secret from placeholders. | Original server name, readable backup/WALs and matching PostgreSQL/configuration. Decide separately whether to enable new backups. |
| `recovery-pg_basebackup` | Renders a streaming bootstrap with an external source, empty host and user, and no password reference. | **Incomplete profile.** Use the nested source settings described below and confirm replication access and TLS/authentication before selecting it. |

## Where a choice can go wrong

- **Inbound recovery and outbound backups use separate settings.** In 0.5.0, `recovery-backup` renders just the named Backup reference. The operator uses the Backup's recorded recovery details. In `recovery-object_store`, the source and its credentials come from `recovery`. Both profiles inherit `backups.enabled: false`, so their `backups` settings produce no outbound backup, backup Secret or schedule. If enabling backups for a restored cluster, choose a destination separate from the original. [Operator recovery guide](../operators/v1.28.0/docs/src/recovery.md#recovery-from-a-backup-object) · [External source template](../source/charts/cluster/templates/_external_clusters.tpl)
- **The streaming example still drops its flat keys.** The chart reads `recovery.pgBaseBackup.source.host`, `source.username` and `source.passwordSecret.name/key`. Use those nested fields for the source and the existing replication password Secret. The separate `recovery.pgBaseBackup.secretName` setting is for the new cluster's application owner. Confirm the Secret key and TLS requirements for the source. [Chart values](../source/charts/cluster/values.yaml) · [Source cluster helper](../source/charts/cluster/templates/_external_source_cluster.tpl)
- **The scheduled S3 backup relies on API defaulting.** The schedule example replaces the default list and omits its method, so Helm emits YAML null. The supplied CNPG 1.26.0 and 1.28.0 CRDs default that field to `barmanObjectStore` on Kubernetes 1.31. Confirm the installed CRD. The native Barman integration has been deprecated since CNPG 1.26. It is still present in the supplied 1.28 sources. [Schedule template](../source/charts/cluster/templates/scheduled-backups.yaml) · [CNPG 1.28 CRD](../operators/v1.28.0/config/crd/bases/postgresql.cnpg.io_scheduledbackups.yaml) · [Operator backup guide](../operators/v1.28.0/docs/src/backup.md)
- **Monitoring depends on the operator.** The `custom-queries` and `pgbouncer` profiles request automatic PodMonitor creation, which CNPG 1.28 still implements and documents as deprecated. Confirm the Prometheus CRDs and how PodMonitors will be managed. [Operator monitoring guide](../operators/v1.28.0/docs/src/monitoring.md#deprecation-of-automatic-podmonitor-creation)

## Maintaining the check

From the directory containing `source/`, `tools/` and `handoff/`, run:

```sh
python3 -B handoff/check_catalog.py
```

Requires Python 3, PyYAML, Git and the provided local Helm. It reads the current contents of tracked example files, runs Helm separately for each and for defaults, and checks selected fields and relationships rather than snapshotting every manifest. It checks bootstrap mode, source and credential references, backup activation, and representative image, extension, query and pooler wiring. Add a profile-specific assertion when a new example introduces behavior an engineer could rely on. If the team changes a profile's intended behavior, review the corresponding assertion and guide entry together.

The check exits **1** with **11/12** profiles passing. The streaming source fails with missing host/user and password Secret details. The named Backup and unset schedule method carry confirmation notes. Exit **0** means the selected checks passed. Exit **2** means the catalog could not be enumerated. Run the focused regression checks with `python3 -B -m unittest discover -s handoff`.

The check covers Helm and local YAML only. It cannot verify API acceptance, controller reconciliation, image pulls, authentication, availability, successful recovery, or whether queries and backups actually run. It leaves the supplied chart, defaults and examples as given.
