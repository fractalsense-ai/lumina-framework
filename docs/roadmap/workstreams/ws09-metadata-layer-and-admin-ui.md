---
title: "WS9. Metadata layer and admin UI"
version: 0.1.0
last_updated: 2026-12-29
---

# WS9. Metadata layer and admin UI

Roadmap part: [Administration](../README.md#administration). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Not started. The direction is recorded. |
| Phases | 2–6 |
| Depends on | WS8, WS3, WS13, WS14 |
| First deliverable | Define a DocType-style metadata layer over the configuration schemas and render one pack-manifest form and list view from it. |
| Done when | Administrators can view and edit configuration through generated forms and lists, with server-side schema validation and authorization on every write. The admin console scopes every view and write to the administrator's subtree of the [enterprise hierarchy](../README.md#administration). Each page can supply page context to the chat assistant. Every WS14 catalog operation is available as a generated form, and read operations as list views. |

## Scope

A DocType-style metadata layer over JSON Schema defines forms, lists, field
help, and layout. The admin frontend generates its views from that metadata
instead of hand-built screens. The enterprise hub and the unit and site
consoles are generated from it (see
[hub and spoke](ws13-enterprise-hierarchy-and-provisioning.md#hub-and-spoke)),
and each page supplies page context to the chat assistant (see the
[interaction model](../README.md#interaction-model)).
