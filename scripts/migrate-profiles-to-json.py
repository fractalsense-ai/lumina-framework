#!/usr/bin/env python3
"""Convert filesystem profile YAML files to schema-validated JSON.

The original YAML files are preserved. Conversion is a dry run unless
``--apply`` is supplied, and existing JSON profiles are never overwritten.
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any

import yaml

_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT / "src"))

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger("migrate-profiles-to-json")


def _discover_profiles(profiles_dir: Path) -> list[tuple[Path, Path]]:
    profiles: list[tuple[Path, Path]] = []
    for source in sorted(profiles_dir.glob("*.yaml")):
        profiles.append((source, profiles_dir / source.stem / "default.json"))
    for source in sorted(profiles_dir.glob("*/*.yaml")):
        profiles.append((source, source.with_suffix(".json")))
    return profiles


def _load_yaml_profile(source: Path) -> dict[str, Any]:
    from lumina.core.profile_config import validate_profile

    data = yaml.safe_load(source.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected a profile object, got {type(data).__name__}")
    validate_profile(data, source=str(source))
    if json.loads(json.dumps(data, allow_nan=False)) != data:
        raise ValueError("Profile contains values that cannot round-trip through JSON")
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write converted JSON files (default is a validation-only dry run).",
    )
    parser.add_argument(
        "--profiles-dir",
        type=Path,
        default=_REPO_ROOT / "data" / "profiles",
        help="Profile directory to scan.",
    )
    args = parser.parse_args()

    from lumina.core.profile_config import save_profile_config

    if not args.profiles_dir.is_dir():
        log.error("Profiles directory not found: %s", args.profiles_dir)
        return 1

    sources = _discover_profiles(args.profiles_dir)
    if not sources:
        log.info("No YAML profile files found in %s.", args.profiles_dir)
        return 0

    targets: set[Path] = set()
    validated: list[tuple[Path, Path, dict[str, Any]]] = []
    errors = 0
    for source, target in sources:
        if target in targets:
            log.error("Multiple YAML profiles map to the same destination: %s", target)
            errors += 1
            continue
        targets.add(target)
        if target.exists():
            log.error("Refusing to overwrite existing JSON profile: %s", target)
            errors += 1
            continue
        try:
            data = _load_yaml_profile(source)
        except (OSError, ValueError, TypeError, yaml.YAMLError) as exc:
            log.error("Cannot convert %s: %s", source, exc)
            errors += 1
            continue
        validated.append((source, target, data))

    if errors:
        log.error("%d issue(s) found; no profiles were written.", errors)
        return 1

    for source, target, data in validated:
        if args.apply:
            try:
                save_profile_config(target, data, overwrite=False)
            except OSError as exc:
                log.error("Cannot write %s: %s", target, exc)
                return 1
            log.info("Converted %s -> %s (source preserved)", source, target)
        else:
            log.info("[DRY RUN] %s -> %s", source, target)

    if not args.apply:
        log.info("%d profile(s) validated; use --apply to write JSON files.", len(validated))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
