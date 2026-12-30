---
title: "WS10. Pack and MCP builders"
version: 0.1.0
last_updated: 2026-12-29
---

# WS10. Pack and MCP builders

Roadmap part: [Administration](../README.md#administration). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Not started. The direction is recorded. |
| Phases | 4–6 |
| Depends on | WS9, WS5 |
| First deliverable | Build a pack builder that creates a valid pack from the template through the admin UI. |
| Done when | A pack can be created and configured, and MCP servers registered, scoped, validated, and test-invoked, through deterministic builders; AI assistance only suggests. Generated MCP manifests are reviewable and default to read-only. |

## Scope

Deterministic builders create and configure packs, and register MCP servers,
tool schemas, backing services, and capability scopes, with validation and test
invocation. AI may retrieve information and suggest values; it does not control
the build. Manifest-driven MCP generation is recorded under
[deferred work](../README.md#deferred-work).
