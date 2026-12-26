"""Extended tests for lumina.systools.verify_repo: runtime config and markdown links."""
from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest

import lumina.systools.verify_repo as verify_mod
from lumina.systools.verify_repo import (
    check_runtime_config_paths,
)


def _patch_root(tmp_path: Path):
    return patch.object(verify_mod, "REPO_ROOT", tmp_path)


# ── load_yaml (local wrapper) ─────────────────────────────────────────────────


@pytest.mark.unit
def test_load_yaml_returns_dict(tmp_path: Path) -> None:
    from lumina.systools.verify_repo import load_yaml
    f = tmp_path / "test.yaml"
    f.write_text("key: value\n", encoding="utf-8")
    result = load_yaml(f)
    assert result["key"] == "value"


@pytest.mark.unit
def test_load_yaml_valid_dict(tmp_path: Path) -> None:
    from lumina.systools.verify_repo import load_yaml
    f = tmp_path / "test.yaml"
    f.write_text("foo: bar\nbaz: 42\n", encoding="utf-8")
    result = load_yaml(f)
    assert result["foo"] == "bar"


# ── check_runtime_config_paths ────────────────────────────────────────────────


def _make_runtime_config(tmp_path: Path, **overrides) -> None:
    pack_dir = tmp_path / "model-packs" / "acme"
    pack_dir.mkdir(parents=True, exist_ok=True)

    # Create the target files
    (tmp_path / "specs" / "domain-system-prompt.md").parent.mkdir(parents=True, exist_ok=True)
    for rel in [
        "specs/domain-system-prompt.md",
        "specs/turn-interpretation-prompt.md",
        "model-packs/acme/domain-physics.json",
        "model-packs/acme/profiles/entity.json",
    ]:
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("content", encoding="utf-8")

    runtime_cfg = {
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
    }
    (pack_dir / "runtime-config.json").write_text(json.dumps(runtime_cfg), encoding="utf-8")


@pytest.mark.unit
def test_check_runtime_config_paths_all_ok(tmp_path: Path) -> None:
    _make_runtime_config(tmp_path)
    errors: list[str] = []
    with _patch_root(tmp_path):
        check_runtime_config_paths(errors)
    assert errors == []


@pytest.mark.unit
def test_check_runtime_config_paths_missing_runtime_key(tmp_path: Path) -> None:
    pack_dir = tmp_path / "model-packs" / "acme"
    pack_dir.mkdir(parents=True, exist_ok=True)
    (pack_dir / "runtime-config.json").write_text("{}", encoding="utf-8")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_runtime_config_paths(errors)
    assert any("'runtime' is a required property" in e for e in errors)


@pytest.mark.unit
def test_check_runtime_config_paths_missing_target_file(tmp_path: Path) -> None:
    _make_runtime_config(tmp_path, domain_system_prompt_path="specs/missing-file.md")
    errors: list[str] = []
    with _patch_root(tmp_path):
        check_runtime_config_paths(errors)
    assert any("missing file" in e for e in errors)


@pytest.mark.unit
def test_check_runtime_config_paths_with_additional_specs(tmp_path: Path) -> None:
    _make_runtime_config(tmp_path, additional_specs=["specs/extra-spec.md"])
    spec_file = tmp_path / "specs" / "extra-spec.md"
    spec_file.parent.mkdir(parents=True, exist_ok=True)
    spec_file.write_text("# extra", encoding="utf-8")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_runtime_config_paths(errors)
    assert errors == []


@pytest.mark.unit
def test_check_runtime_config_paths_additional_specs_missing(tmp_path: Path) -> None:
    _make_runtime_config(tmp_path, additional_specs=["specs/nonexistent-spec.md"])

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_runtime_config_paths(errors)
    assert any("missing file" in e for e in errors)


# ── check_markdown_relative_links with absolute-from-repo link ───────────────


@pytest.mark.unit
def test_check_markdown_relative_links_absolute_from_repo(tmp_path: Path) -> None:
    from lumina.systools.verify_repo import check_markdown_relative_links
    # Create a file referenced with absolute-from-repo path /docs/file.md
    target = tmp_path / "docs" / "file.md"
    target.parent.mkdir(parents=True)
    target.write_text("# File", encoding="utf-8")

    md = tmp_path / "README.md"
    md.write_text("[Link](/docs/file.md)", encoding="utf-8")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_markdown_relative_links(errors)
    assert errors == []


@pytest.mark.unit
def test_check_markdown_relative_links_absolute_missing(tmp_path: Path) -> None:
    from lumina.systools.verify_repo import check_markdown_relative_links
    md = tmp_path / "README.md"
    md.write_text("[Link](/docs/missing.md)", encoding="utf-8")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_markdown_relative_links(errors)
    assert any("missing.md" in e for e in errors)


@pytest.mark.unit
def test_check_markdown_relative_links_anchor_only_ignored(tmp_path: Path) -> None:
    from lumina.systools.verify_repo import check_markdown_relative_links
    md = tmp_path / "README.md"
    md.write_text("[anchor](#section)\n", encoding="utf-8")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_markdown_relative_links(errors)
    assert errors == []


@pytest.mark.unit
def test_check_markdown_relative_links_with_anchor_suffix(tmp_path: Path) -> None:
    """File with anchor suffix should resolve correctly to the base file."""
    from lumina.systools.verify_repo import check_markdown_relative_links
    target = tmp_path / "doc.md"
    target.write_text("# doc", encoding="utf-8")
    md = tmp_path / "README.md"
    md.write_text("[Link](doc.md#section-1)", encoding="utf-8")

    errors: list[str] = []
    with _patch_root(tmp_path):
        check_markdown_relative_links(errors)
    assert errors == []
