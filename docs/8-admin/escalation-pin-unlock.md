---
version: 2.0.0
last_updated: 2026-12-12
---

# Escalation Resolution and Session Unlock

**Status:** Active

Escalation is the failure branch of an operation's pack-declared contract.
The framework records the event in the System Log and exposes generic
administrative routes for authorized review. It does not assume a teacher,
student, classroom, or other vertical-specific relationship.

## Pack policy

The pack defines the target role, recipient resolution, service level, and
session effect for each escalation trigger. A session is not frozen by a
framework-wide default. The policy must be validated before the escalation
record is written.

An authorized administrator can resolve an escalation with `approve`,
`reject`, or `defer`. Where policy requires a frozen session, resolution may
generate a short-lived, single-use unlock PIN. PIN generation and session
unlock are separate from deciding whether the underlying operation is
authorized to proceed.

## Administrative flow

1. List or inspect open escalation records.
2. Verify the escalation's owning domain and the administrator's authority.
3. Resolve it with a supported decision and a concise reason.
4. If the route returns an unlock PIN, deliver it through an approved
   out-of-band channel.
5. The authorized actor submits the PIN to the session-unlock endpoint.
6. The System Log retains the resolution commitment and updated escalation
   state; it does not retain conversation history.

PINs are sensitive, ephemeral credentials. Do not log or persist them in
application records. They expire according to the configured unlock TTL and
are consumed after successful use.

## API routes

- `GET /api/escalations` — list escalation records available to the caller.
- `GET /api/escalations/{escalation_id}` — retrieve one authorized record.
- `POST /api/escalations/{escalation_id}/resolve` — resolve an escalation.
- `POST /api/sessions/{session_id}/unlock` — submit a PIN to unfreeze a
  session when pack policy requires it.

See the [API server reference](../2-syscalls/lumina-api-server.md) for request
and response details. Pack-specific policies and any legacy teacher/student
workflow are historical material in the
[`archive/learning-verticals-2026-12` tag](https://github.com/fractalsense-ai/lumina-framework/tree/archive/learning-verticals-2026-12).
