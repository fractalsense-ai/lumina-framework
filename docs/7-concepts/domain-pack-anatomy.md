---
version: 2.0.0
last_updated: 2026-12-12
---

# Domain Pack Anatomy

**Status:** Active

A model pack is a versioned, isolated operational environment consumed by the
domain-independent Lumina Framework. It contains the domain contract and the
configuration needed to interpret and validate operations; it is not a
container for duplicated tool implementations or an alternative system of
record.

## Pack responsibilities

A pack may declare:

1. **Operational contracts and physics** — preconditions, invariants,
   postconditions, acceptance criteria, evidence requirements, capability
   dependencies, and validation mechanisms. Signals are the pack's declared
   evidence measurements, such as completion time or a forecast, and the
   criteria they satisfy.
2. **Modules** — scoped operations with their own physics and configuration.
3. **Fast pre-interpreters** — deterministic pattern or regex triage before
   language-model work.
4. **Turn interpreters and glossary terms** — semantic routing and
   domain-specific vocabulary, activated only within authorized scope.
5. **Optional hooks** — pack-owned processing such as journal or affect
   enrichment. The framework passes configured inputs through; it does not
   import vertical modules by path or interpret their private state.
6. **Capability references** — identifiers for tools or information services
   supplied by MCP servers, preferably scoped by business category.
7. **Prompts and context references** — only the operational context needed
   by the pack. Supporting tool documentation and procedures can be served by
   the owning MCP server.
8. **Pack-owned tests** — validation of the pack's own contracts and behavior.

The framework owns orchestration, authentication, Tool Token enforcement,
generic validation, System Log evidence, and MCP capability resolution.
Vertical packs own their operational meaning and domain-specific rules.

## Suggested layout

The template pack is the neutral authoring scaffold. A consuming project can
extend it with structures such as:

```text
model-packs/<pack>/
├── pack.json   (validated by standards/pack-manifest-schema-v1.json)
├── cfg/runtime-config.json  (validated by standards/runtime-config-schema-v1.json)
├── modules/<module>/
│   ├── domain-physics.json
│   └── module-config.json
├── controllers/              # Optional pack-owned hooks
├── domain-lib/reference/     # Pack contracts and local references
├── prompts/                  # Pack-specific prompt assets
└── tests/                    # Pack-owned tests
```

This is a guide, not a requirement that every pack contain every directory.
The framework discovers supported hooks and configuration through declared
contracts rather than assuming a fixed vertical's file names. The deployment's
domain registry, not each pack, lists the runtime configuration for each
registered domain.

## Capability boundary

Tool logic remains singular in the system that owns the capability. Packs
refer to MCP capabilities and declare their operational dependencies; they do
not copy ERP, POS, labor, or other integration code into module libraries.
Cross-domain work calls the target domain's API. The Tool Token constrains
which capabilities may be resolved into context and invoked.

Existing platforms remain authoritative for their data. Frappe/ERPNext is an
optional fallback or aggregation layer, not a required replacement.

## Retrieval and memory boundaries

State Memory contains live transactional state from the owning system of
record. Institutional Memory contains approved procedures and operational
knowledge. Raw chat transcripts and user-AI dialogue are not written to the
institutional vector store. Git revisions track repository-managed pack
content; System Log records separately capture runtime decisions and state
changes.

## Framework packs

This repository contains the `system` pack and the `template` pack. The
template demonstrates the authoring boundary; it is not a deployed business
vertical. Lumina Biz and other consuming projects own their own vertical
packs. Earlier education, agriculture, assistant, coding-agent, and
business-ops material is available in the
[`archive/learning-verticals-2026-12` tag](https://github.com/fractalsense-ai/lumina-framework/tree/archive/learning-verticals-2026-12).

See [framework-boundary(7)](framework-boundary.md) for ownership and
[the restoration roadmap](../roadmap/README.md#framework-restoration-current-priority)
for implementation order.
