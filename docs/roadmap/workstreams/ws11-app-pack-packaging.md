---
title: "WS11. App Pack packaging"
version: 0.2.0
last_updated: 2026-12-30
---

# WS11. App Pack packaging

Roadmap part: [App Pack contract](../README.md#app-pack-contract). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Not started. The direction is recorded. |
| Phases | 2–4 |
| Depends on | WS8, WS5 |
| First deliverable | Convert the `template` pack to the [App Pack layout](#app-pack-layout) as a pilot, with a converter for existing packs. |
| Done when | `system` and `template` use the App Pack layout, Lumina loads contracts from the namespace directory, a non-Lumina Agent Plugins client can read the portable layer, and installation stays separate from activation. |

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

## Open decisions

- **Entitlement check at activation.** Activation must confirm that the
  target node is entitled to the App Pack. The entitlement model itself is
  a [WS13 open decision](ws13-enterprise-hierarchy-and-provisioning.md#open-decisions).
