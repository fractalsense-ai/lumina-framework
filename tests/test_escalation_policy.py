"""Pack-declared escalation policy: routing, service level, and session effect.

Uses a neutral fixture domain so the framework behavior is proven without
any vertical pack.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from lumina.api.session import SessionContainer, _session_containers
from lumina.core import session_unlock
from lumina.orchestrator.escalation_policy import resolve_escalation
from lumina.orchestrator.system_log_writer import SystemLogWriter

_SESSION_ID = "sess-escalation-policy"

_PROFILE: dict[str, Any] = {
    "subject_id": "subject-generic",
    "member_ref": "member-7",
    "reviewer_ref": "reviewer-1",
    "backup_reviewer_ref": "reviewer-2",
    "group_ref": "group-a",
    "organization_id": "org-1",
    "site_id": "site-1",
}

_POLICY_PHYSICS: dict[str, Any] = {
    "id": "domain/fixture/ops/v1",
    "version": "1.0.0",
    "escalation_policy": {
        "default_target_role": "reviewer",
        "default_sla_minutes": 45,
        "target_actor_field": "reviewer_ref",
        "context_fields": ["group_ref", "missing_ref"],
        "session_effect": "freeze",
    },
    "escalation_triggers": [
        {
            "id": "advisory_only",
            "condition": "Low-risk deviation.",
            "target_role": "supervisor",
            "sla_minutes": 120,
            "target_actor_field": "backup_reviewer_ref",
            "session_effect": "continue",
        },
    ],
}


@pytest.fixture
def container():
    c = SessionContainer(active_domain_id="fixture")
    _session_containers[_SESSION_ID] = c
    yield c
    _session_containers.pop(_SESSION_ID, None)
    session_unlock._UNLOCK_PINS.pop(_SESSION_ID, None)


def _write(physics: dict[str, Any] | None, trigger: str, profile=None, **writer_kw):
    records: list[dict[str, Any]] = []
    writer = SystemLogWriter(
        ledger_path=Path("unused.jsonl"),
        session_id=_SESSION_ID,
        profile=dict(profile or _PROFILE),
        log_append_callback=lambda _sid, rec: records.append(rec),
        **writer_kw,
    )
    writer.write_escalation_record({"task_id": "t"}, {}, trigger, None, domain_physics=physics)
    return records


@pytest.mark.unit
def test_undeclared_policy_records_without_freezing(container) -> None:
    rec = _write({"id": "domain/fixture/ops/v1"}, "anything")[0]
    assert rec["target_role"] == "domain_authority"
    assert rec["sla_minutes"] == 30
    assert rec["session_effect"] == "continue"
    assert rec["escalation_target_id"] is None
    assert rec["escalation_context"] == {}
    assert container.frozen is False


@pytest.mark.unit
def test_policy_defaults_apply_to_unmatched_trigger_and_freeze(container) -> None:
    rec = _write(_POLICY_PHYSICS, "unlisted_trigger")[0]
    assert rec["target_role"] == "reviewer"
    assert rec["sla_minutes"] == 45
    assert rec["escalation_target_id"] == "reviewer-1"
    assert rec["escalation_context"] == {"group_ref": "group-a", "missing_ref": None}
    assert rec["session_effect"] == "freeze"
    assert container.frozen is True
    assert session_unlock.has_pending_pin(_SESSION_ID)


@pytest.mark.unit
def test_trigger_overrides_policy(container) -> None:
    rec = _write(_POLICY_PHYSICS, "advisory_only")[0]
    assert rec["target_role"] == "supervisor"
    assert rec["sla_minutes"] == 120
    assert rec["escalation_target_id"] == "reviewer-2"
    assert rec["session_effect"] == "continue"
    assert container.frozen is False


@pytest.mark.unit
@pytest.mark.parametrize(
    "physics",
    [
        {"escalation_policy": {"session_effect": "pause"}},
        {"escalation_policy": {"default_sla_minutes": True}},
        {"escalation_policy": {"context_fields": "group_ref"}},
        {"escalation_policy": ["freeze"]},
        {"escalation_triggers": [{"id": "t", "session_effect": "halt"}]},
    ],
)
def test_malformed_policy_is_rejected_before_writing(container, physics) -> None:
    with pytest.raises(ValueError, match="escalation"):
        _write(physics, "t")
    assert container.frozen is False


@pytest.mark.unit
def test_subject_id_comes_from_declared_field() -> None:
    assert _write({}, "t", subject_id_field="member_ref")[0]["actor_id"] == "member-7"


@pytest.mark.unit
def test_subject_id_has_no_vertical_fallback() -> None:
    profile = {"student_id": "legacy", "organization_id": "org-1", "site_id": "site-1"}
    assert _write({}, "t", profile=profile)[0]["actor_id"] == "unknown"


@pytest.mark.unit
def test_resolver_ignores_triggers_for_other_ids() -> None:
    resolved = resolve_escalation(_POLICY_PHYSICS, "advisory_onl", _PROFILE)
    assert resolved.target_role == "reviewer"
