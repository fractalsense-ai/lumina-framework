"""Load and validate a model pack's ``pack.json`` manifest."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

_REPO_ROOT = Path(__file__).resolve().parents[3]
_SCHEMA_PATH = _REPO_ROOT / "standards" / "pack-manifest-schema-v1.json"

MANIFEST_FILENAME = "pack.json"


class PackManifestError(ValueError):
    """Raised when a pack manifest is unreadable or violates its schema."""


@lru_cache(maxsize=1)
def _validator() -> Draft202012Validator:
    schema = json.loads(_SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def validate_pack_manifest(manifest: Any, *, source: str = MANIFEST_FILENAME) -> dict[str, Any]:
    """Return *manifest* if it satisfies the pack manifest contract."""
    errors = sorted(_validator().iter_errors(manifest), key=lambda e: list(e.absolute_path))
    if errors:
        details = "; ".join(
            f"{'/'.join(str(p) for p in e.absolute_path) or '<root>'}: {e.message}" for e in errors
        )
        raise PackManifestError(f"Invalid pack manifest {source}: {details}")
    default_module = manifest.get("default_module")
    if default_module is not None and default_module not in manifest["modules"]:
        raise PackManifestError(
            f"Invalid pack manifest {source}: default_module {default_module!r} is not listed in modules"
        )
    return manifest


def load_pack_manifest(pack_root: Path) -> dict[str, Any] | None:
    """Return the validated manifest for *pack_root*, or None if it has none."""
    path = pack_root / MANIFEST_FILENAME
    if not path.is_file():
        return None
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise PackManifestError(f"Invalid pack manifest {path}: {exc}") from exc
    validate_pack_manifest(manifest, source=str(path))
    if manifest["pack_id"] != pack_root.name:
        raise PackManifestError(
            f"Invalid pack manifest {path}: pack_id {manifest['pack_id']!r} does not match directory {pack_root.name!r}"
        )
    return manifest
