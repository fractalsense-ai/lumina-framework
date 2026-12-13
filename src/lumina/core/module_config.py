"""Load and validate a module's JSON configuration sidecar."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

_REPO_ROOT = Path(__file__).resolve().parents[3]
_SCHEMA_PATH = _REPO_ROOT / "standards" / "module-config-schema-v1.json"


class ModuleConfigError(ValueError):
    """Raised when a module configuration is unreadable or invalid."""


@lru_cache(maxsize=1)
def _validator() -> Draft202012Validator:
    schema = json.loads(_SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def validate_module_config(config: Any, *, source: str) -> dict[str, Any]:
    errors = sorted(_validator().iter_errors(config), key=lambda error: list(error.absolute_path))
    if errors:
        details = "; ".join(
            f"{'/'.join(str(part) for part in error.absolute_path) or '<root>'}: {error.message}"
            for error in errors
        )
        raise ModuleConfigError(f"Invalid module config {source}: {details}")
    return config


def load_module_config(path: Path) -> dict[str, Any]:
    """Load a module-config.json file and validate its declared contract."""
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ModuleConfigError(f"Could not read module config {path}: {exc}") from exc
    return validate_module_config(config, source=str(path))
