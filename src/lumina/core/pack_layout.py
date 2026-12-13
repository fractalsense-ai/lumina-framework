"""Validate pack/module layout and read glossary data within one selected pack."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator

from lumina.core.module_config import load_module_config
from lumina.core.pack_manifest import load_pack_manifest

_REPO_ROOT = Path(__file__).resolve().parents[3]
_PACK_PHYSICS_SCHEMA = _REPO_ROOT / "standards" / "pack-physics-schema-v1.json"


@lru_cache(maxsize=1)
def _pack_physics_validator() -> Draft202012Validator:
    schema = json.loads(_PACK_PHYSICS_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def _contained(base: Path, value: str, scope: Path) -> Path:
    if not isinstance(value, str) or not value or Path(value).is_absolute():
        raise ValueError(f"Expected a relative path, got {value!r}")
    path = (base / value).resolve()
    if not path.is_relative_to(scope.resolve()) or not path.exists():
        raise ValueError(f"Missing or out-of-scope resource: {value}")
    return path


def _load_runtime(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        value = json.loads(text)
    else:
        value = yaml.safe_load(text)
    if not isinstance(value, dict):
        raise ValueError(f"Runtime config must be an object: {path}")
    runtime = value.get("runtime") or value
    if not isinstance(runtime, dict):
        raise ValueError(f"Runtime config 'runtime' must be an object: {path}")
    return runtime


def _load_module_physics(path: Path, module_id: str | None) -> dict[str, Any]:
    try:
        physics = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Could not read module physics {path}: {exc}") from exc
    if not isinstance(physics, dict) or not isinstance(physics.get("id"), str):
        raise ValueError(f"Module physics must declare an id: {path}")
    if module_id is not None and physics["id"] != module_id:
        raise ValueError(f"Module physics identity mismatch: {module_id}")
    if not isinstance(physics.get("glossary"), list) or not physics["glossary"]:
        raise ValueError(f"Module physics must declare a nonempty glossary: {path}")
    return physics


def _registry(repo_root: Path, pack_id: str) -> tuple[Path, dict[str, Any], dict[str, Path]]:
    root = repo_root.resolve()
    packs = (root / "model-packs").resolve()
    if not isinstance(pack_id, str) or not pack_id or Path(pack_id).name != pack_id or pack_id in (".", ".."):
        raise ValueError(f"Invalid pack identifier: {pack_id!r}")
    pack = (packs / pack_id).resolve()
    if pack.parent != packs or not pack.is_dir():
        raise ValueError(f"Pack directory missing or outside model-packs: {pack_id}")
    manifest = load_pack_manifest(pack)
    if manifest is None:
        raise ValueError(f"Pack has no pack.json manifest: {pack_id}")

    modules = manifest["modules"]
    module_names = set(modules)
    runtime_path = _contained(pack, manifest["entry_points"]["runtime_config"], pack)
    runtime = _load_runtime(runtime_path)
    module_map = runtime.get("module_map") or {}
    if not isinstance(module_map, dict):
        raise ValueError(f"Runtime module_map must be an object: {runtime_path}")

    if not module_map:
        if len(modules) != 1:
            raise ValueError(f"Pack {pack_id!r} requires a module_map for multiple modules")
        default_physics = runtime.get("domain_physics_path")
        if not isinstance(default_physics, str):
            raise ValueError(f"Runtime config has no domain_physics_path: {runtime_path}")
        physics_path = _contained(root, default_physics, pack)
        module_dir = physics_path.parent
        expected_dir = (pack / "modules" / modules[0]).resolve()
        if module_dir != expected_dir:
            raise ValueError(f"Default physics does not belong to declared module: {modules[0]}")
        physics = _load_module_physics(physics_path, None)
        return pack, manifest, {physics["id"]: physics_path}

    paths: dict[str, Path] = {}
    found_modules: set[str] = set()
    for module_id, inline_config in module_map.items():
        if not isinstance(inline_config, dict):
            raise ValueError(f"Module {module_id!r} config must be an object")
        module_path_value = inline_config.get("module_path")
        if not isinstance(module_path_value, str):
            raise ValueError(f"Module {module_id!r} must declare module_path")
        module_dir = _contained(root, module_path_value, pack / "modules")
        if module_dir.parent != (pack / "modules").resolve() or module_dir.name not in module_names:
            raise ValueError(f"Module map disagrees with pack membership: {module_id}")
        if module_dir.name in found_modules:
            raise ValueError(f"Duplicate module directory in runtime map: {module_dir.name}")
        found_modules.add(module_dir.name)

        config = dict(inline_config)
        sidecar = module_dir / "module-config.json"
        if sidecar.is_file():
            module_config = load_module_config(sidecar)
            for key, value in module_config.items():
                if key != "$schema":
                    config.setdefault(key, value)
        physics_value = config.get("domain_physics_path")
        if not isinstance(physics_value, str):
            raise ValueError(f"Module {module_id!r} must declare domain_physics_path")
        physics_path = _contained(root, physics_value, module_dir)
        physics = _load_module_physics(physics_path, module_id)
        if physics["id"] in paths:
            raise ValueError(f"Duplicate module physics identity: {physics['id']}")
        paths[physics["id"]] = physics_path

    if found_modules != module_names:
        raise ValueError("Declared modules and runtime module_map differ")
    return pack, manifest, paths


def load_module_glossaries(repo_root: Path, pack_id: str) -> dict[str, dict[str, Any]]:
    """Read only one selected pack's module glossaries; this grants no access."""
    _, _, paths = _registry(repo_root, pack_id)
    return {
        physics["id"]: {"domain": {"glossary": physics["glossary"]}}
        for path in paths.values()
        for physics in [_load_module_physics(path, None)]
    }


def validate_pack_layout(repo_root: Path, pack_id: str) -> None:
    """Check declared resources and schema contracts without importing code."""
    pack, manifest, _ = _registry(repo_root, pack_id)
    pack_physics_path = _contained(pack, "domain-physics.json", pack)
    pack_physics = json.loads(pack_physics_path.read_text(encoding="utf-8"))
    errors = sorted(
        _pack_physics_validator().iter_errors(pack_physics),
        key=lambda error: list(error.absolute_path),
    )
    if errors:
        detail = "; ".join(
            f"{'/'.join(str(part) for part in error.absolute_path) or '<root>'}: {error.message}"
            for error in errors
        )
        raise ValueError(f"Invalid pack physics {pack_physics_path}: {detail}")
    if pack_physics["pack_id"] != pack_id:
        raise ValueError(f"Pack physics identity mismatch: {pack_id}")
    for entry_point in manifest["entry_points"].values():
        _contained(pack, entry_point, pack)
    _contained(pack, "domain-lib", pack)
    load_module_glossaries(repo_root, pack_id)
