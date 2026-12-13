"""Unit tests for DomainRegistry.resolve_default_for_user().

These tests exercise the role-based default domain resolution logic that
routes system-level operators to the system domain instead of the global
default_domain, and the unauthenticated_domain feature that separates
anonymous landing from the authenticated fallback.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from lumina.core.config_contracts import ConfigContractError
from lumina.core.domain_registry import DomainRegistry

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SHIPPED_REGISTRY = "model-packs/system/cfg/domain-registry.json"
_SYSTEM_CFG = "model-packs/system/cfg/runtime-config.json"
_TEMPLATE_CFG = "model-packs/template/cfg/runtime-config.json"


def _write_registry(tmp_path: Path, data: dict[str, Any]) -> str:
    reg_file = tmp_path / "registry.json"
    reg_file.write_text(json.dumps(data), encoding="utf-8")
    return str(reg_file)


def _two_domain_data(**overrides: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "unauthenticated_domain": "template",
        "default_domain": "template",
        "role_defaults": {"root": "system", "super_admin": "system"},
        "domains": {
            "template": {
                "runtime_config_path": _TEMPLATE_CFG,
                "label": "Template",
                "module_prefix": "tmpl",
            },
            "system": {
                "runtime_config_path": _SYSTEM_CFG,
                "label": "System",
                "module_prefix": "sys",
            },
        },
    }
    data.update(overrides)
    return data


# -- Fixtures -------------------------------------------------


@pytest.fixture
def registry(tmp_path: Path) -> DomainRegistry:
    """Two-domain registry whose global default (template) differs from role_defaults (system)."""
    return DomainRegistry(
        repo_root=_REPO_ROOT,
        registry_path=_write_registry(tmp_path, _two_domain_data()),
    )


@pytest.fixture
def shipped_registry() -> DomainRegistry:
    """The registry shipped with the framework (system only)."""
    return DomainRegistry(repo_root=_REPO_ROOT, registry_path=_SHIPPED_REGISTRY)


# -- resolve_default_for_user() --------------------------------


@pytest.mark.unit
def test_unauthenticated_user_returns_unauthenticated_domain(registry: DomainRegistry) -> None:
    assert registry.resolve_default_for_user(None) == "template"


@pytest.mark.unit
def test_root_role_returns_system(registry: DomainRegistry) -> None:
    """root role -> system domain (via role_defaults)."""
    user = {"sub": "root_001", "role": "root", "governed_modules": []}
    assert registry.resolve_default_for_user(user) == "system"


@pytest.mark.unit
def test_it_support_role_returns_system(registry: DomainRegistry) -> None:
    """super_admin role -> system domain (via role_defaults)."""
    user = {"sub": "its_001", "role": "super_admin", "governed_modules": []}
    assert registry.resolve_default_for_user(user) == "system"


@pytest.mark.unit
def test_qa_role_returns_global_default(registry: DomainRegistry) -> None:
    """operator role is not in role_defaults -> falls through to global default."""
    user = {"sub": "qa_001", "role": "operator", "governed_modules": []}
    assert registry.resolve_default_for_user(user) == "template"


@pytest.mark.unit
def test_auditor_role_returns_global_default(registry: DomainRegistry) -> None:
    """half_operator role is not in role_defaults -> falls through to global default."""
    user = {"sub": "aud_001", "role": "half_operator", "governed_modules": []}
    assert registry.resolve_default_for_user(user) == "template"


@pytest.mark.unit
def test_user_role_returns_global_default(registry: DomainRegistry) -> None:
    user = {"sub": "usr_001", "role": "user", "governed_modules": []}
    assert registry.resolve_default_for_user(user) == "template"


@pytest.mark.unit
def test_domain_authority_with_sys_module_returns_system(registry: DomainRegistry) -> None:
    """admin with a domain/sys/... module -> system domain (via module_prefix)."""
    user = {
        "sub": "da_001",
        "role": "admin",
        "governed_modules": ["domain/sys/some-module/v1"],
    }
    assert registry.resolve_default_for_user(user) == "system"


@pytest.mark.unit
def test_domain_authority_with_tmpl_module_returns_template(tmp_path: Path) -> None:
    """admin with a domain/tmpl/... module -> template domain even when default is system."""
    reg = DomainRegistry(
        repo_root=_REPO_ROOT,
        registry_path=_write_registry(
            tmp_path,
            _two_domain_data(default_domain="system", unauthenticated_domain="system"),
        ),
    )
    user = {
        "sub": "da_tmpl_001",
        "role": "admin",
        "governed_modules": ["domain/tmpl/example-module/v1"],
    }
    assert reg.resolve_default_for_user(user) == "template"


@pytest.mark.unit
def test_domain_authority_empty_governed_modules_returns_global_default(
    registry: DomainRegistry,
) -> None:
    """admin with empty governed_modules cannot infer prefix -> global default."""
    user = {"sub": "da_002", "role": "admin", "governed_modules": []}
    assert registry.resolve_default_for_user(user) == "template"


@pytest.mark.unit
def test_domain_authority_unknown_prefix_returns_global_default(
    registry: DomainRegistry,
) -> None:
    """admin with an unregistered module prefix -> global default."""
    user = {
        "sub": "da_003",
        "role": "admin",
        "governed_modules": ["domain/zzz/unknown-module/v1"],
    }
    assert registry.resolve_default_for_user(user) == "template"


@pytest.mark.unit
def test_domain_authority_uses_first_governed_module_only(registry: DomainRegistry) -> None:
    """When multiple governed_modules are present, only the first is used for inference."""
    user = {
        "sub": "da_004",
        "role": "admin",
        "governed_modules": [
            "domain/sys/some-module/v1",
            "domain/tmpl/example-module/v1",
        ],
    }
    assert registry.resolve_default_for_user(user) == "system"


# -- Single-domain mode: resolve_default_for_user() still works -----------


@pytest.mark.unit
def test_single_domain_mode_always_returns_default() -> None:
    """In single-domain mode, resolve_default_for_user returns the single domain regardless of role."""
    reg = DomainRegistry(
        repo_root=_REPO_ROOT,
        single_config_path=_TEMPLATE_CFG,
    )
    for role in ("root", "super_admin", "operator", "half_operator", "user"):
        result = reg.resolve_default_for_user({"sub": "u", "role": role, "governed_modules": []})
        assert result == "_default", f"Expected '_default' for role {role!r}, got {result!r}"


# -- unauthenticated_domain ------------------------------------


@pytest.mark.unit
def test_unauthenticated_domain_separate_from_default(tmp_path: Path) -> None:
    """unauthenticated_domain can differ from default_domain; None user gets unauthenticated_domain."""
    reg = DomainRegistry(
        repo_root=_REPO_ROOT,
        registry_path=_write_registry(
            tmp_path,
            _two_domain_data(unauthenticated_domain="system", role_defaults={}),
        ),
    )

    assert reg.resolve_default_for_user(None) == "system"
    assert reg.resolve_default_for_user({"sub": "u", "role": "user", "governed_modules": []}) == "template"


@pytest.mark.unit
def test_unauthenticated_domain_absent_falls_back_to_default(tmp_path: Path) -> None:
    """When unauthenticated_domain is absent, None user falls back to default_domain."""
    data = _two_domain_data()
    del data["unauthenticated_domain"]
    reg = DomainRegistry(repo_root=_REPO_ROOT, registry_path=_write_registry(tmp_path, data))

    assert reg.resolve_default_for_user(None) == "template"


@pytest.mark.unit
def test_unauthenticated_domain_invalid_raises(tmp_path: Path) -> None:
    """unauthenticated_domain referencing an unknown domain raises RuntimeError at load time."""
    reg_file = _write_registry(tmp_path, _two_domain_data(unauthenticated_domain="nonexistent"))
    with pytest.raises(RuntimeError, match="unauthenticated_domain"):
        DomainRegistry(repo_root=_REPO_ROOT, registry_path=reg_file)


@pytest.mark.parametrize("config_path", ["cfg/runtime-config.yaml", "../runtime-config.json"])
def test_registry_rejects_non_json_or_out_of_scope_runtime_path(tmp_path: Path, config_path: str) -> None:
    data = {"domains": {"fixture": {"runtime_config_path": config_path}}}
    with pytest.raises(ConfigContractError, match="domains/fixture/runtime_config_path"):
        DomainRegistry(repo_root=tmp_path, registry_path=_write_registry(tmp_path, data))


# -- Shipped registry ------------------------------------------


@pytest.mark.unit
def test_shipped_registry_unauthenticated_routes_to_system(shipped_registry: DomainRegistry) -> None:
    assert shipped_registry.resolve_default_for_user(None) == "system"


@pytest.mark.unit
def test_shipped_registry_root_routes_to_system(shipped_registry: DomainRegistry) -> None:
    user = {"sub": "root_001", "role": "root", "governed_modules": []}
    assert shipped_registry.resolve_default_for_user(user) == "system"


@pytest.mark.unit
def test_shipped_registry_user_falls_back_to_system(shipped_registry: DomainRegistry) -> None:
    user = {"sub": "usr_001", "role": "user", "governed_modules": []}
    assert shipped_registry.resolve_default_for_user(user) == "system"
