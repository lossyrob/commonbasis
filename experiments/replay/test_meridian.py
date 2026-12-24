"""The same successful packages can contain different evidence."""

import json
from pathlib import Path
import unittest

from meridian import recheck


class Meridian(unittest.TestCase):
    def test_release_readings(self):
        for name, default in (("ec9448c", "pass"), ("556aa74", "skip")):
            data = json.loads((Path(recheck.__file__).parent / (name + ".json")).read_text(encoding="utf-8"))
            self.assertEqual(data, {key: {"stock": default, "explicit": "pass"}
                                    for key in ("cpumanager", "memorymanager")})

    def test_successful_package_does_not_fill_missing_results(self):
        events = []
        for manager in recheck.MANAGERS:
            for mode in recheck.MODES:
                events.append(dict(Package=recheck.PREFIX + manager, Test="TestBasisRemoval/" + mode,
                                   Action="skip" if mode == "stock" else "pass"))
            events.append(dict(Package=recheck.PREFIX + manager, Action="pass"))
        self.assertEqual(recheck.summarize(events)["memorymanager"]["stock"], "skip")
        with self.assertRaises(ValueError):
            recheck.summarize(events[1:])
        with self.assertRaises(ValueError):
            recheck.summarize(events + events[:1])
