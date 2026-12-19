"""Focused tests for the chart refresh's external source handling."""

import unittest

from check_catalog import inspect, render


class CatalogRefreshTests(unittest.TestCase):
    def test_defaults_accept_no_external_sources(self):
        docs = render(None)
        spec = next(doc["spec"] for doc in docs if doc["kind"] == "Cluster")
        for sources in (None, []):
            with self.subTest(sources=sources):
                spec["externalClusters"] = sources
                self.assertEqual(inspect("defaults", docs), ([], []))
        del spec["externalClusters"]
        self.assertEqual(inspect("defaults", docs), ([], []))
        spec["externalClusters"] = {}
        errors, _ = inspect("defaults", docs)
        self.assertIn("spec.externalClusters must be a list when populated", errors)

    def test_named_backup_has_reference_without_external_source(self):
        docs = render("charts/cluster/examples/recovery-backup.yaml")
        errors, _ = inspect("recovery-backup", docs)
        self.assertEqual(errors, [])
        spec = next(doc["spec"] for doc in docs if doc["kind"] == "Cluster")
        spec["externalClusters"] = [{"name": "unrelated"}]
        errors, _ = inspect("recovery-backup", docs)
        self.assertIn("named Backup recovery must not configure a separate external source", errors)

    def test_populated_sources_keep_their_checks(self):
        store = render("charts/cluster/examples/recovery-object_store.yaml")
        self.assertEqual(inspect("recovery-object_store", store)[0], [])

        streaming = render("charts/cluster/examples/recovery-pg_basebackup.yaml")
        errors, _ = inspect("recovery-pg_basebackup", streaming)
        self.assertTrue(any("empty host/user" in error for error in errors))
        self.assertTrue(any("password Secret name/key" in error for error in errors))
