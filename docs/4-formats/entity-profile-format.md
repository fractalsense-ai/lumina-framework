---
version: 1.0.0
last_updated: 2026-12-16
---

# Entity profile format

Runtime entity profiles are JSON documents validated against
[`standards/profile-schema-v1.json`](../../standards/profile-schema-v1.json).
The shared schema checks common identity, preference, state, consent, and
history fields while allowing domain-owned profile fields. A domain pack
remains responsible for the meaning and validation of its own operational
state.

Pack profile templates and user-specific profiles use `.json` files.
Filesystem and database persistence validate profiles on read and write;
invalid JSON or a profile that violates the shared schema fails explicitly.
Transactional state belongs in the relevant system of record, not in
Institutional Memory.
