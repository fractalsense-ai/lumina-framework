---
title: "WS11. App Pack packaging"
version: 0.4.0
last_updated: 2027-01-02
---

# WS11. App Pack packaging

Roadmap part: [App Pack contract](../README.md#app-pack-contract). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Not started. The direction is recorded. |
| Phases | 2–4 |
| Depends on | WS8, WS5 |
| First deliverable | Convert the `template` pack to the [App Pack layout](#app-pack-layout) as a pilot, with a converter for existing packs. |
| Done when | `system` and `template` use the App Pack layout, the package manifest declares a [`kind`](#package-kinds-and-manifest-fields), Lumina loads contracts from the namespace directory, a non-Lumina Agent Plugins client can read the portable layer, and installation stays separate from activation. |

## App Pack layout

The App Pack adopts the Agent Plugins layout for portability. Lumina-specific
contracts live in a reverse-domain namespace directory that other clients
ignore. The namespace directory is `ai.example/`, a generic name because the
repository is public.

```text
my-app-pack/
├── plugin.json               # portable manifest; replaces pack.json as the root
├── mcp.json                  # MCP server configuration (replaces tool-adapters/)
├── skills/                   # optional portable skills
└── ai.example/               # Lumina-only namespace
    ├── pack.json             # Lumina manifest: version, compatibility, entry points
    ├── physics.json          # pack-wide invariants and policy gates
    ├── hygiene.json          # optional, additive-only hygiene rules
    ├── roles.json            # role definitions and default UI layouts per role
    ├── contracts/            # task contracts: goal, rules, completion, evidence, escalation
    ├── modules/<module>/     # bounded contexts: module.json, physics, contracts, glossary
    ├── knowledge/            # scoped knowledge libraries and indexes
    ├── ui/                   # metadata-driven views
    └── fixtures/<tool>.json  # sandbox verification fixtures, one file per tool
```

`roles.json` defines which roles exist; who holds a role comes from the
external system of record. The physical restructure is a single step:
pilot on `template`, provide a converter, and do not keep the old layout working
in parallel. Installing a pack, discovering it, verifying it, activating it,
and invoking its tools are separate steps with separate checks.

## Package kinds and manifest fields

Decided in the [package model](../README.md#package-model). Every package uses
this layout and one manifest (`ai.example/pack.json`); the `kind` field
selects which optional sections apply. There is one installer and one
verification path for all kinds.

| Field | Applies to | Purpose |
|---|---|---|
| `kind` | All | `system`, `template`, `app`, `integration`, or `service`. |
| Identity, version, publisher | All | Who published it and which version. |
| Framework compatibility | All | The Framework versions it supports. |
| Source and pinned revision | All | The Git source and commit it was installed from. |
| Package dependencies | All | Other packages it needs, by version range. |
| Required capabilities | `app` | Capability contracts it needs, each required or optional. A specific provider may be named when necessary. Inference capabilities are optional unless a function cannot exist without them; required functions must run with no inference binding. |
| Provided capabilities | `integration` | Capability contracts it implements, with the connector manifest. |
| Connection schema | `integration` | JSON Schema for connection settings; credentials appear only as secret references. |
| Installation requirements | `service` | Resources it needs (install location, port, a new or existing database, storage), hardware requirements for the [compatibility assessment](../README.md#inference-resources) (CPU, memory, GPU and VRAM, accelerators, storage), the releases it offers, health checks, and any optional upgrade, backup, or uninstall support. Lumina's provisioning steps are [WS14](ws14-typed-operation-catalog.md) typed operations. |
| Signature | `service` (required); others optional | Publisher signature checked against publishers the platform operator approved. Community sources are allowed for every kind after verification. |

`standards/pack-manifest-schema-v1.json` is the starting point; it has
identity, version, modules, and entry points today, and none of the fields
above.

Model artifacts are not packages. A model artifact record holds the weights'
source, version, format, quantization, licence, declared capabilities,
context length, memory needs, and content hash. It is verified on
acquisition and managed separately from the runtime that serves it
([inference resources](../README.md#inference-resources)).

## Open decisions

- **Entitlement check at activation.** Activation must confirm that the
  target node is entitled to the App Pack. The entitlement model itself is
  a [WS13 open decision](ws13-enterprise-hierarchy-and-provisioning.md#open-decisions).
