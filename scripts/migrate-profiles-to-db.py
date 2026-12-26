#!/usr/bin/env python3
"""Migrate schema-validated JSON profile files into the persistence store."""
from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT / "src"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("migrate-profiles-to-db")


def _discover_profiles(profiles_dir: Path) -> list[tuple[str, str, Path]]:
    profiles: list[tuple[str, str, Path]] = []
    if not profiles_dir.is_dir():
        return profiles
    for entry in sorted(profiles_dir.iterdir()):
        if entry.is_dir():
            profiles.extend((entry.name, path.stem, path) for path in sorted(entry.glob("*.json")))
        elif entry.is_file() and entry.suffix == ".json":
            profiles.append((entry.stem, "default", entry))
    return profiles


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing.")
    parser.add_argument(
        "--backend",
        choices=["filesystem", "sqlite"],
        default=None,
        help="Force a persistence backend.",
    )
    parser.add_argument(
        "--profiles-dir",
        type=Path,
        default=_REPO_ROOT / "data" / "profiles",
        help="Path to profiles directory.",
    )
    args = parser.parse_args()
    if args.backend:
        os.environ["LUMINA_PERSISTENCE_BACKEND"] = args.backend

    profiles = _discover_profiles(args.profiles_dir)
    if not profiles:
        log.info("No JSON profiles found in %s.", args.profiles_dir)
        return 0

    from lumina.core.profile_config import load_profile_config

    validated = []
    errors = 0
    for user_id, domain_key, path in profiles:
        try:
            data = load_profile_config(path)
        except (OSError, ValueError) as exc:
            log.error("Cannot load %s: %s", path, exc)
            errors += 1
            continue
        validated.append((user_id, domain_key, path, data))

    if errors:
        log.error("%d profile(s) could not be validated; no profiles were migrated.", errors)
        return 1
    if args.dry_run:
        for user_id, domain_key, path, _ in validated:
            log.info("[DRY RUN] Would migrate user=%s domain=%s from %s", user_id, domain_key, path)
        return 0

    from lumina.api import config as _cfg

    for user_id, domain_key, path, data in validated:
        _cfg.PERSISTENCE.save_profile(user_id, domain_key, data)
        log.info("Migrated user=%s domain=%s from %s", user_id, domain_key, path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
