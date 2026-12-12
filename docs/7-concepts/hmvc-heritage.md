---
version: 2.0.0
last_updated: 2026-12-12
---

# HMVC Heritage

**Status:** Active

Lumina uses the hierarchical model-view-controller (HMVC) idea to keep
operational environments isolated and composable. The framework remains the
shared runtime; model packs and modules supply bounded contracts and
configuration rather than becoming independent copies of the engine.

## Mapping

| HMVC concept | Lumina equivalent | Responsibility |
|---|---|---|
| Module | Model pack and its modules | Isolated operational contract, physics, glossary, and declared hooks. |
| Model | Domain state and physics | Invariants, acceptance criteria, evidence requirements, and state references. |
| Controller | Framework orchestration plus optional pack hooks | Authenticate, route, validate, and execute within the Tool Token scope. |
| View | Pack prompts and presentation configuration | Shape user-facing output without changing operational invariants. |
| Service | MCP capability server | Expose tools and supporting information for the owning business category. |
| Router | Domain registry and scoped routing | Select an eligible pack/module without granting authority. |

## Isolation and authority

Modules should depend on their declared contracts, not on another module's
private implementation. Cross-domain operations call the target domain's API.
Tool logic remains singular in its native service instead of being copied into
each pack.

The Tool Token constrains routing, retrieval, generated context, and
capability execution. Finding a route, module, or MCP server does not itself
authorize access. The owning system of record remains authoritative for its
transactional data.

## What stays in the framework

`src/lumina/` owns shared orchestration and enforcement. It must not import
vertical modules by path or contain vertical-specific role names, schemas, or
business workflows. Pack-specific NLP, journal, affect, and other enrichment
can be connected through explicit hooks whose inputs and outputs are governed
by pack contracts.

The `system` pack supplies framework administration and shared operations.
The `template` pack is a neutral authoring scaffold. Lumina Biz and other
consuming projects own their business-category packs and MCP servers.

See [domain-pack-anatomy(7)](domain-pack-anatomy.md) for the current pack
contract and [framework-boundary(7)](framework-boundary.md) for repository
ownership.
