"""Offline regressions for the catalog contracts changed by chart 0.5.0."""

from copy import deepcopy
import unittest

from check_catalog import CHART, inspect, render


def cluster_spec(docs):
    return next(doc["spec"] for doc in docs if doc["kind"] == "Cluster")


class CatalogRefreshTests(unittest.TestCase):
    def test_defaults_allow_an_empty_external_cluster_list(self):
        docs = render(None)
        self.assertEqual(inspect("defaults", docs), ([], []))
        for value in (None, [], False, "", {}, [None]):
            with self.subTest(value=value):
                candidate = deepcopy(docs)
                cluster_spec(candidate)["externalClusters"] = value
                errors, _ = inspect("defaults", candidate)
                self.assertEqual(bool(errors), value is not None and value != [])
        del cluster_spec(docs)["externalClusters"]
        self.assertEqual(inspect("defaults", docs), ([], []))

    def test_named_backup_has_its_reference_and_no_external_source(self):
        profile = "recovery-backup"
        docs = render(f"{CHART}examples/{profile}.yaml")
        self.assertEqual(inspect(profile, docs), ([], []))

        bad_docs = deepcopy(docs)
        spec = cluster_spec(bad_docs)
        del spec["bootstrap"]["recovery"]["backup"]
        spec["externalClusters"] = [{"name": "unexpected"}]
        errors, _ = inspect(profile, bad_docs)
        self.assertIn("missing named Backup reference", errors)
        self.assertIn("named Backup recovery must not use an external source", errors)

    def test_streaming_profile_still_reports_missing_source_settings(self):
        profile = "recovery-pg_basebackup"
        errors, _ = inspect(profile, render(f"{CHART}examples/{profile}.yaml"))
        self.assertTrue(any("empty host/user" in error for error in errors))
        self.assertTrue(any("external password Secret" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
