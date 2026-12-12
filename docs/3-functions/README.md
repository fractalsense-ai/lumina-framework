---
version: 1.0.0
last_updated: 2026-03-20
---

# Section 3 — Functions (Library Reference)

**Version:** 1.0.0  
**Status:** Active  
**Last updated:** 2026-03-12  

---

Internal library interfaces used by the Lumina runtime.

| Module | Description |
|--------|-------------|
| [auth](auth.md) | JWT creation, verification, and password hashing |
| [permissions](permissions.md) | chmod-style module permission checking |
| [persistence_adapter](persistence-adapter.md) | Abstract persistence interface |
| [runtime_loader](../../reference-implementations/runtime_loader.py) | Domain runtime configuration loader |
| [ppa_orchestrator](../../reference-implementations/ppa-orchestrator.py) | PPA orchestrator engine |
| [signals](signals.md) | Domain-neutral signal processing primitives |

Domain-specific interpreters, monitors, generators, and adapters belong to the
owning pack or capability service; they are not framework library APIs.
