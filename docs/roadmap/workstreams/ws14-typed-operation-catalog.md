---
title: "WS14. Typed operation catalog"
version: 0.2.0
last_updated: 2026-12-31
---

# WS14. Typed operation catalog

Roadmap part: [Administration](../README.md#administration). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Not started. The direction is recorded. |
| Phases | 2–6 |
| Depends on | WS3, WS8, WS13 |
| First deliverable | Define the operation descriptor schema and move the read-only System operations (list and status queries) into the catalog behind one endpoint, keeping the existing handlers. |
| Done when | Every System admin operation is a catalog entry with input and output JSON Schemas, effect class, required capability and scope, approval policy, and audit record. Forms, the assistant, and the scheduler call the same catalog. Approvals are durable. The SLM command parser, `admin-operations.yaml`, and the fixed role-tier endpoints are removed. |

## Typed operation catalog

The System pack's admin command path was built for chat. WS14 keeps the
operation handlers (`api/routes/ops/`), the System Log records, and the
commit guard, and replaces everything around them with one catalog.

Each catalog entry declares:

- input and output JSON Schemas;
- an effect class: read, write, or destructive;
- the required capability and the hierarchy scope it applies to;
- an approval policy: run immediately, or require approval and by whom;
- the audit record it writes.

Three entry points share the catalog and its validation:

| Entry point | Use |
|---|---|
| Generated forms and list views (WS9) | People working in the admin console. Read operations become list views. |
| Assistant | The model proposes a catalog operation as a task-loop step; Lumina validates it like any other tool call. Catalog operations may also be exposed as internal MCP tools. |
| Scheduler | Scheduled jobs call operations as a service actor with a lease. |

| Current | Replacement |
|---|---|
| `admin-operations.yaml` with free-text parameter descriptions for the SLM | Catalog entries. `middleware/command_schema_registry.py` and `standards/admin-command-schemas/` are the starting point. |
| `slm_parse_admin_command` and the SLM normalizer | Forms submit typed input; the assistant proposes typed steps. |
| `/api/command`, `/api/domain/command`, `/api/admin/command` with fixed role tiers | One endpoint; each operation's capability and scope decide access (WS13). |
| Staged commands held in memory (`_STAGED_COMMANDS`) | A durable approval queue, modeled on the on-disk lifecycle in `staging/staging_service.py`. |
| Query results returned as chat cards | List views generated from the output schema. |

Installing self-hosted software uses catalog entries of this form for
Lumina's part only: authorize the install, provision the requested resources
(install location, port, database, storage), select the release, start the
installer in the isolated service lifecycle runner, and run health checks.
The installer owns the installation procedure, and the application's own setup
belongs to its users. Upgrade, backup, and uninstall entries exist only when
the installer declares them. Privileged and destructive entries require
approval. See the [package model](../README.md#package-model).

The [restoration scope audit](../restoration-scope-audit.md) lists what each
workstream keeps, changes, and retires across code, packs, standards, tests,
and docs, and the order in which retirements must happen.
