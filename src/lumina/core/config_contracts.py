"""Read the runtime and domain registry JSON contracts without activating a pack."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

_STANDARDS = Path(__file__).resolve().parents[3] / "standards"
SYSTEM_RUNTIME_CONFIG = "model-packs/system/cfg/runtime-config.json"
SYSTEM_DOMAIN_REGISTRY = "model-packs/system/cfg/domain-registry.json"


class ConfigContractError(RuntimeError):
    """A runtime or registry configuration cannot be loaded."""


@lru_cache(maxsize=2)
def _validator(schema_name: str) -> Draft202012Validator:
    schema = json.loads((_STANDARDS / schema_name).read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def _reject_non_json_constant(value: str) -> None:
    raise ValueError(f"{value} is not a valid JSON value")


def _load_config(path: Path, schema_name: str) -> dict[str, Any]:
    if path.suffix.lower() != ".json":
        raise ConfigContractError(f"Expected JSON configuration: convert {path} and update its reference")
    try:
        config = json.loads(
            path.read_text(encoding="utf-8"), parse_constant=_reject_non_json_constant
        )
    except (OSError, ValueError) as exc:
        raise ConfigContractError(f"Could not read JSON configuration {path}: {exc}") from exc
    errors = sorted(
        _validator(schema_name).iter_errors(config),
        key=lambda error: tuple(map(str, error.absolute_path)),
    )
    if errors:
        details = "; ".join(
            f"{'/'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
            for error in errors
        )
        raise ConfigContractError(f"Invalid configuration {path}: {details}")
    return config


def load_runtime_config(path: Path) -> dict[str, Any]:
    return _load_config(path, "runtime-config-schema-v1.json")


def load_domain_registry_config(path: Path) -> dict[str, Any]:
    return _load_config(path, "domain-registry-schema-v1.json")
