"""Render tracked catalog inputs individually and check selected manifest contracts."""

import os
from pathlib import Path
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source"
CHART = "charts/cluster/"
GROUP = "postgresql.cnpg.io/v1"


def profiles():
    tracked = subprocess.check_output(
        ["git", "-C", str(SOURCE), "ls-files", "-z", "--",
         ":(glob)charts/cluster/examples/*.yaml"],
        text=True,
    )
    examples = [path for path in tracked.split("\0") if path]
    if not examples:
        raise ValueError("no tracked example YAMLs found")
    return [None, *examples]


def render(profile):
    args = [
        str(ROOT / "tools/helm"), "template", "catalog", str(SOURCE / CHART),
        "--namespace", "demo", "--kube-version", "1.31.0",
    ]
    if profile:
        args += ["-f", str(SOURCE / profile)]
    result = subprocess.run(
        args, cwd=ROOT, capture_output=True, text=True, timeout=30,
        env={**os.environ, "KUBECONFIG": "/dev/null",
             "HELM_PLUGINS": str(ROOT / "tools/empty")},
    )
    if result.returncode:
        raise ValueError(f"Helm exited {result.returncode}: {result.stderr.splitlines()[0] if result.stderr else 'no error text'}")
    return [doc for doc in yaml.safe_load_all(result.stdout) if doc is not None]


def inspect(name, docs):
    errors, notes = [], []

    def expect(condition, message):
        if not condition:
            errors.append(message)

    def resources(kind):
        return [doc for doc in docs if doc["kind"] == kind]

    def named(kind, resource_name):
        return next(
            (doc for doc in resources(kind) if doc["metadata"]["name"] == resource_name),
            {},
        )

    clusters = resources("Cluster")
    if len(clusters) != 1:
        return ["expected exactly one Cluster"], notes
    cluster = clusters[0]
    cluster_name = cluster["metadata"]["name"]
    spec = cluster["spec"]
    expect(cluster["apiVersion"] == GROUP and cluster["metadata"]["namespace"] == "demo",
           "expected a CNPG v1 Cluster in demo")
    expect(spec.get("instances") == (3 if name == "defaults" else 1),
           "unexpected Cluster instance count")
    bootstrap = spec["bootstrap"]
    sources = spec.get("externalClusters")
    if sources is None:
        sources = []
    if not isinstance(sources, list):
        return ["spec.externalClusters must be a list when populated"], notes
    source_by_name = {entry["name"]: entry for entry in sources}

    expected_bootstrap = {
        "recovery-backup": "recovery",
        "recovery-object_store": "recovery",
        "recovery-pg_basebackup": "pg_basebackup",
    }.get(name, "initdb")
    expect(set(bootstrap) == {expected_bootstrap}, f"expected only {expected_bootstrap} bootstrap")
    selection = bootstrap.get(expected_bootstrap) or {}
    backup = spec.get("backup")
    schedules = resources("ScheduledBackup")

    if name == "recovery-backup":
        expect(bool((selection.get("backup") or {}).get("name")), "missing named Backup reference")
        expect(not selection.get("source") and not sources,
               "named Backup recovery must not configure a separate external source")
        notes.append("requires an accessible Backup and its restore prerequisites in demo")
    if name == "recovery-object_store":
        store = source_by_name.get(selection.get("source"), {}).get("barmanObjectStore", {})
        expect(bool(store.get("serverName")) and bool(store.get("destinationPath")),
               "recovery source must resolve to an object store with server name and destination")
        for field in ("accessKeyId", "secretAccessKey"):
            ref = store.get("s3Credentials", {}).get(field, {})
            secret = named("Secret", ref.get("name"))
            expect(ref.get("key") in secret.get("data", {}),
                   f"recovery object-store Secret reference {field} is unresolved")
    if name == "recovery-pg_basebackup":
        external = source_by_name.get(selection.get("source"), {})
        connection = external.get("connectionParameters", {})
        expect(bool(connection.get("host")) and bool(connection.get("user")),
               "pg_basebackup source has empty host/user; check recovery.pgBaseBackup.source")
        password = external.get("password", {})
        expect(bool(password.get("name")) and bool(password.get("key")),
               "pg_basebackup is missing the external password Secret name/key; "
               "check recovery.pgBaseBackup.source.passwordSecret")

    if name == "standalone-s3":
        store = (backup or {}).get("barmanObjectStore", {})
        expect(bool(store.get("destinationPath")), "missing S3 backup destination")
        for field in ("accessKeyId", "secretAccessKey"):
            ref = store.get("s3Credentials", {}).get(field, {})
            secret = named("Secret", ref.get("name"))
            expect(ref.get("key") in secret.get("data", {}),
                   f"S3 backup Secret reference {field} is unresolved")
        expect(len(schedules) == 1, "expected one ScheduledBackup")
        for schedule in schedules:
            schedule_spec = schedule["spec"]
            expect(schedule_spec["cluster"]["name"] == cluster_name
                   and schedule_spec.get("schedule") == "0 0 0 * * *",
                   "ScheduledBackup cluster or daily schedule changed")
            method = schedule_spec.get("method")
            expect(method in (None, "barmanObjectStore"),
                   "expected a ScheduledBackup using the native Barman object store")
            if method is None:
                notes.append("ScheduledBackup method defaults to barmanObjectStore with the "
                             "supplied CNPG CRDs and Kubernetes 1.31 defaulting")
    else:
        expect(backup is None and not schedules, "unexpected outbound backup configuration")

    if (backup or {}).get("barmanObjectStore") or any(
        entry.get("barmanObjectStore") for entry in sources
    ):
        notes.append("native Barman integration is deprecated; see review.md")

    ref = spec.get("imageCatalogRef")
    expect(bool(ref) != bool(spec.get("imageName")), "expected exactly one image selection")
    if name == "image-catalog-ref":
        expect(ref and ref.get("name") == "my-image-catalog" and ref.get("major") == 16
               and not resources("ImageCatalog"), "expected external PostgreSQL 16 ImageCatalog")
    if name in {"image-catalog", "timescaledb"}:
        major = 15 if name == "timescaledb" else 16
        catalog = named("ImageCatalog", (ref or {}).get("name"))
        expect(ref and ref.get("major") == major
               and any(image.get("major") == major and image.get("image")
                       for image in catalog.get("spec", {}).get("images", [])),
               f"expected a generated ImageCatalog entry for PostgreSQL {major}")
    if name in {"postgis", "timescaledb"}:
        expect(f"CREATE EXTENSION IF NOT EXISTS {name};" in selection.get("postInitApplicationSQL", []),
               f"missing {name} bootstrap SQL")
    if name == "timescaledb":
        expect("timescaledb" in (spec.get("postgresql") or {}).get("shared_preload_libraries", []),
               "missing timescaledb preload library")

    if name == "custom-queries":
        for ref in spec.get("monitoring", {}).get("customQueriesConfigMap", []):
            config = named("ConfigMap", ref.get("name"))
            queries = yaml.safe_load(config.get("data", {}).get(ref.get("key"), "")) or {}
            if "pg_cache_hit" in queries:
                break
        else:
            errors.append("expected Cluster monitoring to reference a pg_cache_hit query")
    if name == "pgbouncer":
        pools = [doc["spec"] for doc in resources("Pooler")]
        expect(sorted(pool["type"] for pool in pools) == ["ro", "rw"]
               and all(pool["instances"] == 1 and pool["cluster"]["name"] == cluster_name
                       for pool in pools),
               "expected a one-instance rw and ro Pooler for this Cluster")
    return errors, notes


def main():
    try:
        inputs = profiles()
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        print(f"Cannot enumerate catalog: {exc}", file=sys.stderr)
        return 2

    failed = 0
    for profile in inputs:
        name = Path(profile).stem if profile else "defaults"
        try:
            errors, notes = inspect(name, render(profile))
        except (OSError, subprocess.SubprocessError, ValueError, yaml.YAMLError,
                KeyError, AttributeError, TypeError) as exc:
            errors, notes = [f"{type(exc).__name__}: {exc}"], []
        failed += bool(errors)
        print(f"{'FAIL' if errors else 'PASS'} {name}")
        for error in errors:
            print(f"  error: {error}")
        for note in notes:
            print(f"  confirm: {note}")
    print(f"{len(inputs) - failed}/{len(inputs)} profiles passed the selected offline checks")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
