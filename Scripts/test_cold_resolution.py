#!/usr/bin/env python3
"""Focused checks for cold dependency identity and drift admission."""
import copy
import hashlib
import json
from pathlib import Path
import unittest

from Scripts.audit_cold_resolution import compare

ROOT = Path(__file__).resolve().parents[1]


class ColdResolutionTests(unittest.TestCase):
    def setUp(self):
        self.baseline = json.loads((ROOT / "Package.resolved").read_text())
        self.record = json.loads((ROOT / "Documentation/References/ACTIVE_UPSTREAM_LOCK.json").read_text())
        self.manifest_hash = hashlib.sha256((ROOT / "Package.swift").read_bytes()).hexdigest()
        self.generated = copy.deepcopy(self.baseline)

    def check(self):
        return compare(self.baseline, self.generated, self.record, self.manifest_hash)

    def test_unchanged_graph(self):
        self.assertEqual(self.check()["changes"], [])

    def test_transitive_drift_is_recorded(self):
        pin = next(p for p in self.generated["pins"] if p["identity"] == "swift-log")
        pin["state"]["revision"] = "0" * 40
        self.assertEqual([x["identity"] for x in self.check()["changes"]], ["swift-log"])

    def test_direct_pin_drift_is_rejected(self):
        pin = next(p for p in self.generated["pins"] if p["identity"] == "vapor")
        pin["state"]["revision"] = "0" * 40
        with self.assertRaises(ValueError):
            self.check()

    def test_direct_location_drift_is_rejected(self):
        pin = next(p for p in self.generated["pins"] if p["identity"] == "vapor")
        pin["location"] = "https://example.invalid/vapor.git"
        with self.assertRaises(ValueError):
            self.check()

    def test_direct_release_version_drift_is_rejected(self):
        pin = next(p for p in self.generated["pins"] if p["identity"] == "swift-liquid")
        pin["state"]["version"] = "99.0.0"
        with self.assertRaises(ValueError):
            self.check()

    def test_duplicate_identity_is_rejected(self):
        self.generated["pins"].append(copy.deepcopy(self.generated["pins"][0]))
        with self.assertRaises(ValueError):
            self.check()

    def test_wrong_manifest_origin_is_rejected(self):
        self.generated["originHash"] = "0" * 64
        with self.assertRaises(ValueError):
            self.check()


if __name__ == "__main__":
    unittest.main()
