"""Tests for the hierarchical profile template system (Base → Domain → Role).

Covers:
- Deep merge of profile layers
- Profile assembly from three JSON layers
- Role-aware profile creation (_ensure_user_profile)
- Backward compatibility when profile_templates is absent
- System-role → domain-role fallback mapping
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from lumina.api.config import (
    _assemble_profile,
    _deep_merge,
    _ensure_user_profile,
    _SYSTEM_ROLE_TO_DOMAIN_ROLE,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


def _write_profile(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data), encoding="utf-8")


# ---------------------------------------------------------------------------
# _deep_merge tests
# ---------------------------------------------------------------------------

class TestDeepMerge:
    def test_flat_merge(self):
        base = {"a": 1, "b": 2}
        overlay = {"b": 3, "c": 4}
        result = _deep_merge(base, overlay)
        assert result == {"a": 1, "b": 3, "c": 4}

    def test_nested_merge(self):
        base = {"prefs": {"lang": "en", "style": "step"}, "val": 1}
        overlay = {"prefs": {"style": "technical", "theme": "dark"}}
        result = _deep_merge(base, overlay)
        assert result == {"prefs": {"lang": "en", "style": "technical", "theme": "dark"}, "val": 1}

    def test_list_replacement(self):
        base = {"items": [1, 2, 3]}
        overlay = {"items": [4, 5]}
        result = _deep_merge(base, overlay)
        assert result == {"items": [4, 5]}

    def test_does_not_mutate_inputs(self):
        base = {"a": {"x": 1}}
        overlay = {"a": {"y": 2}}
        _ = _deep_merge(base, overlay)
        assert base == {"a": {"x": 1}}
        assert overlay == {"a": {"y": 2}}

    def test_empty_overlay(self):
        base = {"a": 1}
        assert _deep_merge(base, {}) == {"a": 1}

    def test_empty_base(self):
        overlay = {"b": 2}
        assert _deep_merge({}, overlay) == {"b": 2}


# ---------------------------------------------------------------------------
# _assemble_profile tests
# ---------------------------------------------------------------------------

class TestAssembleProfile:
    @pytest.fixture()
    def layer_dir(self, tmp_path):
        """Create temporary JSON profile layers."""
        base = tmp_path / "base.json"
        _write_profile(base, {
            "entity_id": None,
            "domain_id": None,
            "preferences": {"language": "en"},
            "state": {},
        })

        domain_ext = tmp_path / "domain.json"
        _write_profile(domain_ext, {
            "consent": {"magic_circle_accepted": False},
            "session_history": {"total_sessions": 0},
        })

        student_role = tmp_path / "student.json"
        _write_profile(student_role, {
            "preferences": {"preferred_explanation_style": "step_by_step"},
            "learning_state": {"mastery": {"score": 0.0}, "challenge": 0.3},
        })

        teacher_role = tmp_path / "teacher.json"
        _write_profile(teacher_role, {
            "preferences": {"explanation_style": "technical"},
            "educator_state": {"assigned_students": [], "escalation_preferences": {"receive_escalations": True}},
        })

        return {
            "base": str(base),
            "domain": str(domain_ext),
            "student": str(student_role),
            "teacher": str(teacher_role),
        }

    def test_full_student_assembly(self, layer_dir):
        profile = _assemble_profile(
            layer_dir["base"], layer_dir["domain"], layer_dir["student"],
        )
        # Base fields survive
        assert profile["entity_id"] is None
        assert profile["preferences"]["language"] == "en"
        # Domain fields added
        assert profile["consent"]["magic_circle_accepted"] is False
        assert profile["session_history"]["total_sessions"] == 0
        # Role fields added
        assert profile["learning_state"]["challenge"] == 0.3
        # Preference merge
        assert profile["preferences"]["preferred_explanation_style"] == "step_by_step"

    def test_full_teacher_assembly(self, layer_dir):
        profile = _assemble_profile(
            layer_dir["base"], layer_dir["domain"], layer_dir["teacher"],
        )
        assert profile["entity_id"] is None
        assert profile["consent"]["magic_circle_accepted"] is False
        assert profile["educator_state"]["assigned_students"] == []
        assert "learning_state" not in profile
        assert profile["preferences"]["explanation_style"] == "technical"

    def test_missing_layers_are_skipped(self, layer_dir):
        # Only base, no domain or role
        profile = _assemble_profile(layer_dir["base"], None, None)
        assert profile == {
            "entity_id": None,
            "domain_id": None,
            "preferences": {"language": "en"},
            "state": {},
        }

    def test_nonexistent_path_skipped(self, layer_dir):
        profile = _assemble_profile(
            layer_dir["base"], "/nonexistent/path.json", layer_dir["student"],
        )
        # Domain extension skipped, rest is base + role
        assert "consent" not in profile
        assert profile["learning_state"]["challenge"] == 0.3


# ---------------------------------------------------------------------------
# _ensure_user_profile — role-aware creation
# ---------------------------------------------------------------------------

class TestEnsureUserProfile:
    @pytest.fixture()
    def profile_env(self, tmp_path, monkeypatch):
        """Set up a temporary profiles directory and layer files."""
        profiles_dir = tmp_path / "profiles"
        profiles_dir.mkdir()
        # Monkeypatch the _PROFILES_DIR used by config.py
        import lumina.api.config as cfg_mod
        monkeypatch.setattr(cfg_mod, "_PROFILES_DIR", profiles_dir)
        from lumina.persistence.adapter import NullPersistenceAdapter
        monkeypatch.setattr(cfg_mod, "PERSISTENCE", NullPersistenceAdapter())

        layers = tmp_path / "layers"
        layers.mkdir()

        base = layers / "base.json"
        _write_profile(base, {
            "entity_id": None, "domain_id": None, "preferences": {"language": "en"}, "state": {},
        })

        domain_ext = layers / "domain.json"
        _write_profile(domain_ext, {
            "consent": {"magic_circle_accepted": False},
            "session_history": {"total_sessions": 0},
        })

        student = layers / "student.json"
        _write_profile(student, {
            "learning_state": {"challenge": 0.3, "mastery": {"score": 0.0}},
        })

        teacher = layers / "teacher.json"
        _write_profile(teacher, {
            "educator_state": {"assigned_students": []},
        })

        admin_tmpl = layers / "admin.json"
        _write_profile(admin_tmpl, {
            "educator_state": {"assigned_students": []},
            "management_state": {"domain_overview_enabled": True},
        })

        flat_template = layers / "flat.json"
        _write_profile(flat_template, {
            "student_id": None, "domain_id": "domain/edu/algebra-level-1/v1",
            "learning_state": {"challenge": 0.3},
        })

        return {
            "profiles_dir": profiles_dir,
            "base": str(base),
            "domain": str(domain_ext),
            "student": str(student),
            "teacher": str(teacher),
            "admin": str(admin_tmpl),
            "flat_template": str(flat_template),
        }

    def test_creates_student_profile_with_layers(self, profile_env):
        runtime = {
            "base_profile_path": profile_env["base"],
            "domain_profile_extension_path": profile_env["domain"],
            "profile_templates": {
                "default": profile_env["student"],
                "student": profile_env["student"],
                "teacher": profile_env["teacher"],
            },
        }
        path = _ensure_user_profile(
            "user_001", "education",
            template_path=profile_env["flat_template"],
            runtime=runtime, domain_role="student",
        )
        profile = json.loads(Path(path).read_text(encoding="utf-8"))
        assert profile["entity_id"] is None
        assert profile["consent"]["magic_circle_accepted"] is False
        assert profile["learning_state"]["challenge"] == 0.3
        assert "educator_state" not in profile

    def test_creates_teacher_profile_with_layers(self, profile_env):
        runtime = {
            "base_profile_path": profile_env["base"],
            "domain_profile_extension_path": profile_env["domain"],
            "profile_templates": {
                "default": profile_env["student"],
                "student": profile_env["student"],
                "teacher": profile_env["teacher"],
            },
        }
        path = _ensure_user_profile(
            "user_002", "education",
            template_path=profile_env["flat_template"],
            runtime=runtime, domain_role="teacher",
        )
        profile = json.loads(Path(path).read_text(encoding="utf-8"))
        assert profile["educator_state"]["assigned_students"] == []
        assert "learning_state" not in profile
        assert profile["consent"]["magic_circle_accepted"] is False

    def test_system_role_fallback_to_teacher(self, profile_env):
        runtime = {
            "base_profile_path": profile_env["base"],
            "domain_profile_extension_path": profile_env["domain"],
            "profile_templates": {
                "default": profile_env["student"],
                "student": profile_env["student"],
                "teacher": profile_env["teacher"],
                "admin": profile_env["admin"],
            },
        }
        path = _ensure_user_profile(
            "da_001", "education",
            template_path=profile_env["flat_template"],
            runtime=runtime, domain_role=None, system_role="admin",
        )
        profile = json.loads(Path(path).read_text(encoding="utf-8"))
        # admin maps to admin profile
        assert "educator_state" in profile
        assert "management_state" in profile
        assert "learning_state" not in profile

    def test_backward_compat_flat_copy(self, profile_env):
        """Without profile_templates, initializes from the flat JSON template."""
        path = _ensure_user_profile(
            "user_flat", "education",
            template_path=profile_env["flat_template"],
        )
        profile = json.loads(Path(path).read_text(encoding="utf-8"))
        assert profile["domain_id"] == "domain/edu/algebra-level-1/v1"
        assert profile["learning_state"]["challenge"] == 0.3

    def test_existing_profile_not_overwritten(self, profile_env):
        """If profile already exists on disk, it should not be recreated."""
        runtime = {
            "base_profile_path": profile_env["base"],
            "domain_profile_extension_path": profile_env["domain"],
            "profile_templates": {
                "default": profile_env["student"],
                "student": profile_env["student"],
                "teacher": profile_env["teacher"],
            },
        }
        # First call creates profile as student
        path1 = _ensure_user_profile(
            "user_existing", "education",
            template_path=profile_env["flat_template"],
            runtime=runtime, domain_role="student",
        )
        # Second call with teacher role should NOT overwrite
        path2 = _ensure_user_profile(
            "user_existing", "education",
            template_path=profile_env["flat_template"],
            runtime=runtime, domain_role="teacher",
        )
        assert path1 == path2
        profile = json.loads(Path(path2).read_text(encoding="utf-8"))
        # Still has student fields from first creation
        assert "learning_state" in profile

    def test_default_role_when_unknown(self, profile_env):
        """Unknown domain_role falls back to 'default' template."""
        runtime = {
            "base_profile_path": profile_env["base"],
            "domain_profile_extension_path": profile_env["domain"],
            "profile_templates": {
                "default": profile_env["student"],
                "student": profile_env["student"],
                "teacher": profile_env["teacher"],
            },
        }
        path = _ensure_user_profile(
            "user_unknown", "education",
            template_path=profile_env["flat_template"],
            runtime=runtime, domain_role="observer",
        )
        profile = json.loads(Path(path).read_text(encoding="utf-8"))
        # Falls back to default (student)
        assert "learning_state" in profile

    def test_legacy_yaml_profile_requires_explicit_migration(self, profile_env):
        legacy = profile_env["profiles_dir"] / "user_legacy" / "education.yaml"
        legacy.parent.mkdir(parents=True)
        legacy.write_text("entity_id: user_legacy\n", encoding="utf-8")

        from lumina.core.profile_config import ProfileContractError

        with pytest.raises(ProfileContractError, match="migrate-profiles-to-json.py --apply"):
            _ensure_user_profile(
                "user_legacy",
                "education",
                template_path=profile_env["flat_template"],
            )

    def test_legacy_flat_yaml_profile_requires_explicit_migration(self, profile_env):
        legacy = profile_env["profiles_dir"] / "user_flat_legacy.yaml"
        legacy.write_text("entity_id: user_flat_legacy\n", encoding="utf-8")

        from lumina.core.profile_config import ProfileContractError

        with pytest.raises(ProfileContractError, match="migrate-profiles-to-json.py --apply"):
            _ensure_user_profile(
                "user_flat_legacy",
                "default",
                template_path=profile_env["flat_template"],
            )


# ---------------------------------------------------------------------------
# Integration: real domain-pack layer files
# ---------------------------------------------------------------------------

class TestRealLayerFiles:
    """Verify the actual JSON files in model-packs/ compose correctly."""

    RUNTIME_CONFIG = REPO_ROOT / "model-packs" / "template" / "cfg" / "runtime-config.json"

    def test_template_default_profile_composition(self):
        runtime = json.loads(self.RUNTIME_CONFIG.read_text(encoding="utf-8"))["runtime"]
        base_path = REPO_ROOT / runtime["base_profile_path"]
        ext_path = REPO_ROOT / runtime["domain_profile_extension_path"]
        role_path = REPO_ROOT / runtime["profile_templates"]["default"]
        for path in (base_path, ext_path, role_path):
            assert path.exists(), f"Missing profile layer: {path}"

        profile = _assemble_profile(str(base_path), str(ext_path), str(role_path))
        # Base fields
        assert "entity_id" in profile
        assert "preferences" in profile
        assert profile["preferences"]["language"] == "en"
        # Domain extension fields
        assert "consent" in profile
        assert "session_history" in profile
        # Role-specific fields, deep-merged over the base
        assert "entity_state" in profile
        assert profile["preferences"]["explanation_style"] == "standard"


# ---------------------------------------------------------------------------
# System-role mapping table coverage
# ---------------------------------------------------------------------------

class TestSystemRoleMapping:
    def test_all_system_roles_mapped(self):
        expected_roles = {"root", "admin", "super_admin", "operator", "half_operator", "user"}
        assert set(_SYSTEM_ROLE_TO_DOMAIN_ROLE.keys()) == expected_roles

    def test_authority_roles_map_to_domain_authority(self):
        for role in ("root", "admin"):
            assert _SYSTEM_ROLE_TO_DOMAIN_ROLE[role] == "admin"

    def test_support_roles_map_to_operator(self):
        assert _SYSTEM_ROLE_TO_DOMAIN_ROLE["super_admin"] == "operator"

    def test_regular_roles_map_to_generic_defaults(self):
        assert _SYSTEM_ROLE_TO_DOMAIN_ROLE["operator"] == "participant"
        assert _SYSTEM_ROLE_TO_DOMAIN_ROLE["half_operator"] == "observer"
        assert _SYSTEM_ROLE_TO_DOMAIN_ROLE["user"] == "participant"
