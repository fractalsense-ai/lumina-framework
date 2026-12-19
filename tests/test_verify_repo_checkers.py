"""Tests for verify_repo.py checker functions not yet covered.

Targets the missing branches in:
  - check_runtime_config_paths (value missing/invalid, additional_specs non-list,
    additional_specs dict item, invalid dict item)
  - check_frontend_essentials (missing files)
  - check_domain_tool_adapter_linkage (tool_adapters declared, adapters dir missing,
    declared id not found)
  - check_auth_infrastructure (missing files, RBAC schema issues)
  - check_docs_structure (missing docs directory, missing section README)
"""
from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest

import lumina.systools.verify_repo as verify_mod
from lumina.systools.verify_repo import (
    check_auth_infrastructure,
    check_docs_structure,
    check_domain_tool_adapter_linkage,
    check_frontend_essentials,
    check_runtime_config_paths,
)


def _patch_root(tmp_path: Path):
    return patch.object(verify_mod, "REPO_ROOT", tmp_path)


# ── Helpers ───────────────────────────────────────────────────────────────────


def _write_runtime_cfg(pack_dir: Path, config: dict) -> None:
    pack_dir.mkdir(parents=True, exist_ok=True)
    (pack_dir / "runtime-config.json").write_text(json.dumps(config), encoding="utf-8")


def _make_full_runtime_config(tmp_path: Path, **overrides) -> None:
    pack_dir = tmp_path / "model-packs" / "acme"

    for rel in [
        "specs/domain-system-prompt.md",
        "specs/turn-interpretation-prompt.md",
        "model-packs/acme/domain-physics.json",
        "model-packs/acme/profiles/entity.json",
    ]:
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("content", encoding="utf-8")

    _write_runtime_cfg(pack_dir, {
        "runtime": {
            "domain_system_prompt_path": "specs/domain-system-prompt.md",
            "turn_interpretation_prompt_path": "specs/turn-interpretation-prompt.md",
            "domain_physics_path": "model-packs/acme/domain-physics.json",
            "subject_profile_path": "model-packs/acme/profiles/entity.json",
            **overrides,
        },
        "adapters": {
            name: {"module_path": "adapter.py", "callable": name}
            for name in ("state_builder", "domain_step", "turn_interpreter")
        },
    })


# ── check_runtime_config_paths ────────────────────────────────────────────────


@pytest.mark.unit
def test_check_runtime_config_paths_value_not_str(tmp_path: Path) -> None:
    _make_full_runtime_config(tmp_path, domain_system_prompt_path=None)
    errors: list[str] = []
    with _patch_root(tmp_path):
        check_runtime_config_paths(errors)
    assert any("runtime/domain_system_prompt_path" in e and "not of type 'string'" in e for e in errors)


@pytest.mark.unit
def test_check_runtime_config_paths_additional_specs_not_a_list(tmp_path: Path) -> None:
    """additional_specs that is not a list (e.g. a scalar) triggers an error."""
    _make_full_runtime_config(tmp_path, additional_specs="not-a-list")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_runtime_config_paths(errors)
    assert any("runtime/additional_specs" in e and "not of type 'array'" in e for e in errors)


@pytest.mark.unit
def test_check_runtime_config_paths_additional_specs_dict_item_valid(tmp_path: Path) -> None:
    """additional_specs dict item with valid 'path' key resolves correctly."""
    _make_full_runtime_config(tmp_path, additional_specs=[{"path": "specs/extra.md"}])
    spec_file = tmp_path / "specs" / "extra.md"
    spec_file.parent.mkdir(parents=True, exist_ok=True)
    spec_file.write_text("# Extra", encoding="utf-8")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_runtime_config_paths(errors)
    assert errors == []


@pytest.mark.unit
def test_check_runtime_config_paths_additional_specs_invalid_item(tmp_path: Path) -> None:
    """additional_specs item that is neither string nor meaningful dict triggers error."""
    _make_full_runtime_config(tmp_path, additional_specs=[{"path": " "}])

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_runtime_config_paths(errors)
    assert any("runtime/additional_specs/0" in e for e in errors)


# ── check_frontend_essentials ─────────────────────────────────────────────────


@pytest.mark.unit
def test_check_frontend_essentials_missing_all_files(tmp_path: Path) -> None:
    """When src/web exists but is empty, all required files are reported missing."""
    web_dir = tmp_path / "src" / "web"
    web_dir.mkdir(parents=True, exist_ok=True)

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_frontend_essentials(errors)
    assert any("package.json" in e for e in errors)
    assert len(errors) >= 4


@pytest.mark.unit
def test_check_frontend_essentials_dir_missing(tmp_path: Path) -> None:
    """When src/web does not exist, all required files are reported missing."""
    # Don't create src/web at all
    errors: list[str] = []
    with _patch_root(tmp_path):
        check_frontend_essentials(errors)
    assert len(errors) >= 1


@pytest.mark.unit
def test_check_frontend_essentials_all_present(tmp_path: Path) -> None:
    """All required frontend files present → no errors."""
    web_dir = tmp_path / "src" / "web"
    required = [
        "package.json",
        "tsconfig.json",
        "vite.config.ts",
        "index.html",
        "src/main.tsx",
        "src/main.css",
    ]
    for rel in required:
        p = web_dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("content", encoding="utf-8")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_frontend_essentials(errors)
    assert errors == []


# ── check_domain_tool_adapter_linkage ────────────────────────────────────────


@pytest.mark.unit
def test_check_domain_tool_adapter_linkage_no_physics_files(tmp_path: Path) -> None:
    """No domain-physics.json files → no errors."""
    (tmp_path / "model-packs").mkdir(parents=True, exist_ok=True)
    errors: list[str] = []
    with _patch_root(tmp_path):
        check_domain_tool_adapter_linkage(errors)
    assert errors == []


@pytest.mark.unit
def test_check_domain_tool_adapter_linkage_no_tool_adapters_declared(tmp_path: Path) -> None:
    """Physics file with no tool_adapters → no errors."""
    module_dir = tmp_path / "model-packs" / "acme" / "intake"
    module_dir.mkdir(parents=True, exist_ok=True)
    physics = {"id": "intake", "version": "1.0.0"}
    (module_dir / "domain-physics.json").write_text(json.dumps(physics), encoding="utf-8")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_domain_tool_adapter_linkage(errors)
    assert errors == []


@pytest.mark.unit
def test_check_domain_tool_adapter_linkage_adapter_dir_missing(tmp_path: Path) -> None:
    """tool_adapters declared but tool-adapters/ directory missing → error."""
    module_dir = tmp_path / "model-packs" / "acme" / "intake"
    module_dir.mkdir(parents=True, exist_ok=True)
    physics = {
        "id": "intake",
        "version": "1.0.0",
        "tool_adapters": ["substitution-checker"],
    }
    (module_dir / "domain-physics.json").write_text(json.dumps(physics), encoding="utf-8")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_domain_tool_adapter_linkage(errors)
    assert any("missing" in e.lower() or "tool-adapters" in e.lower() for e in errors)


@pytest.mark.unit
def test_check_domain_tool_adapter_linkage_declared_id_not_in_adapters(
    tmp_path: Path,
) -> None:
    """Declared adapter id not found in tool-adapters/*.json → error."""
    module_dir = tmp_path / "model-packs" / "acme" / "intake"
    adapter_dir = module_dir / "tool-adapters"
    adapter_dir.mkdir(parents=True, exist_ok=True)

    physics = {
        "id": "intake",
        "version": "1.0.0",
        "tool_adapters": ["substitution-checker"],
    }
    (module_dir / "domain-physics.json").write_text(json.dumps(physics), encoding="utf-8")

    # Create a tool-adapter JSON with a DIFFERENT id
    (adapter_dir / "other-tool.json").write_text(
        json.dumps(_valid_adapter("other-tool")), encoding="utf-8"
    )

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_domain_tool_adapter_linkage(errors)
    assert any("substitution-checker" in e for e in errors)


def _valid_adapter(adapter_id: str) -> dict:
    return {
        "id": adapter_id,
        "version": "1.0",
        "tool_name": "Checker",
        "description": "Checks substitutions.",
        "domain_id": "domain/acme/intake/v1",
        "input_schema": {"type": "object"},
        "output_schema": {"type": "object"},
        "authorization": {"who_may_call": ["orchestrator"], "requires_entity_consent": False},
    }


@pytest.mark.unit
def test_check_domain_tool_adapter_linkage_declared_id_found(tmp_path: Path) -> None:
    """Declared adapter id found in tool-adapters/*.json → no error."""
    module_dir = tmp_path / "model-packs" / "acme" / "intake"
    adapter_dir = module_dir / "tool-adapters"
    adapter_dir.mkdir(parents=True, exist_ok=True)

    physics = {
        "id": "intake",
        "version": "1.0.0",
        "tool_adapters": ["substitution-checker"],
    }
    (module_dir / "domain-physics.json").write_text(json.dumps(physics), encoding="utf-8")
    (adapter_dir / "substitution-checker.json").write_text(
        json.dumps(_valid_adapter("substitution-checker")), encoding="utf-8"
    )

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_domain_tool_adapter_linkage(errors)
    assert errors == []


@pytest.mark.unit
def test_check_domain_tool_adapter_linkage_rejects_yaml_and_invalid_json(tmp_path: Path) -> None:
    module_dir = tmp_path / "model-packs" / "acme" / "intake"
    adapter_dir = module_dir / "tool-adapters"
    adapter_dir.mkdir(parents=True, exist_ok=True)
    physics = {"id": "intake", "version": "1.0.0", "tool_adapters": ["substitution-checker"]}
    (module_dir / "domain-physics.json").write_text(json.dumps(physics), encoding="utf-8")
    (adapter_dir / "substitution-checker.yaml").write_text(
        "id: substitution-checker\n", encoding="utf-8"
    )
    (adapter_dir / "substitution-checker.json").write_text(
        json.dumps({"id": "substitution-checker"}), encoding="utf-8"
    )

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_domain_tool_adapter_linkage(errors)
    assert any("must be JSON" in e for e in errors)
    assert any("Invalid configuration" in e for e in errors)
    assert any("declares missing adapter id: substitution-checker" in e for e in errors)


# ── check_auth_infrastructure ────────────────────────────────────────────────


@pytest.mark.unit
def test_check_auth_infrastructure_all_missing(tmp_path: Path) -> None:
    """No auth/permissions/schema files → multiple errors."""
    errors: list[str] = []
    with _patch_root(tmp_path):
        check_auth_infrastructure(errors)
    assert any("auth.py" in e or "Auth" in e for e in errors)
    assert len(errors) >= 3


@pytest.mark.unit
def test_check_auth_infrastructure_rbac_invalid_json(tmp_path: Path) -> None:
    """rbac-permission-schema-v1.json with invalid JSON → error."""
    # Create enough files to pass the existence checks
    for path_str, content in [
        ("src/lumina/auth/auth.py", "# auth"),
        ("src/lumina/core/permissions.py", "# perms"),
        ("docs/5-standards/rbac-spec.md", "# rbac"),
        ("standards/role-definition-schema-v1.json", json.dumps({"properties": {}})),
    ]:
        p = tmp_path / path_str
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    # rbac schema with invalid JSON
    rbac = tmp_path / "standards" / "rbac-permission-schema-v1.json"
    rbac.parent.mkdir(parents=True, exist_ok=True)
    rbac.write_text("INVALID JSON {{", encoding="utf-8")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_auth_infrastructure(errors)
    assert any("invalid JSON" in e.lower() or "json" in e.lower() for e in errors)


@pytest.mark.unit
def test_check_auth_infrastructure_rbac_missing_properties(tmp_path: Path) -> None:
    """rbac-permission-schema-v1.json without 'properties' key → error."""
    for path_str, content in [
        ("src/lumina/auth/auth.py", "# auth"),
        ("src/lumina/core/permissions.py", "# perms"),
        ("docs/5-standards/rbac-spec.md", "# rbac"),
        ("standards/role-definition-schema-v1.json", json.dumps({"properties": {}})),
    ]:
        p = tmp_path / path_str
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    rbac = tmp_path / "standards" / "rbac-permission-schema-v1.json"
    rbac.parent.mkdir(parents=True, exist_ok=True)
    rbac.write_text(json.dumps({"type": "object"}), encoding="utf-8")  # No 'properties'

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_auth_infrastructure(errors)
    assert any("properties" in e for e in errors)


@pytest.mark.unit
def test_check_auth_infrastructure_all_present(tmp_path: Path) -> None:
    """All required files present with valid content → no errors."""
    file_contents: list[tuple[str, str]] = [
        ("src/lumina/auth/auth.py", "# auth module"),
        ("src/lumina/core/permissions.py", "# permissions module"),
        ("standards/rbac-permission-schema-v1.json", json.dumps({"properties": {"role": {}}})),
        ("standards/role-definition-schema-v1.json", json.dumps({"properties": {}})),
        ("docs/5-standards/rbac-spec.md", "# RBAC spec"),
    ]
    for path_str, content in file_contents:
        p = tmp_path / path_str
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_auth_infrastructure(errors)
    assert errors == []


# ── check_docs_structure ──────────────────────────────────────────────────────


@pytest.mark.unit
def test_check_docs_structure_missing_docs_dir(tmp_path: Path) -> None:
    """When docs/ directory is absent, a single 'docs/ directory missing' error."""
    errors: list[str] = []
    with _patch_root(tmp_path):
        check_docs_structure(errors)
    assert any("docs/" in e and "missing" in e for e in errors)
    assert len(errors) == 1  # returns early after first error


@pytest.mark.unit
def test_check_docs_structure_section_dir_missing(tmp_path: Path) -> None:
    """When docs/ exists but sections are missing → errors for each."""
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "README.md").write_text("# Docs", encoding="utf-8")
    # Only create one section (1-commands) — the rest are missing
    (docs / "1-commands").mkdir()
    (docs / "1-commands" / "README.md").write_text("# Commands", encoding="utf-8")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_docs_structure(errors)
    assert any("2-syscalls" in e for e in errors)


@pytest.mark.unit
def test_check_docs_structure_section_readme_missing(tmp_path: Path) -> None:
    """When a section directory exists but README.md is missing → error."""
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "README.md").write_text("# Docs", encoding="utf-8")
    sections = [
        "1-commands", "2-syscalls", "3-functions", "4-formats",
        "5-standards", "6-examples", "7-concepts", "8-admin",
    ]
    for s in sections:
        (docs / s).mkdir()
        (docs / s / "README.md").write_text(f"# {s}", encoding="utf-8")

    # Remove README from one section
    (docs / "3-functions" / "README.md").unlink()

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_docs_structure(errors)
    assert any("3-functions" in e and "README" in e for e in errors)


@pytest.mark.unit
def test_check_docs_structure_all_present(tmp_path: Path) -> None:
    """Complete docs structure → no errors."""
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "README.md").write_text("# Docs", encoding="utf-8")
    sections = [
        "1-commands", "2-syscalls", "3-functions", "4-formats",
        "5-standards", "6-examples", "7-concepts", "8-admin",
    ]
    for s in sections:
        (docs / s).mkdir()
        (docs / s / "README.md").write_text(f"# {s}", encoding="utf-8")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_docs_structure(errors)
    assert errors == []
