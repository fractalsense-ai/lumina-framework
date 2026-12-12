"""Tests for Round 2 fixes:

Phase 1 — Profile-aware domain-info endpoint
Phase 4 — Session-close state flush to profile
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch, AsyncMock

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[1]


# ═══════════════════════════════════════════════════════════════
# Phase 1 — domain_info reads profile to resolve module
# ═══════════════════════════════════════════════════════════════


@pytest.mark.unit
class TestDomainInfoProfileAware:
    """``/api/domain-info`` should honour the user profile's ``domain_id``
    so the correct module (e.g. an advanced module) is served on initial login."""

    def _get_domain_info_handler(self):
        from lumina.api.routes.system import domain_info
        return domain_info

    @pytest.mark.anyio
    async def test_profile_domain_id_overrides_role_default(self) -> None:
        """When a profile has domain_id pointing to the advanced module,
        domain_info should return that module's physics & ui_overrides."""
        handler = self._get_domain_info_handler()

        fake_profile = {"domain_id": "domain/acme/advanced/v1"}
        fake_domain = {"id": "domain/acme/advanced/v1", "version": "1.0.0"}
        fake_manifest = {"subtitle": "Workspace"}
        adv_physics_path = "dp/advanced.json"

        runtime = {
            "domain_physics_path": "dp/default.json",
            "ui_manifest": fake_manifest,
            "ui_plugin": None,
            "module_map": {
                "domain/acme/general/v1": {
                    "domain_physics_path": "dp/general.json",
                    "ui_overrides": {"subtitle": "Commons"},
                },
                "domain/acme/advanced/v1": {
                    "domain_physics_path": adv_physics_path,
                    "ui_overrides": {"subtitle": "Advanced"},
                },
            },
            "role_to_default_module": {"member": "domain/acme/general/v1"},
        }
        user = {"sub": "member1", "role": "user", "domain_roles": {}}
        profile_path = MagicMock()
        profile_path.exists.return_value = True

        with (
            patch("lumina.api.routes.system._cfg") as mock_cfg,
            patch("lumina.api.routes.system.get_current_user", new_callable=AsyncMock, return_value=user),
            patch("lumina.api.routes.system._resolve_role_layout", return_value={}),
            patch("lumina.api.config._resolve_user_profile_path", return_value=profile_path) as mock_resolve,
        ):
            mock_cfg.DOMAIN_REGISTRY.resolve_domain_id.return_value = "acme"
            mock_cfg.DOMAIN_REGISTRY.get_runtime_context.return_value = runtime
            mock_cfg.PERSISTENCE.load_domain_physics.return_value = fake_domain
            mock_cfg.PERSISTENCE.load_subject_profile.return_value = fake_profile

            result = await handler(domain_id=None, credentials=None)

        assert result["domain_id"] == "domain/acme/advanced/v1"
        assert result["ui_manifest"]["subtitle"] == "Advanced"
        # Verify physics were loaded from the advanced module path
        mock_cfg.PERSISTENCE.load_domain_physics.assert_called_once_with(adv_physics_path)

    @pytest.mark.anyio
    async def test_no_profile_falls_back_to_role_default(self) -> None:
        """When the user has no profile file, role-based routing is used."""
        handler = self._get_domain_info_handler()

        fake_domain = {"id": "domain/acme/general/v1", "version": "1.0.0"}
        runtime = {
            "domain_physics_path": "dp/default.json",
            "ui_manifest": {
                "system_role_to_domain_role": {
                    "root": "admin",
                    "admin": "admin",
                    "super_admin": "lead",
                    "operator": "member",
                    "half_operator": "member",
                    "user": "member",
                },
            },
            "ui_plugin": None,
            "module_map": {
                "domain/acme/general/v1": {
                    "domain_physics_path": "dp/general.json",
                    "ui_overrides": {"subtitle": "Commons"},
                },
            },
            "role_to_default_module": {"member": "domain/acme/general/v1"},
        }
        user = {"sub": "member1", "role": "user", "domain_roles": {}}
        profile_path = MagicMock()
        profile_path.exists.return_value = False

        with (
            patch("lumina.api.routes.system._cfg") as mock_cfg,
            patch("lumina.api.routes.system.get_current_user", new_callable=AsyncMock, return_value=user),
            patch("lumina.api.routes.system._resolve_role_layout", return_value={}),
            patch("lumina.api.config._resolve_user_profile_path", return_value=profile_path),
        ):
            mock_cfg.DOMAIN_REGISTRY.resolve_domain_id.return_value = "acme"
            mock_cfg.DOMAIN_REGISTRY.get_runtime_context.return_value = runtime
            mock_cfg.PERSISTENCE.load_domain_physics.return_value = fake_domain

            result = await handler(domain_id=None, credentials=None)

        assert result["ui_manifest"]["subtitle"] == "Commons"


# ═══════════════════════════════════════════════════════════════
# Phase 4 — Session-close state flush
# ═══════════════════════════════════════════════════════════════


@pytest.mark.unit
class TestSessionCloseStateFlush:
    """_close_session should invoke the profile serializer to flush
    final orchestrator state before dropping the session container."""

    def test_close_session_flushes_profile(self) -> None:
        from lumina.api.session import _close_session, _session_containers, SessionContainer, DomainContext
        from unittest.mock import MagicMock, patch

        flushed = {}

        def fake_serializer(orch_state, profile_data, module_key):
            profile_data["flushed_state"] = dict(orch_state)
            profile_data["flushed_module"] = module_key
            flushed["called"] = True
            return profile_data

        orch = MagicMock()
        orch.state = {"progress": 0.8, "stage": "stage_2"}
        orch.domain = {}
        orch.get_standing_order_attempts.return_value = {}

        ctx = DomainContext(
            orchestrator=orch,
            task_spec={"task_id": "t1"},
            current_task={},
            turn_count=5,
            domain_id="acme",
            task_presented_at=0.0,
            subject_profile_path="/fake/profile.yaml",
            module_key="domain/acme/advanced/v1",
        )

        container = SessionContainer(active_domain_id="acme", user={"sub": "member1", "role": "user"})
        container.contexts["acme"] = ctx
        _session_containers["test-close-flush"] = container

        runtime = {
            "module_map": {
                "domain/acme/advanced/v1": {
                    "profile_serializer_fn": fake_serializer,
                },
            },
            "profile_serializer_fn": None,
        }

        saved_data = {}

        with patch("lumina.api.session._cfg") as mock_cfg:
            mock_cfg.DOMAIN_REGISTRY.get_runtime_context.return_value = runtime
            mock_cfg.PERSISTENCE.load_subject_profile.return_value = {"learning_state": {}}
            mock_cfg.PERSISTENCE.save_subject_profile.side_effect = lambda path, data: saved_data.update({"path": path, "data": data})
            mock_cfg.PERSISTENCE.append_log_record = MagicMock()
            mock_cfg.PERSISTENCE.get_domain_ledger_path.return_value = "/fake/ledger"

            _close_session("test-close-flush", actor_id="member1", actor_role="member")

        assert flushed.get("called") is True
        assert saved_data["data"]["flushed_module"] == "domain/acme/advanced/v1"
        assert "test-close-flush" not in _session_containers

    def test_close_session_graceful_without_serializer(self) -> None:
        """When no profile_serializer_fn exists, fallback to dict copy."""
        from lumina.api.session import _close_session, _session_containers, SessionContainer, DomainContext

        orch = MagicMock()
        orch.state = {"key": "value"}
        orch.domain = {}
        orch.get_standing_order_attempts.return_value = {}

        ctx = DomainContext(
            orchestrator=orch,
            task_spec={},
            current_task={},
            turn_count=1,
            domain_id="acme",
            task_presented_at=0.0,
            subject_profile_path="/fake/profile.yaml",
            module_key="domain/acme/advanced/v1",
        )

        container = SessionContainer(active_domain_id="acme", user={"sub": "m1", "role": "user"})
        container.contexts["acme"] = ctx
        _session_containers["test-close-no-ser"] = container

        runtime = {"module_map": {}, "profile_serializer_fn": None}

        saved = {}

        with patch("lumina.api.session._cfg") as mock_cfg:
            mock_cfg.DOMAIN_REGISTRY.get_runtime_context.return_value = runtime
            mock_cfg.PERSISTENCE.load_subject_profile.return_value = {}
            mock_cfg.PERSISTENCE.save_subject_profile.side_effect = lambda p, d: saved.update(d)
            mock_cfg.PERSISTENCE.append_log_record = MagicMock()
            mock_cfg.PERSISTENCE.get_domain_ledger_path.return_value = "/fake"

            _close_session("test-close-no-ser", actor_id="m1", actor_role="member")

        assert saved.get("session_state") == {"key": "value"}
        assert "test-close-no-ser" not in _session_containers
