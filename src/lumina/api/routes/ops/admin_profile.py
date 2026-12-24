"""Profile operations: view_my_profile, update_user_preferences."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from lumina.api.admin_context import AdminOperationContext
from lumina.api import config as _cfg
from lumina.core.profile_config import ProfileContractError


async def _load_target_profile(
    ctx: AdminOperationContext, user_id: str, domain_key: str,
) -> dict[str, Any]:
    """Load a profile, refusing to treat an unmigrated YAML profile as empty."""
    try:
        profile = await ctx.run_in_threadpool(ctx.persistence.load_profile, user_id, domain_key)
        if isinstance(profile, dict) and profile:
            return profile
        path = Path(ctx.resolve_user_profile_path(user_id, domain_key))
        if not path.is_file():
            _cfg.reject_unmigrated_yaml_profile(path, domain_key)
            return {}
        profile = await ctx.run_in_threadpool(ctx.persistence.load_subject_profile, str(path))
    except ProfileContractError as exc:
        raise ctx.HTTPException(status_code=409, detail=str(exc)) from exc
    return profile if isinstance(profile, dict) else {}


async def execute(
    operation: str,
    params: dict[str, Any],
    user_data: dict[str, Any],
    ctx: AdminOperationContext,
    *,
    parsed: dict[str, Any] | None = None,
    **kw: Any,
) -> dict[str, Any] | None:
    parsed = parsed or {}

    if operation == "view_my_profile":
        caller_id = user_data["sub"]
        domain_key = str(params.get("domain_id", "")).strip()
        if not domain_key:
            domain_key = ctx.domain_registry.resolve_default_for_user(user_data)

        _profile = await _load_target_profile(ctx, caller_id, domain_key)
        _prefs = _profile.get("preferences") or {}
        _modules_state = _profile.get("modules") if isinstance(_profile.get("modules"), dict) else {}
        return {
            "operation": operation,
            "user_id": caller_id,
            "display_name": _profile.get("display_name") or _profile.get("name") or caller_id,
            "role": user_data.get("role", ""),
            "preferences": dict(_prefs),
            "assigned_modules": list(_modules_state.keys()),
            "module_summaries": {
                mk: {"turn_count": int((mv if isinstance(mv, dict) else {}).get("turn_count", 0))}
                for mk, mv in _modules_state.items()
            },
        }

    if operation == "update_user_preferences":
        target_user_id = str(params.get("target_user_id", "")).strip()
        updates = params.get("updates") or {}
        note = str(params.get("note", "")).strip()
        caller_role = user_data["role"]
        caller_id = user_data["sub"]

        # Self-update is always allowed; cross-user requires elevated system role
        if not target_user_id or target_user_id == caller_id:
            target_user_id = caller_id
        else:
            _ELEVATED_ROLES = ("root", "admin", "super_admin")
            if caller_role not in _ELEVATED_ROLES:
                raise ctx.HTTPException(status_code=403, detail="Elevated system role required to update another user's preferences")

        if not isinstance(updates, dict) or not updates:
            raise ctx.HTTPException(status_code=422, detail="updates parameter must be a non-empty object")

        domain_key = str(params.get("domain_id", "")).strip()
        if not domain_key:
            domain_key = ctx.domain_registry.resolve_default_for_user(user_data)

        _profile = await _load_target_profile(ctx, target_user_id, domain_key)

        _prefs = _profile.setdefault("preferences", {})
        for k, v in updates.items():
            _prefs[k] = v

        # Audit trail — supervisor note when updating another user
        if note and target_user_id != caller_id:
            _snotes = list(_profile.get("supervisor_notes") or [])
            _snotes.append({
                "author_id": caller_id,
                "note": note,
                "recorded_utc": datetime.now(timezone.utc).isoformat(),
                "context": "preference_update",
            })
            _profile["supervisor_notes"] = _snotes

        # Save to key-based store and legacy path
        await ctx.run_in_threadpool(ctx.persistence.save_profile, target_user_id, domain_key, _profile)
        _legacy_path = str(ctx.resolve_user_profile_path(target_user_id, domain_key))
        await ctx.run_in_threadpool(ctx.persistence.save_subject_profile, _legacy_path, _profile)

        record = ctx.build_commitment_record(
            actor_id=caller_id,
            actor_role=ctx.map_role_to_actor_role(caller_role),
            commitment_type="preference_update",
            subject_id=target_user_id,
            summary=f"Updated preferences for {target_user_id}: {', '.join(updates.keys())}",
            metadata={"updates": updates, "note": note},
            references=[target_user_id],
        )
        ctx.persistence.append_log_record(
            "admin", record,
            ledger_path=ctx.persistence.get_system_ledger_path("admin"),
        )
        return {
            "operation": operation,
            "user_id": target_user_id,
            "updated_fields": list(updates.keys()),
            "status": "updated",
            "record_id": record["record_id"],
        }

    return None
