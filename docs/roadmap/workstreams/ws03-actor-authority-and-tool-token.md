---
title: "WS3. Actor authority and Tool Token"
version: 0.1.1
last_updated: 2026-12-30
---

# WS3. Actor authority and Tool Token

Roadmap part: [Platform runtime](../README.md#platform-runtime). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Not started. The direction is recorded. |
| Phases | 2, 4–6 |
| Depends on | WS1 |
| First deliverable | Define the Tool Token contract and a minimal fixture-backed issuance and validation path. |
| Done when | Authority constrains routing, retrieval, prompt context, and capability execution. Tool leases are short-lived and scoped, and can be widened only within the actor's existing permissions. Current token handling has been reviewed against maintained standards. |

## Scope

Begin WS3 contract work once the boundary and routing contracts are aligned, so
later MCP, PPA, and admin UI changes use the same authority model. Directions
recorded in the [infrastructure adoption review](../README.md#infrastructure-adoption-review):

- **Authority model:** an actor's authority is the set of roles granted at
  hierarchy nodes ([WS13 role model](ws13-enterprise-hierarchy-and-provisioning.md#role-model)).
  A check resolves the grants on the target node and its ancestors; there is
  no global role ladder.
- **Authorization policy:** implement token-scoped enforcement first. Keep
  identity, scope, and policy decisions distinct from domain physics and
  invariants. Add OPA only if policy complexity or deployment needs justify it.
- **Authentication:** audit current authentication and token handling. Prefer
  standards-based provider integration where required; do not make an external
  identity service mandatory for local deployments.
- **Tool leases:** Lumina issues short-lived, scoped tool leases for internal
  invocation. Protected HTTP MCP servers use the MCP authorization flow
  separately. Credentials never enter model context.
- **Lease widening:** a lease widens only within permissions the actor already
  holds; see the [governed task loop](ws06-governed-task-loop-and-ppa.md#governed-task-loop).
