"""Read runtime, registry, and UI JSON contracts without activating a pack."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from lumina.core.pack_manifest import load_pack_manifest

_STANDARDS = Path(__file__).resolve().parents[3] / "standards"
SYSTEM_RUNTIME_CONFIG = "model-packs/system/cfg/runtime-config.json"
SYSTEM_DOMAIN_REGISTRY = "model-packs/system/cfg/domain-registry.json"


class ConfigContractError(RuntimeError):
    """A configuration document cannot be loaded."""


@lru_cache(maxsize=4)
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
    return _validate_config(config, schema_name, str(path))


def _validate_config(config: Any, schema_name: str, source: str) -> dict[str, Any]:
    errors = sorted(
        _validator(schema_name).iter_errors(config),
        key=lambda error: tuple(map(str, error.absolute_path)),
    )
    if errors:
        details = "; ".join(
            f"{'/'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
            for error in errors
        )
        raise ConfigContractError(f"Invalid configuration {source}: {details}")
    return config


def validate_ui_config(config: dict[str, Any], source: str) -> dict[str, Any]:
    """Validate UI settings against the UI contract, wherever they were declared."""
    return _validate_config(config, "ui-config-schema-v1.json", source)


def load_runtime_config(path: Path) -> dict[str, Any]:
    return _load_config(path, "runtime-config-schema-v1.json")


def load_domain_registry_config(path: Path) -> dict[str, Any]:
    return _load_config(path, "domain-registry-schema-v1.json")


def load_runtime_ui_config(repo_root: Path, runtime_path: Path) -> dict[str, Any]:
    """Read the pack's declared UI file or the optional runtime sibling."""
    packs_root = (repo_root / "model-packs").resolve()
    resolved_runtime = runtime_path.resolve()
    if resolved_runtime.is_relative_to(packs_root):
        parts = resolved_runtime.relative_to(packs_root).parts
        if len(parts) >= 2:
            pack = packs_root / parts[0]
            manifest = load_pack_manifest(pack)
            if manifest is not None:
                entries = manifest["entry_points"]
                declared_ui = entries.get("ui_config")
                if declared_ui and (pack / entries["runtime_config"]).resolve() == resolved_runtime:
                    path = (pack / declared_ui).resolve()
                    if not path.is_relative_to(pack):
                        raise ConfigContractError(f"UI configuration escapes pack scope: {path}")
                    return _load_config(path, "ui-config-schema-v1.json")

    sidecar = runtime_path.with_name("ui-config.json")
    if sidecar.is_file():
        return _load_config(sidecar, "ui-config-schema-v1.json")
    legacy = runtime_path.with_name("ui-config.yaml")
    if legacy.exists():
        raise ConfigContractError(f"Expected JSON configuration: convert {legacy} to {sidecar.name}")
    return {}
