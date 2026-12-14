#!/usr/bin/env python3
"""
scripts/factory/bootstrap_db.py

Idempotent Bootstrap & Profile Installer for Odoo Factory Platform.
Runs headless Odoo container to initialize database and install or upgrade specified profiles/modules.
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

PROFILE_MAP = {
    "core": "factory_profile_core",
    "operations": "factory_profile_operations",
    "advanced": "factory_profile_advanced",
    "full": "factory_profile_full",
    "legacy": "odoo_factory_all",
}

def get_default_db() -> str:
    env_file = PROJECT_ROOT / ".env"
    if env_file.exists():
        with open(env_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("ODOO_DB="):
                    val = line.split("=", 1)[1].strip()
                    if val:
                        return val
    return "odoo"

def main():
    parser = argparse.ArgumentParser(description="Odoo Factory Platform Bootstrap & Profile Installer")
    parser.add_argument("--profile", "-p", type=str, default="core",
                        help="Factory profile to install (core, operations, advanced, full, legacy). Default: core")
    parser.add_argument("--db", "-d", type=str, default="",
                        help="Target database name. Defaults to ODOO_DB from .env or 'odoo'")
    parser.add_argument("--demo", action="store_true",
                        help="Include factory demo data (installs factory_demo)")
    parser.add_argument("--modules", "-m", type=str, default="",
                        help="Explicit comma-separated list of modules to install/upgrade")
    parser.add_argument("--update", "-u", action="store_true",
                        help="Run upgrade (-u) instead of install (-i)")

    args = parser.parse_args()

    db_name = args.db if args.db else get_default_db()

    target_modules = []
    if args.modules:
        target_modules.extend([m.strip() for m in args.modules.split(",") if m.strip()])
    else:
        profile_key = args.profile.lower()
        if profile_key not in PROFILE_MAP:
            print(f"[-] Error: Unknown profile '{args.profile}'. Valid profiles: {', '.join(PROFILE_MAP.keys())}", file=sys.stderr)
            sys.exit(1)
        target_modules.append(PROFILE_MAP[profile_key])

    if args.demo and "factory_demo" not in target_modules:
        target_modules.append("factory_demo")

    module_arg = ",".join(target_modules)
    flag = "-u" if args.update else "-i"

    print("==========================================================")
    print(" ODOO FACTORY PLATFORM — BOOTSTRAP RUNNER")
    print(f" Database : {db_name}")
    print(f" Action   : {'Upgrade (-u)' if args.update else 'Install (-i)'}")
    print(f" Modules  : {module_arg}")
    print("==========================================================")

    cmd = [
        "docker", "compose", "run", "--rm", "web",
        "odoo", "-d", db_name, flag, module_arg, "--stop-after-init"
    ]

    print(f"Executing: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=PROJECT_ROOT)

    if result.returncode == 0:
        print("\n[SUCCESS] Bootstrap operation completed successfully.")
    else:
        print(f"\n[FAILURE] Bootstrap operation failed with exit code {result.returncode}", file=sys.stderr)
    
    sys.exit(result.returncode)

if __name__ == "__main__":
    main()

