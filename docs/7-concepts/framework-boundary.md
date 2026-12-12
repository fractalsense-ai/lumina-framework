---
version: 2.0.0
last_updated: 2026-12-12
---

# Framework Boundary

**Status:** Active

Lumina Framework is a domain-independent orchestration layer. It integrates
with business-owned systems and vertical packs; it does not replace them or
embed their operating logic in `src/`.

## What belongs in this repository

The framework's `model-packs/` directory contains:

| Pack | Responsibility |
|---|---|
| `system` | Framework administration, shared governance, and system operations. |
| `template` | A neutral authoring scaffold for domain packs and modules. |

`src/` implements framework behavior and stays independent of domain-specific
vocabulary, role names, data models, and workflows. The template is an example
of the pack contract, not a production vertical.

## What belongs outside the framework

Lumina Biz owns business operations, vertical packs, and business-category
capability servers. Lumina Dev owns software-development orchestration.
Consuming projects may supply their own packs, policies, adapters, and tests.
Retired learning and experimental packs remain available in the
[`archive/learning-verticals-2026-12` tag](https://github.com/fractalsense-ai/lumina-framework/tree/archive/learning-verticals-2026-12);
they are historical material, not active framework dependencies.

Existing platforms remain the system of record for their data domains. Frappe
or ERPNext may serve as an optional fallback or aggregation layer, not a
mandatory replacement. Cross-domain operations call the owning domain's API.

## Pack and capability boundaries

Packs retain contracts, physics, glossary terms, and the information needed to
interpret and validate their own operations. Tools and supporting operational
documentation are exposed through MCP servers scoped by business category.
The framework resolves only capabilities allowed by the active actor's
Tool Token; discovery does not grant authority, and unauthorized capabilities
must not enter generated context.

Tool implementations are singular and remain anchored to their native
business domain. A compatible backend can be replaced behind the same
capability interface without duplicating tool logic or changing framework
code.

Journal, affect, and other vertical-specific enrichment are optional
pack-declared hooks. The core passes configured inputs through without
importing a vertical module or interpreting pack-specific state.

## Operational contract

Each operation is governed by a pack-declared contract:

- Preconditions
- Invariants
- Postconditions
- Acceptance criteria
- Evidence requirements
- Capability dependencies
- Validation mechanisms
- Escalation policy for unmet requirements

The framework evaluates and enforces the contract. Escalation is its failure
branch, recorded in the System Log; it is not a vertical-specific feature.
System Log records capture decisions and state changes without storing raw
chat conversations. The client owns conversation history.

## Request pipeline

Before expensive inference, the framework authenticates the actor against the
relevant system of record and issues a session-specific Tool Token. The
pipeline then performs spaCy triage, MiniLM semantic routing against a local
glossary, and just-in-time Prompt Packet Assembly constrained by that token.
Deterministic workflows run without a reasoning model when their requirements
can be resolved deterministically.

## Historical design records

Older slice records may describe the former Coding Agent Model Pack or
education-specific behavior. Treat them as historical plans, not active
contracts. Current restoration order and acceptance criteria are maintained in
the [Framework Restoration section of the roadmap](../roadmap/README.md#framework-restoration-current-priority).
