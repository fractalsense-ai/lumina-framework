---
version: 2.0.0
last_updated: 2026-12-12
---

# Physics Sandbox

**Status:** Active

The Physics Sandbox previews proposed domain-physics changes without writing
them to the live registry. It runs a test message through the processing
pipeline with an isolated, temporary physics copy.

The former Holodeck name and `/api/holodeck/simulate` route are retired. The
supported route is `POST /api/sandbox/simulate`; ephemeral sessions use the
`sandbox-{uuid}` prefix, and sandbox details are returned under
`structured_content.sandbox`.

## Access and inputs

The route is available to `root` and `admin`. An `admin` must govern the
requested domain. Supply exactly one of:

- `physics_override`: inline proposed changes merged over a copy of the live
  physics.
- `staged_id`: a pending physics update from the admin or staging workflow.

The request also includes a domain ID and a test message. Invalid, missing, or
conflicting inputs are rejected rather than treated as an empty proposal.

## Isolation and evidence

The route resolves the domain, copies its live physics, applies the proposed
changes, and computes canonical live/sandbox hashes and a diff. The sandbox
session is ephemeral and removed after processing, including when processing
fails. The live registry is not mutated.

The response includes the simulation result, the proposed physics, the diff,
both hashes, the staged ID when used, and the ephemeral session ID. Sandbox
execution is a preview only; it does not authorize or activate a proposed
change. Governance approval remains a separate operation.
