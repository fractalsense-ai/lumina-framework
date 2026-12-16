---
version: 1.2.0
last_updated: 2026-12-12
---

# Scoped HMVC pack layout

The system pack provides framework administration and introspection. The
template pack is an authoring scaffold, not an operational business domain.
Pack manifests use `pack.json`; module sidecars use `module-config.json`.
Runtime configuration, the domain registry, and UI sidecars also use
schema-validated JSON. Profiles and tool-adapter configuration still use YAML.

## Ownership and discovery

| Resource | Location | Role |
|---|---|---|
| Pack identity and module membership | `model-packs/<pack>/pack.json` | Schema-validated pack contract |
| Pack navigation vocabulary | `model-packs/<pack>/domain-physics.json` | Terms used to choose a pack; no operational authority |
| Runtime module map | `cfg/runtime-config.json` | Maps module IDs to module directories and overrides |
| Module configuration | `modules/<module>/module-config.json` | Schema-validated module defaults and configuration |
| Module physics | `modules/<module>/domain-physics.json` | Operational contracts, permissions and module glossary |
| Shared library | `domain-lib/` | Pack-scoped reference material |
| Local library | `modules/<module>/domain-lib/` | Module-specific reference material |
| Controllers | `controllers/` and module adapter declarations | Pack/module-owned deterministic behavior |
| Views | `prompts/`, `web/` and `cfg/ui-config.json` | Human and model presentation |

Pack-manifest entry points are relative to the pack. Paths inside runtime
configuration and the domain registry are relative to the repository root,
not to the file that declares them. See the
[runtime schema](../../standards/runtime-config-schema-v1.json),
[registry schema](../../standards/domain-registry-schema-v1.json),
[UI schema](../../standards/ui-config-schema-v1.json), and
[deployment guide](../8-admin/secrets-and-runtime-config.md#migrate-custom-yaml-configurations).

## Progressive access

1. Use a scope already declared by the actor, workflow or request. Otherwise,
   route against only the registered packs' navigation glossaries.
2. Resolve ambiguity without broadening the actor's access.
3. Use the selected module's physics declaration as its permission-policy
   source and authorize the actor before importing adapters or reading prompts.
4. Activate only the selected module. Unselected module adapters and prompts
   remain declarative and unloaded.
5. Assemble the selected workflow's relevant knowledge and authorized
   capabilities into the prompt context.

Glossary discovery and pack-layout validation do not grant authorization.
Cross-pack capability access uses the owning domain's API; a module must not
read another pack's files directly.

## Validation

The layout check validates the manifest, runtime and UI configuration, module
membership, path containment, pack-physics schema and module glossary
identity without importing adapters:

```powershell
$env:PYTHONPATH = "$PWD\src"
python -c "from pathlib import Path; from lumina.core.pack_layout import validate_pack_layout; [validate_pack_layout(Path.cwd(), p) for p in ('system', 'template')]"
```

This is a structural authoring check, not an authorization decision, code
sandbox or production-readiness guarantee.
