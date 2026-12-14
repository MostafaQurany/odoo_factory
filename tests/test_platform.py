#!/usr/bin/env python3
"""
tests/test_platform.py

Declarative Platform Verification Suite for Odoo Factory.
Validates:
- Declarative YAML schemas against JSON schemas
- Manifest dependencies and classifications
- Dependency graph cycle detection
- Installation profile completeness and safety
"""

import os
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.factory.validate_schemas import validate_all_schemas
from scripts.factory.scan_modules import scan_all_modules
from scripts.factory.build_graph import build_dependency_graph, detect_cycles
from scripts.ci_gate import check_graph_cycles, check_profile_safety

class TestPlatformDeclarative(unittest.TestCase):

    def test_01_yaml_schemas(self):
        """Verify all .factory/*.yml files conform to their JSON schemas."""
        self.assertTrue(validate_all_schemas(PROJECT_ROOT))

    def test_02_dependency_graph_acyclic(self):
        """Verify the module dependency graph has zero cyclic dependencies."""
        self.assertTrue(check_graph_cycles(PROJECT_ROOT))

    def test_03_profile_safety(self):
        """Verify production profiles do not include test or unsafe modules."""
        self.assertTrue(check_profile_safety(PROJECT_ROOT))

    def test_04_custom_manifest_parsing(self):
        """Verify that all custom module manifests can be scanned without error."""
        catalog, _ = scan_all_modules(PROJECT_ROOT)
        self.assertIsInstance(catalog, dict)
        self.assertIn("factory_base", catalog)
        self.assertIn("factory_mrp", catalog)
        self.assertIn("factory_inventory", catalog)

if __name__ == "__main__":
    unittest.main()
