"""
escalation_policy.py — resolve a pack-declared escalation policy.

Escalation is the failure branch of an operational contract.  Domain
physics declares who receives an escalation, how the recipient is
resolved from the subject profile, the service level, and the effect on
the session.  The core only validates and applies that declaration.

Domain physics shape (all keys optional)::

    escalation_policy:
      default_target_role: domain_authority
      default_sla_minutes: 30
      target_actor_field: assigned_reviewer_id   # profile field naming the recipient
      context_fields: [assigned_group_id]        # profile fields copied into the record
      session_effect: continue                   # continue | freeze

    escalation_triggers:
      - id: some_trigger
        target_role: ...          # overrides default_target_role
        sla_minutes: ...          # overrides default_sla_minutes
        target_actor_field: ...   # overrides the policy field
        session_effect: ...       # overrides the policy effect

Without a declaration the framework records the escalation for the
``domain_authority`` role and leaves the session running.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping

SESSION_EFFECTS: tuple[str, ...] = ("continue", "freeze")

DEFAULT_TARGET_ROLE = "domain_authority"
DEFAULT_SLA_MINUTES = 30
DEFAULT_SESSION_EFFECT = "continue"


@dataclass(frozen=True)
class ResolvedEscalation:
    """Fully resolved escalation routing for one trigger."""

    target_role: str
    sla_minutes: int
    target_actor_id: str | None
    session_effect: str
    context: dict[str, Any] = field(default_factory=dict)


def _require_str(value: Any, key: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"escalation policy '{key}' must be a non-empty string")
    return value


def _require_sla(value: Any, key: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"escalation policy '{key}' must be a non-negative integer")
    return value


def _require_effect(value: Any, key: str) -> str:
    if value not in SESSION_EFFECTS:
        raise ValueError(
            f"escalation policy '{key}' must be one of {list(SESSION_EFFECTS)}; got {value!r}"
        )
    return value


def resolve_escalation(
    domain_physics: Mapping[str, Any] | None,
    trigger: str,
    profile: Mapping[str, Any] | None,
) -> ResolvedEscalation:
    """Resolve routing for *trigger* from domain physics and the subject profile.

    Raises:
        ValueError: when the declared policy or matching trigger is malformed.
    """
    physics = domain_physics or {}
    subject = profile or {}

    policy = physics.get("escalation_policy") or {}
    if not isinstance(policy, Mapping):
        raise ValueError("escalation_policy must be a mapping")

    target_role = DEFAULT_TARGET_ROLE
    sla_minutes = DEFAULT_SLA_MINUTES
    session_effect = DEFAULT_SESSION_EFFECT
    target_actor_field: str | None = None
    context_fields: list[str] = []

    if "default_target_role" in policy:
        target_role = _require_str(policy["default_target_role"], "default_target_role")
    if "default_sla_minutes" in policy:
        sla_minutes = _require_sla(policy["default_sla_minutes"], "default_sla_minutes")
    if "session_effect" in policy:
        session_effect = _require_effect(policy["session_effect"], "session_effect")
    if "target_actor_field" in policy:
        target_actor_field = _require_str(policy["target_actor_field"], "target_actor_field")
    if "context_fields" in policy:
        raw_fields = policy["context_fields"]
        if not isinstance(raw_fields, list):
            raise ValueError("escalation policy 'context_fields' must be a list of strings")
        context_fields = [_require_str(f, "context_fields") for f in raw_fields]

    for entry in physics.get("escalation_triggers") or []:
        if not isinstance(entry, Mapping) or entry.get("id") != trigger:
            continue
        if "target_role" in entry:
            target_role = _require_str(entry["target_role"], f"{trigger}.target_role")
        if "sla_minutes" in entry:
            sla_minutes = _require_sla(entry["sla_minutes"], f"{trigger}.sla_minutes")
        if "session_effect" in entry:
            session_effect = _require_effect(entry["session_effect"], f"{trigger}.session_effect")
        if "target_actor_field" in entry:
            target_actor_field = _require_str(
                entry["target_actor_field"], f"{trigger}.target_actor_field"
            )
        break

    target_actor_id = None
    if target_actor_field:
        target_actor_id = subject.get(target_actor_field) or None

    context = {name: subject.get(name) or None for name in context_fields}

    return ResolvedEscalation(
        target_role=target_role,
        sla_minutes=sla_minutes,
        target_actor_id=target_actor_id,
        session_effect=session_effect,
        context=context,
    )
