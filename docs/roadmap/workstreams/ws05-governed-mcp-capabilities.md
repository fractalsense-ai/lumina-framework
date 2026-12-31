---
title: "WS5. Governed MCP capabilities"
version: 0.2.0
last_updated: 2026-12-31
---

# WS5. Governed MCP capabilities

Roadmap part: [Platform runtime](../README.md#platform-runtime). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Not started. The direction is recorded. |
| Phases | 4 |
| Depends on | WS2, WS3 |
| First deliverable | Add capability references and one fixture-backed business-category MCP server. |
| Done when | One compatible backend can be swapped by changing only a capability binding, without core changes. Capability contracts are pack-declared and versioned, and the closed vertical namespace list is gone from Framework schemas. Unauthorized capabilities are absent from context and rejected on execution. A tool is activated only after [sandbox verification](#sandbox-first-tool-verification). |

## Scope

WS5 replaces custom tool description and exposure with MCP; tool input
contracts are JSON Schema. MCP is the standard interface for tool discovery and
invocation, not the implementation. Lumina decides which capabilities an actor
may use and which are relevant to a request; backends such as ERPNext,
databases, and APIs sit behind MCP servers. Packs declare capability references
rather than duplicating tools, and cross-domain calls use the owning domain's
API. Connector discovery alone never authorizes invocation.

## Capability contracts and integrations

Decided in the [package model](../README.md#package-model). WS5 builds on the
Slice 30 and 31 artifacts rather than replacing them:

| Existing | State | WS5 change |
|---|---|---|
| `standards/business-system-connector-manifest-schema-v1.json` | Schema only | Becomes the integration-package manifest. Rename away from "business system"; keep `secret_ref` (never the credential). |
| `capability_namespace` enum (`farm/poultry`, `logistics/towing`, and others) in the connector and business-operation schemas | Schema only | Remove. Vertical vocabulary does not belong in the Framework. Packages declare namespaced, versioned capability contracts instead. |
| Action classes (`query`, `create_draft`, `request_commit`, ...) | Schema only | Keep as the side-effect class of a capability contract. They do not describe inputs or outputs, so they are not enough to prove two providers interchangeable. |
| `standards/connector-registry-entry-schema-v1.json` | Schema only | Becomes the connection record: one endpoint and secret reference for one service instance, scoped to a hierarchy node instead of `organization_id` + `site_id`. |
| `standards/capability-route-policy-schema-v1.json` and `connector_routing/router.py` `resolve_connector()` | Pure function, tested, not wired into the runtime | Becomes capability binding resolution, keyed by hierarchy node. Keep its deterministic precedence, health checks, idempotency keys for mutations, and structured reason codes. Wire it into capability execution. |

A capability contract declares an ID and major version (for example
`inventory.read@1`), input and output JSON Schemas, a side-effect class, and
idempotency rules. App Packs list required and optional capability contracts;
integration packages list the ones they provide and must pass each contract's
conformance suite ([WS10](ws10-pack-and-mcp-builders.md)) before a binding to
them can be activated. Missing or incompatible capabilities fail activation
with a structured reason.

## Sandbox-first tool verification

A tool cannot be activated until it passes verification:

1. **Automatic conformance:** layout and path checks, a valid input schema and
   (where Lumina requires one) output schema, and negative and boundary inputs
   that must produce structured tool errors instead of crashes.
2. **Declared fixtures:** each tool's fixture file lists normal, edge, and
   error cases with expected outputs. Optional pack `pytest` tests run only for
   trusted packs, in isolation, and never as an installation side effect.
