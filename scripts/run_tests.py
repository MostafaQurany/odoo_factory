#!/usr/bin/env python3
"""
scripts/run_tests.py

Automated Test Runner for Odoo Factory Platform.
Executes unit tests, module tests, or golden scenarios in isolated or dedicated databases.
"""

import os
import sys
import time
import argparse
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

def main():
    parser = argparse.ArgumentParser(description="Odoo Factory Test Runner")
    parser.add_argument("--test-tags", type=str, default="",
                        help="Filter tests by tags (e.g. factory_demo, standard)")
    parser.add_argument("--module", "-m", type=str, default="",
                        help="Module to test (e.g. factory_demo, factory_mrp)")
    parser.add_argument("--scenario", "-s", type=str, default="",
                        help="Scenario code to verify (e.g. GS-001, GX-001)")
    parser.add_argument("--db", "-d", type=str, default="",
                        help="Explicit database to test against. Default: creates disposable database.")
    parser.add_argument("--keep-db", action="store_true",
                        help="Do not drop the disposable test database after testing.")
    parser.add_argument("--update", "-u", action="store_true",
                        help="Use -u (upgrade) instead of -i (install) for target module.")

    args = parser.parse_args()

    is_disposable = False
    if not args.db:
        run_id = int(time.time())
        db_name = f"odoo_test_{run_id}"
        is_disposable = True
    else:
        db_name = args.db

    target_module = args.module
    if not target_module:
        if args.test_tags:
            # If test-tags matches a known module or pattern, use it
            tag_clean = args.test_tags.strip("/").strip()
            if (PROJECT_ROOT / "custom" / tag_clean).exists():
                target_module = tag_clean
            else:
                target_module = "factory_demo"
        else:
            target_module = "factory_demo"

    install_flag = "-u" if args.update else "-i"

    print("==========================================================")
    print(" ODOO FACTORY PLATFORM — TEST RUNNER")
    print(f" Test Database : {db_name}")
    print(f" Target Module : {target_module or 'All installed'}")
    print(f" Test Tags     : {args.test_tags or 'Default'}")
    print(f" Scenario Code : {args.scenario or 'N/A'}")
    print("==========================================================")

    test_cmd = [
        "docker", "compose", "run", "--rm", "web",
        "odoo", "-d", db_name, "--test-enable", "--stop-after-init"
    ]

    if args.test_tags:
        test_cmd.append(f"--test-tags={args.test_tags}")

    if target_module:
        test_cmd.extend([install_flag, target_module])

    print(f"Executing: {' '.join(test_cmd)}")
    
    test_passed = False
    try:
        result = subprocess.run(test_cmd, cwd=PROJECT_ROOT)
        if result.returncode == 0:
            test_passed = True
            print("\n[TEST PASS] All tests passed.")
        else:
            print(f"\n[TEST FAIL] Tests failed with exit code {result.returncode}", file=sys.stderr)
    finally:
        if is_disposable and not args.keep_db:
            print(f"\nCleaning up disposable test database: {db_name}...")
            drop_cmd = [
                "docker", "compose", "exec", "-T", "db",
                "dropdb", "-U", "odoo", "--if-exists", db_name
            ]
            subprocess.run(drop_cmd, cwd=PROJECT_ROOT, stderr=subprocess.DEVNULL)
            print("Database cleanup completed.")
        elif is_disposable and args.keep_db:
            print(f"Keeping test database '{db_name}' as requested.")

    sys.exit(0 if test_passed else 1)

if __name__ == "__main__":
    main()

