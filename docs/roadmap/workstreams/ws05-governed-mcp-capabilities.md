---
title: "WS5. Governed MCP capabilities"
version: 0.1.0
last_updated: 2026-12-29
---

# WS5. Governed MCP capabilities

Roadmap part: [Platform runtime](../README.md#platform-runtime). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Not started. The direction is recorded. |
| Phases | 4 |
| Depends on | WS2, WS3 |
| First deliverable | Add capability references and one fixture-backed business-category MCP server. |
| Done when | One compatible backend can be swapped without core changes. Unauthorized capabilities are absent from context and rejected on execution. A tool is activated only after [sandbox verification](#sandbox-first-tool-verification). |

## Scope

WS5 replaces custom tool description and exposure with MCP; tool input
contracts are JSON Schema. MCP is the standard interface for tool discovery and
invocation, not the implementation. Lumina decides which capabilities an actor
may use and which are relevant to a request; backends such as ERPNext,
databases, and APIs sit behind MCP servers. Packs declare capability references
rather than duplicating tools, and cross-domain calls use the owning domain's
API. Connector discovery alone never authorizes invocation.

## Sandbox-first tool verification

A tool cannot be activated until it passes verification:

1. **Automatic conformance:** layout and path checks, a valid input schema and
   (where Lumina requires one) output schema, and negative and boundary inputs
   that must produce structured tool errors instead of crashes.
2. **Declared fixtures:** each tool's fixture file lists normal, edge, and
   error cases with expected outputs. Optional pack `pytest` tests run only for
   trusted packs, in isolation, and never as an installation side effect.
