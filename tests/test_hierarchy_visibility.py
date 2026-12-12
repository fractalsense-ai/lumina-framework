"""Tests for hierarchy-based visibility in list_users.

Uses a neutral four-level role fixture
(``tests/fixtures/role-hierarchy/domain-physics.json``):
supervisor (0), lead (1), associate (2), member (3).

Covers:
- Members (level 3) see levels 1-2 only, with user_id stripped
- Associates (level 2) see levels 1 and 3
- Leads (level 1) see everyone in the domain
- DA sees everyone in governed modules (unchanged)
- Root sees everyone in domain (unchanged)
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[1]
_DOMAIN = "acme"
_ROLE_PHYSICS = "tests/fixtures/role-hierarchy/domain-physics.json"
_MODULES = ["supervision", "leads", "associates", "floor"]


# ── Fixtures ──────────────────────────────────────────────────

def _mock_cfg(users: list[dict[str, Any]] | None = None) -> MagicMock:
    """Return a mock _cfg with PERSISTENCE and DOMAIN_REGISTRY."""
    cfg = MagicMock()
    cfg.PERSISTENCE.list_users.return_value = users or []
    cfg.PERSISTENCE.get_log_ledger_path.return_value = "/tmp/ledger.json"
    cfg.PERSISTENCE.append_log_record.return_value = None
    cfg.DOMAIN_REGISTRY.resolve_domain_id.return_value = _DOMAIN
    cfg.DOMAIN_REGISTRY.list_modules_for_domain.return_value = [
        {"module_id": m, "domain_id": _DOMAIN, "domain_physics_path": _ROLE_PHYSICS}
        for m in _MODULES
    ]
    cfg.DOMAIN_REGISTRY._repo_root = str(_REPO_ROOT)
    cfg.DOMAIN_REGISTRY._domains = {_DOMAIN: {}}
    return cfg


def _make_user(
    user_id: str,
    role: str = "user",
    domain_roles: dict[str, str] | None = None,
    governed_modules: list[str] | None = None,
    active: bool = True,
) -> dict[str, Any]:
    return {
        "user_id": user_id,
        "username": user_id,
        "role": role,
        "domain_roles": domain_roles or {},
        "governed_modules": governed_modules or [],
        "active": active,
    }


_DA = _make_user("da1", role="admin", governed_modules=list(_MODULES))
_LEAD = _make_user("lead1", domain_roles={"leads": "lead"})
_ASSOC = _make_user("assoc1", domain_roles={"associates": "associate"})
_MEMBER = _make_user("member1", domain_roles={"floor": "member"})
_MEMBER2 = _make_user("member2", domain_roles={"floor": "member"})
_ROOT = _make_user("root1", role="root")
_ALL_USERS = [_DA, _LEAD, _ASSOC, _MEMBER, _MEMBER2, _ROOT]

# Users with domain presence (root has no domain_roles/governed_modules)
_DOMAIN_USERS = [_DA, _LEAD, _ASSOC, _MEMBER, _MEMBER2]


def _caller(
    sub: str,
    role: str,
    domain_roles: dict[str, str] | None = None,
    governed_modules: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "sub": sub,
        "role": role,
        "domain_roles": domain_roles or {},
        "governed_modules": governed_modules or [],
    }


def _exec_list_users(
    user_data: dict[str, Any],
    params: dict[str, Any] | None = None,
) -> dict[str, Any]:
    from lumina.api.routes.admin import _execute_admin_operation
    parsed = {
        "operation": "list_users",
        "target": "",
        "params": params if params is not None else {"domain_id": _DOMAIN},
    }
    return asyncio.run(_execute_admin_operation(user_data, parsed, "list users"))


# ─────────────────────────────────────────────────────────────
# Hierarchy visibility tests
# ─────────────────────────────────────────────────────────────

@pytest.mark.unit
class TestHierarchyVisibility:
    """Hierarchy-level filtering for list_users in a pack domain."""

    def test_member_sees_levels_one_and_two_only(self) -> None:
        cfg = _mock_cfg(_ALL_USERS)
        caller = _caller("member1", "user", domain_roles={"floor": "member"})
        with patch("lumina.api.routes.admin._cfg", cfg), \
             patch("lumina.api.governance._cfg", cfg):
            result = _exec_list_users(caller)
        usernames = {u["username"] for u in result["users"]}
        # Member (level 3) sees lead (level 1) and associate (level 2) only
        assert "lead1" in usernames
        assert "assoc1" in usernames
        assert "da1" not in usernames
        assert "member2" not in usernames
        assert "member1" not in usernames  # own record excluded
        assert "root1" not in usernames

    def test_member_user_id_stripped(self) -> None:
        cfg = _mock_cfg(_ALL_USERS)
        caller = _caller("member1", "user", domain_roles={"floor": "member"})
        with patch("lumina.api.routes.admin._cfg", cfg), \
             patch("lumina.api.governance._cfg", cfg):
            result = _exec_list_users(caller)
        for u in result["users"]:
            assert "user_id" not in u, f"user_id should be stripped for members, found in {u}"

    def test_associate_sees_levels_one_and_three(self) -> None:
        cfg = _mock_cfg(_ALL_USERS)
        caller = _caller("assoc1", "user", domain_roles={"associates": "associate"})
        with patch("lumina.api.routes.admin._cfg", cfg), \
             patch("lumina.api.governance._cfg", cfg):
            result = _exec_list_users(caller)
        usernames = {u["username"] for u in result["users"]}
        # Associate (level 2) sees lead (level 1) and members (level 3)
        assert "lead1" in usernames
        assert "member1" in usernames
        assert "member2" in usernames
        assert "da1" not in usernames
        assert "assoc1" not in usernames  # own record excluded

    def test_lead_sees_everyone_in_domain(self) -> None:
        cfg = _mock_cfg(_ALL_USERS)
        caller = _caller("lead1", "user", domain_roles={"leads": "lead"})
        with patch("lumina.api.routes.admin._cfg", cfg), \
             patch("lumina.api.governance._cfg", cfg):
            result = _exec_list_users(caller)
        usernames = {u["username"] for u in result["users"]}
        # Lead (level 1) sees DA, associates, and members
        assert "da1" in usernames
        assert "assoc1" in usernames
        assert "member1" in usernames
        assert "member2" in usernames
        assert "lead1" not in usernames  # own record excluded

    def test_da_sees_all_governed(self) -> None:
        cfg = _mock_cfg(_ALL_USERS)
        caller = _caller(
            "da1", "admin",
            governed_modules=list(_MODULES),
        )
        with patch("lumina.api.routes.admin._cfg", cfg), \
             patch("lumina.api.governance._cfg", cfg), \
             patch("lumina.api.routes.admin.can_govern_domain", return_value=True):
            result = _exec_list_users(caller)
        # DA should see everyone in governed modules (hierarchy filter doesn't apply)
        assert result["count"] >= 4  # at least lead, associate, member1, member2

    def test_root_sees_all_domain_users(self) -> None:
        """Root sees all users with domain presence (root user record
        itself has no domain_roles, so it's excluded by the domain filter)."""
        cfg = _mock_cfg(_ALL_USERS)
        caller = _caller("root1", "root")
        with patch("lumina.api.routes.admin._cfg", cfg), \
             patch("lumina.api.governance._cfg", cfg):
            result = _exec_list_users(caller)
        assert result["count"] == len(_DOMAIN_USERS)

    def test_lead_user_id_not_stripped(self) -> None:
        cfg = _mock_cfg(_ALL_USERS)
        caller = _caller("lead1", "user", domain_roles={"leads": "lead"})
        with patch("lumina.api.routes.admin._cfg", cfg), \
             patch("lumina.api.governance._cfg", cfg):
            result = _exec_list_users(caller)
        # Leads see user_id (not stripped)
        for u in result["users"]:
            assert "user_id" in u

    def test_no_domain_id_skips_hierarchy_filter(self) -> None:
        """When no domain_id is provided and caller is a regular user,
        hierarchy filter does not activate — all users are returned."""
        cfg = _mock_cfg(_ALL_USERS)
        caller = _caller("member1", "user", domain_roles={"floor": "member"})
        with patch("lumina.api.routes.admin._cfg", cfg), \
             patch("lumina.api.governance._cfg", cfg):
            result = _exec_list_users(caller, params={"role": ""})
        # No domain_id → hierarchy filter doesn't activate → sees all users
        assert result["count"] == len(_ALL_USERS)
