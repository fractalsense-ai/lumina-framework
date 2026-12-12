"""Framework escalation REST handlers owned by the system pack.

Declared in ``cfg/runtime-config.yaml`` under ``adapters.api_routes`` and
mounted by the core server at startup.  Each handler receives auth-verified
``user_data`` plus injected dependencies so it stays free of direct imports
into ``lumina.api.middleware``.

Escalation handling is framework infrastructure: any pack may raise an
``EscalationRecord``; resolvers are authorized either by system role or by a
domain role whose ``scoped_capabilities.receive_escalations`` is true.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from lumina.core.pack_identity import get_model_pack_id

log = logging.getLogger("lumina-api.escalations")

_TRIGGER_LABELS: dict[str, str] = {
    "standing_order_exhausted": "Standing order exhausted — automated interventions depleted",
    "critical_invariant_violation": "Critical invariant violation — safety or integrity boundary crossed",
    "content_safety": "Content safety — potentially unsafe content flagged",
    "manual_escalation": "Manual escalation — actor or system requested human review",
}


def _has_escalation_capability(
    user_data: dict[str, Any],
    module_id: str,
    domain_registry: Any,
) -> bool:
    """Check if user has a domain role with ``receive_escalations: true`` for *module_id*."""
    role_id = (user_data.get("domain_roles") or {}).get(module_id)
    if not role_id or domain_registry is None:
        return False
    try:
        for domain_info in domain_registry.list_domains():
            for mod in domain_registry.list_modules_for_domain(domain_info["domain_id"]):
                if mod["module_id"] != module_id:
                    continue
                physics_path = mod.get("domain_physics_path")
                if not physics_path or not Path(physics_path).is_file():
                    return False
                with open(physics_path, encoding="utf-8") as fh:
                    physics = json.load(fh)
                for r in (physics.get("domain_roles") or {}).get("roles", []):
                    if r.get("role_id") == role_id:
                        return bool((r.get("scoped_capabilities") or {}).get("receive_escalations"))
                return False
    except Exception:
        log.debug("Could not check escalation capability for %s", module_id, exc_info=True)
    return False


async def list_escalations(
    *,
    user_data: dict[str, Any],
    persistence: Any,
    domain_registry: Any = None,
    query_params: dict[str, Any] | None = None,
    **_kw: Any,
) -> list[dict[str, Any]] | dict[str, Any]:
    """List escalation records, scoped by caller's role and capabilities."""
    from starlette.concurrency import run_in_threadpool

    qp = query_params or {}
    status = qp.get("status") or None
    domain_id = qp.get("domain_id") or None
    limit = int(qp.get("limit", 100))
    offset = int(qp.get("offset", 0))

    allowed_roles = ("root", "super_admin", "operator", "half_operator")
    is_admin = user_data["role"] == "admin"

    has_esc_capability = False
    if user_data["role"] not in allowed_roles and not is_admin:
        has_esc_capability = any(
            _has_escalation_capability(user_data, mod_id, domain_registry)
            for mod_id in (user_data.get("domain_roles") or {})
        )
        if not has_esc_capability:
            return {"__status": 403, "detail": "Insufficient permissions"}

    records = await run_in_threadpool(
        persistence.query_escalations,
        status=status,
        domain_id=domain_id if not (is_admin or has_esc_capability) else None,
        limit=limit,
        offset=offset,
    )

    if is_admin:
        governed = user_data.get("governed_modules") or []
        records = [r for r in records if get_model_pack_id(r) in governed]
    elif has_esc_capability:
        allowed_modules = {
            mod_id for mod_id in (user_data.get("domain_roles") or {})
            if _has_escalation_capability(user_data, mod_id, domain_registry)
        }
        records = [r for r in records if get_model_pack_id(r) in allowed_modules]
        # Capability holders only see escalations targeted at them or unassigned.
        caller_id = user_data["sub"]
        records = [
            r for r in records
            if not r.get("escalation_target_id") or r["escalation_target_id"] == caller_id
        ]

    return await _enrich_escalation_records(records, persistence)


async def _enrich_escalation_records(
    records: list[dict[str, Any]],
    persistence: Any,
) -> list[dict[str, Any]]:
    """Add a readable reason, evidence subset, and actor username to each record."""
    from starlette.concurrency import run_in_threadpool

    username_map: dict[str, str] = {}
    for aid in {r.get("actor_id") for r in records if r.get("actor_id")}:
        try:
            user_rec = await run_in_threadpool(persistence.get_user, aid)
            if user_rec:
                username_map[aid] = user_rec.get("username", aid)
        except Exception:
            pass

    enriched = []
    for r in records:
        trigger_type = r.get("trigger", "")
        dld = r.get("domain_lib_decision") or {}
        actor_id = r.get("actor_id", "")
        rec = dict(r)
        rec["reason"] = _TRIGGER_LABELS.get(trigger_type, trigger_type)
        rec["evidence"] = {
            "alert": bool(dld.get("domain_alert_flag")),
            "drift_pct": dld.get("domain_metric_pct"),
            "tier": dld.get("tier"),
        }
        rec["actor_username"] = username_map.get(actor_id, actor_id)
        rec["active_module"] = get_model_pack_id(r)
        enriched.append(rec)
    return enriched


async def _find_escalation(persistence: Any, escalation_id: str) -> dict[str, Any] | None:
    from starlette.concurrency import run_in_threadpool

    for esc in await run_in_threadpool(persistence.query_escalations):
        if esc.get("record_id") == escalation_id:
            return esc
    return None


async def get_escalation_detail(
    *,
    user_data: dict[str, Any],
    persistence: Any,
    domain_registry: Any = None,
    path_params: dict[str, str] | None = None,
    **_kw: Any,
) -> dict[str, Any]:
    """Return a single escalation record by ID."""
    from lumina.system_log.admin_operations import can_govern_domain

    escalation_id = (path_params or {}).get("escalation_id", "")
    quick_pass = user_data["role"] in ("root", "super_admin", "operator", "half_operator", "admin")

    if not quick_pass:
        domain_roles_map = user_data.get("domain_roles") or {}
        if not any(_has_escalation_capability(user_data, m, domain_registry) for m in domain_roles_map):
            return {"__status": 403, "detail": "Insufficient permissions"}

    target = await _find_escalation(persistence, escalation_id)
    if target is None:
        return {"__status": 404, "detail": "Escalation not found"}

    module_id = get_model_pack_id(target)
    if user_data["role"] == "admin":
        if not can_govern_domain(user_data, module_id, registry=domain_registry):
            return {"__status": 403, "detail": "Not authorized for this domain"}
    elif not quick_pass and not _has_escalation_capability(user_data, module_id, domain_registry):
        return {"__status": 403, "detail": "Insufficient permissions"}

    return target


async def clear_stale_escalations(
    *,
    user_data: dict[str, Any],
    persistence: Any,
    query_params: dict[str, Any] | None = None,
    **_kw: Any,
) -> dict[str, Any]:
    """Expire open escalation records older than *max_age_hours*. Root only."""
    from starlette.concurrency import run_in_threadpool

    if user_data["role"] != "root":
        return {"__status": 403, "detail": "Root only"}

    max_age_hours = int((query_params or {}).get("max_age_hours", 24))
    all_esc = await run_in_threadpool(persistence.query_escalations, limit=10000)
    cutoff = datetime.now(timezone.utc).timestamp() - (max_age_hours * 3600)
    stale_ids: list[str] = []
    for esc in all_esc:
        try:
            ts = datetime.fromisoformat(esc.get("timestamp_utc", "")).timestamp()
        except (ValueError, TypeError):
            ts = 0.0
        if ts < cutoff and esc.get("status", "open") == "open":
            stale_ids.append(esc["record_id"])

    for rid in stale_ids:
        persistence.append_log_record(
            "admin",
            {
                "record_type": "EscalationRecord",
                "record_id": rid,
                "status": "expired",
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            },
            ledger_path=persistence.get_system_ledger_path("admin"),
        )

    return {"purged": len(stale_ids), "max_age_hours": max_age_hours}


async def resolve_escalation(
    *,
    user_data: dict[str, Any],
    persistence: Any,
    domain_registry: Any = None,
    session_containers: dict[str, Any] | None = None,
    path_params: dict[str, str] | None = None,
    body: dict[str, Any] | None = None,
    **_kw: Any,
) -> dict[str, Any]:
    """Resolve an open escalation with a decision (approve/reject/defer)."""
    from lumina.core.session_unlock import freeze_user, generate_unlock_pin
    from lumina.system_log.admin_operations import (
        build_commitment_record,
        can_govern_domain,
        map_role_to_actor_role,
    )
    from starlette.concurrency import run_in_threadpool

    containers = session_containers or {}
    escalation_id = (path_params or {}).get("escalation_id", "")
    b = body or {}
    decision = b.get("decision", "")
    reasoning = b.get("reasoning", "")
    intervention_notes = b.get("intervention_notes")
    generate_proposal = b.get("generate_proposal", False)

    if decision not in ("approve", "reject", "defer"):
        return {"__status": 400, "detail": "decision must be approve, reject, or defer"}

    role = user_data["role"]
    target = await _find_escalation(persistence, escalation_id)
    if target is None:
        return {"__status": 404, "detail": "Escalation not found"}

    module_id = get_model_pack_id(target)
    if role == "admin":
        if not can_govern_domain(user_data, module_id, registry=domain_registry):
            return {"__status": 403, "detail": "Not authorized for this domain"}
    elif role != "root":
        if not _has_escalation_capability(user_data, module_id, domain_registry):
            return {"__status": 403, "detail": "Insufficient permissions"}
        esc_target = target.get("escalation_target_id")
        if esc_target and esc_target != user_data["sub"]:
            return {"__status": 403, "detail": "Not authorized for this escalation"}

    record = build_commitment_record(
        actor_id=user_data["sub"],
        actor_role=map_role_to_actor_role(role),
        commitment_type="escalation_resolution",
        subject_id=escalation_id,
        summary=f"Escalation {decision}: {reasoning[:200]}",
        metadata={
            "decision": decision,
            "reasoning": reasoning,
            "original_trigger": target.get("trigger", ""),
        },
        references=[escalation_id],
    )

    session_id = target.get("session_id", "admin")
    ledger = persistence.get_system_ledger_path(session_id)
    persistence.append_log_record(session_id, record, ledger_path=ledger)

    resolved_esc = dict(target)
    resolved_esc["status"] = "resolved"
    resolved_esc["resolution_commitment_id"] = record["record_id"]
    persistence.append_log_record(session_id, resolved_esc, ledger_path=ledger)

    response_extra: dict[str, Any] = {}
    if b.get("generate_pin", False):
        response_extra["unlock_pin"] = generate_unlock_pin(session_id, escalation_id)
        container = containers.get(session_id)
        if container is not None:
            container.frozen = True
            freeze_uid = (getattr(container, "user", None) or {}).get("sub", "")
            if freeze_uid:
                freeze_user(freeze_uid, escalation_id=escalation_id, session_id=session_id)
        log.info("[%s] Session frozen; unlock PIN issued for escalation %s", session_id, escalation_id)

    if intervention_notes and target.get("actor_id"):
        await _append_intervention_note(
            containers.get(session_id), persistence, run_in_threadpool,
            escalation_id=escalation_id,
            resolver_id=user_data["sub"],
            notes=intervention_notes,
            generated_proposal=bool(generate_proposal),
        )

    return {
        "record_id": record["record_id"],
        "escalation_id": escalation_id,
        "decision": decision,
        **response_extra,
    }


async def _append_intervention_note(
    container: Any,
    persistence: Any,
    run_in_threadpool: Any,
    **entry: Any,
) -> None:
    """Append a resolver's intervention note to the escalated actor's profile."""
    try:
        profile_path = container.active_context.subject_profile_path if container is not None else None
    except (KeyError, AttributeError):
        profile_path = None
    if not profile_path:
        return
    try:
        profile = await run_in_threadpool(persistence.load_subject_profile, profile_path)
        if isinstance(profile, dict):
            history = list(profile.get("intervention_history") or [])
            history.append({**entry, "recorded_utc": datetime.now(timezone.utc).isoformat()})
            profile["intervention_history"] = history
            await run_in_threadpool(persistence.save_subject_profile, profile_path, profile)
    except Exception:
        log.debug("Could not update profile with intervention notes", exc_info=True)


async def unlock_session(
    *,
    user_data: dict[str, Any],
    session_containers: dict[str, Any] | None = None,
    path_params: dict[str, Any] | None = None,
    body: dict[str, Any] | None = None,
    **_kw: Any,
) -> dict[str, Any]:
    """Unlock a frozen session when the actor submits the escalation PIN."""
    from lumina.core.session_unlock import validate_unlock_pin

    session_id = (path_params or {}).get("session_id", "")
    if not validate_unlock_pin(session_id, (body or {}).get("pin", "")):
        return {"__status": 403, "detail": "Invalid or expired unlock PIN"}

    container = (session_containers or {}).get(session_id)
    if container is not None:
        container.frozen = False
        log.info("[%s] Session unfrozen via PIN unlock", session_id)

    return {"session_id": session_id, "unlocked": True}
