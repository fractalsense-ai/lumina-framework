---
version: 2.0.0
last_updated: 2026-12-12
---

# Domain Role Hierarchy

**Status:** Design note — not an independent authorization mechanism.

## Authority boundary

System roles and the session-specific Tool Token are the framework's
authorization boundary. A pack may define domain role labels for its own
operational contracts, but a role label alone does not grant access to data,
modules, or MCP capabilities.

The external system of record remains authoritative for actor state in its
data domain. Lumina validates the actor and scope before issuing a Tool Token.
The token constrains routing, retrieval, prompt context, and execution.

## Pack-declared roles

Where an operation needs domain-specific responsibilities, the pack can name
roles such as `reviewer`, `operator`, or `requester` in its contract. The
contract must also define how those roles are resolved to an authenticated
actor and which capabilities they require. Do not assume that a domain role
maps to a framework system role or is automatically present in a JWT.

For example, a pack may describe a review capability without granting it:

```yaml
roles:
  reviewer:
    description: "Actor authorized by the owning system to review this operation."
    capabilities:
      - operations.review
```

The framework must still verify that the authenticated actor's Tool Token
includes the required capability. The contract is descriptive input to
enforcement, not a bypass around it.

## Escalation targets

Escalation policy belongs to the pack's operational contract. It can name a
target role and a resolver, but the framework must not assume vertical-specific
fields such as `teacher_id`, `student_id`, classroom IDs, or a particular
recipient relationship. The configured resolver must produce an authorized
recipient or fail closed to the pack's declared authority path.

The System Log records the escalation and resulting state transition without
recording conversation content. See the [operational contract model in the
restoration roadmap](../roadmap/README.md#operational-contract-model).

## Current limitation

Framework code does not currently provide a universal mapping from arbitrary
pack role names to framework system roles. Any consuming pack that needs
domain-role resolution must supply an explicit, reviewed integration. This
remains separate from identity authentication and Tool Token issuance.

Earlier education and agriculture role models are preserved in the
[`archive/learning-verticals-2026-12` tag](https://github.com/fractalsense-ai/lumina-framework/tree/archive/learning-verticals-2026-12);
they are examples of former vertical policies, not current framework
defaults.
