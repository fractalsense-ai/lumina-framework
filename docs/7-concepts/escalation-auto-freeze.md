---
version: 2.0.0
last_updated: 2026-12-11
---

# Escalation Session Effect

An escalation is the failure branch of a module's operational contract. Each
module declares, in its domain physics `escalation_policy`, what happens to the
session when an escalation fires. The framework applies that declaration and
records it in the `EscalationRecord` as `session_effect`.

| `session_effect` | Behavior |
|---|---|
| `continue` (default) | Record the escalation; the session keeps running. |
| `freeze` | Record the escalation, lock the session and the user's other sessions, and generate a 6-digit unlock PIN. |

Triggers in `escalation_triggers` may override the module policy, for example
to freeze only on a safety trigger:

```json
"escalation_policy": { "session_effect": "continue" },
"escalation_triggers": [
  { "id": "safety_event", "condition": "...", "target_role": "domain_authority",
    "session_effect": "freeze" }
]
```

Unknown values are rejected before the record is written.

## Freeze flow

1. The orchestrator detects an escalation condition.
2. `system_log_writer.write_escalation_record()` resolves the policy and
   appends the escalation to the System Log.
3. When the resolved effect is `freeze`, the same call freezes the session
   container and the user, and generates a PIN.
4. `api/pipeline/response.py` sets `result["action"]` to `"session_frozen"`, and
   `api/pipeline/gates.py` blocks further turns while the container is frozen.
5. The frontend (`app.tsx`) receives `action === "session_frozen"` or
   `escalated === true` and locks the UI.

## Unlock

An authorized actor resolves the escalation with the `resolve_escalation` admin
operation (`api/routes/ops/admin_escalations.py`).
The subject enters the PIN in the chat input. See
`src/lumina/core/session_unlock.py` and
[escalation-pin-unlock](../8-admin/escalation-pin-unlock.md).

## Files

- `src/lumina/orchestrator/escalation_policy.py` — policy resolution and validation
- `src/lumina/orchestrator/system_log_writer.py` — record write and freeze
- `src/lumina/api/pipeline/response.py`, `src/lumina/api/pipeline/gates.py` — action override and frozen gate
- `src/web/app.tsx` — frontend freeze detection
- `src/lumina/core/session_unlock.py` — PIN generation and validation
