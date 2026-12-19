"""Focused checks for recovery contracts against the shipped examples."""

import unittest

from check_catalog import inspect, render


class CatalogRecoveryTests(unittest.TestCase):
    def test_named_backup_accepts_empty_external_clusters(self):
        docs = render("charts/cluster/examples/recovery-backup.yaml")
        cluster = next(doc for doc in docs if doc["kind"] == "Cluster")
        spec = cluster["spec"]

        for empty in (None, []):
            with self.subTest(external_clusters=empty):
                spec["externalClusters"] = empty
                errors, _ = inspect("recovery-backup", docs)
                self.assertEqual([], errors)

        del spec["externalClusters"]
        errors, _ = inspect("recovery-backup", docs)
        self.assertEqual([], errors)

    def test_named_backup_rejects_an_external_source(self):
        docs = render("charts/cluster/examples/recovery-backup.yaml")
        cluster = next(doc for doc in docs if doc["kind"] == "Cluster")
        cluster["spec"]["externalClusters"] = [{"name": "unrelated"}]

        errors, _ = inspect("recovery-backup", docs)
        self.assertIn("named Backup recovery should not configure an external source", errors)

    def test_object_store_recovery_requires_its_named_source(self):
        docs = render("charts/cluster/examples/recovery-object_store.yaml")
        errors, _ = inspect("recovery-object_store", docs)
        self.assertEqual([], errors)

        cluster = next(doc for doc in docs if doc["kind"] == "Cluster")
        cluster["spec"]["externalClusters"] = None
        errors, _ = inspect("recovery-object_store", docs)
        self.assertIn(
            "recovery source must resolve to an object store with server name and destination",
            errors,
        )
