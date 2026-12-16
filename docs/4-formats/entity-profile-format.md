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

To migrate existing filesystem profile YAML files, first run a validation-only
preview:

```powershell
python scripts/migrate-profiles-to-json.py
```

After reviewing the proposed destinations, apply the conversion explicitly:

```powershell
python scripts/migrate-profiles-to-json.py --apply
```

The migration preserves each YAML source and refuses to overwrite an existing
JSON destination. Flat `<user>.yaml` files map to
`<user>/default.json`; hierarchical `<user>/<domain>.yaml` files map to
`<user>/<domain>.json`. Runtime profile loading does not fall back to YAML; an
unmigrated profile reports the migration command rather than silently
initializing a fresh profile.
