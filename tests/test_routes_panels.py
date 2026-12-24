"""Tests for panel route endpoints: GET and PATCH generic panels."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from lumina.auth import auth
from lumina.persistence.adapter import NullPersistenceAdapter
from lumina.core.domain_registry import DomainRegistry
from lumina.core.runtime_loader import load_runtime_context
from lumina.core.yaml_loader import load_yaml as _load_yaml

_REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_api_module():
    module_path = _REPO_ROOT / "src" / "lumina" / "api" / "server.py"
    module_name = "lumina.api.server"
    spec = importlib.util.spec_from_file_location(module_name, str(module_path))
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load lumina-api-server module")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def api_module(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("LUMINA_RUNTIME_CONFIG_PATH", "model-packs/system/cfg/runtime-config.json")
    monkeypatch.delenv("LUMINA_DOMAIN_REGISTRY_PATH", raising=False)
    mod = _load_api_module()
    mod.DOMAIN_REGISTRY = DomainRegistry(
        repo_root=_REPO_ROOT,
        single_config_path="model-packs/system/cfg/runtime-config.json",
        load_runtime_context_fn=load_runtime_context,
    )
    mod.PERSISTENCE = NullPersistenceAdapter()
    mod.BOOTSTRAP_MODE = True
    mod._session_containers.clear()
    mod._STAGED_COMMANDS.clear()
    monkeypatch.setattr(auth, "JWT_SECRET", "test-secret-panels")
    mod.PERSISTENCE.load_subject_profile = _load_yaml
    return mod


@pytest.fixture
def client(api_module):
    return TestClient(api_module.app)


def _register_root(client: TestClient) -> str:
    resp = client.post(
        "/api/auth/register",
        json={"username": "admin", "password": "test-pass-123", "role": "user"},
    )
    assert resp.status_code == 200
    return resp.json()["access_token"]


def _register_user(client: TestClient, username: str = "regular", role: str = "user") -> dict:
    resp = client.post(
        "/api/auth/register",
        json={"username": username, "password": "test-pass-123", "role": role},
    )
    assert resp.status_code == 200
    return resp.json()


def _auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _fake_layout_with_panels(panels: list[dict[str, Any]], domain_id: str = "system"):
    """Return a mock for _resolve_caller_layout returning the given panels."""
    layout = {"sidebar_panels": panels, "capabilities": []}

    def _resolver(user_data):
        return layout, panels, domain_id

    return _resolver


# ─────────────────────────────────────────────────────────────
# GET /api/panels/{panel_id}
# ─────────────────────────────────────────────────────────────


@pytest.mark.integration
class TestGetPanelData:
    def test_self_profile_panel(self, client: TestClient) -> None:
        root_token = _register_root(client)
        panels = [{"id": "my_profile", "data_source": "self_profile"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ):
            resp = client.get(
                "/api/panels/my_profile",
                headers=_auth_header(root_token),
            )
        assert resp.status_code == 200
        body = resp.json()
        assert body["panel"] == "my_profile"
        assert "user_id" in body

    def test_self_modules_panel(self, client: TestClient) -> None:
        root_token = _register_root(client)
        panels = [{"id": "modules", "data_source": "self_modules"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ):
            resp = client.get(
                "/api/panels/modules",
                headers=_auth_header(root_token),
            )
        assert resp.status_code == 200
        body = resp.json()
        assert body["panel"] == "modules"
        assert "modules" in body

    def test_self_modules_copies_only_declared_summary_fields(self) -> None:
        import asyncio

        from lumina.api.routes import panels as panels_mod

        profile = {"modules": {"domain/tmpl/example-module/v1": {
            "turn_count": 4, "progress": 0.5, "checklist": {"a": 1}, "private": "x",
        }}}
        pcfg = {"id": "modules", "summary_fields": ["progress", "checklist"]}
        with patch.object(panels_mod._cfg, "PERSISTENCE") as persistence:
            persistence.get_user.return_value = {}
            body = asyncio.run(panels_mod._resolve_self_modules({"sub": "u1"}, profile, pcfg))
        (entry,) = body["modules"]
        assert entry["turn_count"] == 4
        assert entry["progress"] == 0.5
        assert entry["checklist"] == "present"
        assert "private" not in entry

    def test_self_preferences_panel(self, client: TestClient) -> None:
        root_token = _register_root(client)
        panels = [{"id": "prefs", "data_source": "self_preferences"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ):
            resp = client.get(
                "/api/panels/prefs",
                headers=_auth_header(root_token),
            )
        assert resp.status_code == 200
        body = resp.json()
        assert body["panel"] == "prefs"
        assert "preferences" in body

    def test_empty_queue_panel(self, client: TestClient) -> None:
        root_token = _register_root(client)
        panels = [{"id": "queue", "data_source": "empty_queue"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ):
            resp = client.get(
                "/api/panels/queue",
                headers=_auth_header(root_token),
            )
        assert resp.status_code == 200
        body = resp.json()
        assert body["panel"] == "queue"
        assert body["items"] == []

    def test_panel_not_in_layout_returns_404(self, client: TestClient) -> None:
        root_token = _register_root(client)
        panels = [{"id": "other", "data_source": "self_profile"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ):
            resp = client.get(
                "/api/panels/nonexistent",
                headers=_auth_header(root_token),
            )
        assert resp.status_code == 404

    def test_unknown_data_source_returns_404(self, client: TestClient) -> None:
        root_token = _register_root(client)
        panels = [{"id": "bad", "data_source": "totally_unknown"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ):
            resp = client.get(
                "/api/panels/bad",
                headers=_auth_header(root_token),
            )
        assert resp.status_code == 404

    def test_unauthenticated_rejected(self, client: TestClient) -> None:
        resp = client.get("/api/panels/any")
        assert resp.status_code == 401

    def test_governed_modules_panel(self, client: TestClient) -> None:
        root_token = _register_root(client)
        panels = [{"id": "gov", "data_source": "governed_modules"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ):
            resp = client.get(
                "/api/panels/gov",
                headers=_auth_header(root_token),
            )
        assert resp.status_code == 200
        assert "governed_modules" in resp.json()

    def test_notification_settings_panel(self, client: TestClient) -> None:
        root_token = _register_root(client)
        panels = [
            {"id": "notifs", "data_source": "notification_settings", "source_path": "notification_preferences"},
        ]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ):
            resp = client.get(
                "/api/panels/notifs",
                headers=_auth_header(root_token),
            )
        assert resp.status_code == 200
        body = resp.json()
        assert body["panel"] == "notifs"
        assert "preferences" in body


# ─────────────────────────────────────────────────────────────
# PATCH /api/panels/{panel_id}
# ─────────────────────────────────────────────────────────────


@pytest.mark.integration
class TestUpdatePanelData:
    def test_update_self_preferences(self, client: TestClient) -> None:
        root_token = _register_root(client)
        panels = [{"id": "prefs", "data_source": "self_preferences"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ):
            resp = client.patch(
                "/api/panels/prefs",
                json={"updates": {"theme": "dark"}},
                headers=_auth_header(root_token),
            )
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "updated"
        assert "theme" in body["updated_fields"]

    def test_patch_non_preference_panel_rejected(self, client: TestClient) -> None:
        root_token = _register_root(client)
        panels = [{"id": "profile", "data_source": "self_profile"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ):
            resp = client.patch(
                "/api/panels/profile",
                json={"updates": {"name": "test"}},
                headers=_auth_header(root_token),
            )
        assert resp.status_code == 405

    def test_patch_panel_not_in_layout(self, client: TestClient) -> None:
        root_token = _register_root(client)
        panels = [{"id": "other", "data_source": "self_preferences"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ):
            resp = client.patch(
                "/api/panels/missing",
                json={"updates": {"key": "val"}},
                headers=_auth_header(root_token),
            )
        assert resp.status_code == 404

    def test_patch_empty_body_rejected(self, client: TestClient) -> None:
        root_token = _register_root(client)
        panels = [{"id": "prefs", "data_source": "self_preferences"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ):
            resp = client.patch(
                "/api/panels/prefs",
                json={},
                headers=_auth_header(root_token),
            )
        assert resp.status_code == 422

    def test_unauthenticated_rejected(self, client: TestClient) -> None:
        resp = client.patch("/api/panels/any", json={"updates": {"x": 1}})
        assert resp.status_code == 401


@pytest.mark.integration
class TestUnmigratedYamlProfiles:
    def test_get_reports_migration_instead_of_empty_profile(
        self, client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        import lumina.api.config as cfg

        monkeypatch.setattr(cfg, "_PROFILES_DIR", tmp_path)
        user = _register_user(client)
        legacy = tmp_path / user["user_id"] / "system.yaml"
        legacy.parent.mkdir()
        legacy.write_text("preferences: {theme: dark}\n", encoding="utf-8")
        panels = [{"id": "prefs", "data_source": "self_preferences"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels, domain_id="system"),
        ):
            resp = client.get("/api/panels/prefs", headers=_auth_header(user["access_token"]))
        assert resp.status_code == 409
        assert "migrate-profiles-to-json.py" in resp.json()["detail"]

    def test_patch_does_not_shadow_flat_legacy_profile(
        self, client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        import lumina.api.config as cfg

        monkeypatch.setattr(cfg, "_PROFILES_DIR", tmp_path)
        user = _register_user(client)
        (tmp_path / f"{user['user_id']}.yaml").write_text("preferences: {}\n", encoding="utf-8")
        panels = [{"id": "prefs", "data_source": "self_preferences"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels, domain_id=""),
        ):
            resp = client.patch(
                "/api/panels/prefs",
                json={"updates": {"theme": "dark"}},
                headers=_auth_header(user["access_token"]),
            )
        assert resp.status_code == 409
        assert not (tmp_path / user["user_id"] / "default.json").exists()

    def test_get_reports_migration_from_filesystem_key_lookup(
        self, client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        import lumina.api.config as cfg
        from lumina.persistence.filesystem import FilesystemPersistenceAdapter

        user = _register_user(client)
        fs = FilesystemPersistenceAdapter(repo_root=tmp_path, log_dir=tmp_path / "logs")
        monkeypatch.setattr(cfg.PERSISTENCE, "load_profile", fs.load_profile)
        legacy = tmp_path / "data" / "profiles" / user["user_id"] / "system.yaml"
        legacy.parent.mkdir(parents=True)
        legacy.write_text("preferences: {theme: dark}\n", encoding="utf-8")
        panels = [{"id": "prefs", "data_source": "self_preferences"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels, domain_id="system"),
        ):
            resp = client.get("/api/panels/prefs", headers=_auth_header(user["access_token"]))
        assert resp.status_code == 409
        assert "migrate-profiles-to-json.py" in resp.json()["detail"]


# ─────────────────────────────────────────────────────────────
# DA Panel Resolvers (multi-domain)
# ─────────────────────────────────────────────────────────────

@pytest.fixture
def multi_domain_module(monkeypatch: pytest.MonkeyPatch):
    """Fixture using multi-domain registry so list_domains() works for DA tests."""
    monkeypatch.setenv("LUMINA_RUNTIME_CONFIG_PATH", "model-packs/system/cfg/runtime-config.json")
    monkeypatch.delenv("LUMINA_DOMAIN_REGISTRY_PATH", raising=False)
    mod = _load_api_module()
    mod.PERSISTENCE = NullPersistenceAdapter()
    mod.BOOTSTRAP_MODE = True
    mod._session_containers.clear()
    mod._STAGED_COMMANDS.clear()
    monkeypatch.setattr(auth, "JWT_SECRET", "test-secret-panels-da")
    mod.PERSISTENCE.load_subject_profile = _load_yaml

    from lumina.api import config as _cfg
    registry = DomainRegistry(
        repo_root=_REPO_ROOT,
        registry_path=str(_REPO_ROOT / "tests" / "fixtures" / "multi-domain-registry.json"),
        load_runtime_context_fn=load_runtime_context,
    )
    # Unrestricted DAs resolve to their default domain; use the template
    # domain so module-centric panels have modules to report.
    monkeypatch.setattr(registry, "resolve_default_for_user", lambda _user: "template")
    monkeypatch.setattr(_cfg, "DOMAIN_REGISTRY", registry)
    return mod


@pytest.fixture
def md_client(multi_domain_module):
    return TestClient(multi_domain_module.app)


def _register_da(client: TestClient, username: str = "da_user") -> dict:
    resp = client.post(
        "/api/auth/register",
        json={"username": username, "password": "test-pass-123", "role": "admin"},
    )
    assert resp.status_code == 200
    return resp.json()


def _fake_users_with_staff():
    """Return a list_users substitute with staff (framework tier roles) and members."""
    return [
        {"user_id": "sv1", "username": "supervisor1", "display_name": "Supervisor One",
         "role": "user", "domain_roles": {"domain/tmpl/example-module/v1": "supervisor"}},
        {"user_id": "e1", "username": "employee1", "display_name": "Employee One",
         "role": "user", "domain_roles": {"domain/tmpl/example-module/v1": "employee"}},
        {"user_id": "da_sys", "username": "da_sys", "display_name": "DA System",
         "role": "admin", "governed_modules": [], "domain_roles": {}},
        {"user_id": "m1", "username": "member1", "display_name": "Member One",
         "role": "user", "domain_roles": {"domain/tmpl/example-module/v1": "user_member"}},
        {"user_id": "m2", "username": "member2", "display_name": "Member Two",
         "role": "user", "domain_roles": {"domain/tmpl/example-module/v1": "user_member"}},
    ]


@pytest.mark.integration
class TestDAPanelData:
    """DA-specific panel resolver tests (multi-domain mode)."""

    def test_domain_overview_da_module_centric(self, md_client: TestClient) -> None:
        """Unrestricted DA gets module_count, active_members, active_staff."""
        _register_root(md_client)  # consume bootstrap slot
        da = _register_da(md_client)
        panels = [{"id": "overview", "data_source": "domain_overview"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ), patch(
            "lumina.api.routes.panels._cfg.PERSISTENCE.list_users",
            return_value=_fake_users_with_staff(),
        ):
            resp = md_client.get(
                "/api/panels/overview",
                headers=_auth_header(da["access_token"]),
            )
        assert resp.status_code == 200
        body = resp.json()
        assert "module_count" in body
        assert body["module_count"] > 0
        assert "modules" in body
        assert "active_members" in body
        assert "active_staff" in body
        # Should NOT have domain_count (that's root-only)
        assert "domain_count" not in body

    def test_domain_overview_da_counts_members_and_staff(self, md_client: TestClient) -> None:
        """DA overview counts members and staff using framework tier defaults."""
        _register_root(md_client)
        da = _register_da(md_client, username="da_counter")
        panels = [{"id": "overview", "data_source": "domain_overview"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ), patch(
            "lumina.api.routes.panels._cfg.PERSISTENCE.list_users",
            return_value=_fake_users_with_staff(),
        ):
            resp = md_client.get(
                "/api/panels/overview",
                headers=_auth_header(da["access_token"]),
            )
        body = resp.json()
        assert body["active_members"] == 2  # m1 + m2
        # Staff: supervisor (sv1) + employee (e1) + system-role DA (da_sys)
        assert body["active_staff"] == 3

    def test_domain_overview_pack_declared_roles(self, md_client: TestClient) -> None:
        """Panel config ``member_roles``/``staff_roles`` override tier defaults."""
        _register_root(md_client)
        da = _register_da(md_client, username="da_custom_roles")
        panels = [{
            "id": "overview", "data_source": "domain_overview",
            "member_roles": ["user_member", "employee"], "staff_roles": ["supervisor"],
        }]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ), patch(
            "lumina.api.routes.panels._cfg.PERSISTENCE.list_users",
            return_value=_fake_users_with_staff(),
        ):
            resp = md_client.get(
                "/api/panels/overview",
                headers=_auth_header(da["access_token"]),
            )
        body = resp.json()
        assert body["active_members"] == 3  # m1 + m2 + e1
        assert body["active_staff"] == 2  # sv1 + system-role DA

    def test_domain_overview_root_domain_centric(self, md_client: TestClient) -> None:
        """Root user still gets domain_count/domains (not module_count)."""
        root_token = _register_root(md_client)
        panels = [{"id": "overview", "data_source": "domain_overview"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ):
            resp = md_client.get(
                "/api/panels/overview",
                headers=_auth_header(root_token),
            )
        assert resp.status_code == 200
        body = resp.json()
        assert "domain_count" in body
        assert "domains" in body
        assert "module_count" not in body

    def test_module_directory_da_nonempty(self, md_client: TestClient) -> None:
        """Unrestricted DA sees modules from every registered domain."""
        _register_root(md_client)
        da = _register_da(md_client, username="da_mods")
        panels = [{"id": "mod_dir", "data_source": "module_directory"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ):
            resp = md_client.get(
                "/api/panels/mod_dir",
                headers=_auth_header(da["access_token"]),
            )
        assert resp.status_code == 200
        body = resp.json()
        assert len(body["modules"]) > 0
        assert {m["domain_id"] for m in body["modules"]} <= {"system", "template"}
        assert {"domain_id": "template", "module_id": "domain/tmpl/example-module/v1"} in body["modules"]

    def test_staff_directory_da_includes_all_roles(self, md_client: TestClient) -> None:
        """Staff directory returns tier-default staff roles and domain authorities."""
        _register_root(md_client)
        da = _register_da(md_client, username="da_staff")
        panels = [{"id": "staff", "data_source": "staff_directory"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ), patch(
            "lumina.api.routes.panels._cfg.PERSISTENCE.list_users",
            return_value=_fake_users_with_staff(),
        ):
            resp = md_client.get(
                "/api/panels/staff",
                headers=_auth_header(da["access_token"]),
            )
        assert resp.status_code == 200
        body = resp.json()
        staff = body["staff"]
        roles = {s["domain_role"] for s in staff}
        assert "supervisor" in roles
        assert "employee" in roles
        assert "admin" in roles
        # Members should NOT appear in the staff directory
        names = {s["display_name"] for s in staff}
        assert "Member One" not in names
        assert "Member Two" not in names

    def test_staff_directory_da_excludes_members(self, md_client: TestClient) -> None:
        """Staff directory never includes member-role users."""
        _register_root(md_client)
        da = _register_da(md_client, username="da_no_members")
        panels = [{"id": "staff", "data_source": "staff_directory"}]
        with patch(
            "lumina.api.routes.panels._resolve_caller_layout",
            _fake_layout_with_panels(panels),
        ), patch(
            "lumina.api.routes.panels._cfg.PERSISTENCE.list_users",
            return_value=_fake_users_with_staff(),
        ):
            resp = md_client.get(
                "/api/panels/staff",
                headers=_auth_header(da["access_token"]),
            )
        body = resp.json()
        for s in body["staff"]:
            assert s["domain_role"] != "user_member"
