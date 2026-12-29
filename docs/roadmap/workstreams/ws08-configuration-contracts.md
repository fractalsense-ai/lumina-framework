---
title: "WS8. Configuration contracts"
version: 0.1.0
last_updated: 2026-12-29
---

# WS8. Configuration contracts

Roadmap part: [Platform runtime](../README.md#platform-runtime). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | In progress: #105, #106, and #107 landed. The rest of the [YAML removal inventory](#yaml-removal-inventory) is open. |
| Phases | 2–3 |
| Depends on | WS2 |
| First deliverable | Migrate runtime configuration and the domain registry to JSON Schema first; then publish UI, profile, and tool-adapter schemas. |
| Done when | Every item in the [YAML removal inventory](#yaml-removal-inventory) is done: the Framework reads no YAML at runtime, `yaml_loader` and `yaml_converter` are gone, PyYAML is not a dependency, and the profile migration script and legacy-YAML guards are removed. System admin operations move to WS14 rather than being converted to JSON one-for-one. |

## Progress

- [#105](https://github.com/fractalsense-ai/lumina-framework/pull/105): runtime
  configuration and the domain registry moved to schema-validated JSON.
- [#106](https://github.com/fractalsense-ai/lumina-framework/pull/106): pack UI
  sidecars and runtime profiles moved to schema-validated JSON. The profile
  migration script and legacy-YAML guards were removed before merge because
  there are [no live deployments](../README.md#no-live-deployments).
- [#107](https://github.com/fractalsense-ai/lumina-framework/pull/107): tool
  adapter declarations are JSON validated against `tool-adapter-schema-v1.json`.

## YAML removal inventory

From a full scan of tracked files and of every `yaml` reference in `src/`.
With [no live deployments](../README.md#no-live-deployments), each item is converted or
deleted directly.

| Item | Where | Action | WS |
|---|---|---|---|
| Admin operation definitions | `model-packs/system/cfg/admin-operations.yaml` | Replaced by catalog entries, not converted. | WS14 |
| Role and tier defaults | `model-packs/system/cfg/domain-role-defaults.yaml`, `standards/framework-tier-defaults.yaml` (read by `core/domain_roles.py`) | Convert to JSON with a schema; WS13 later replaces fixed tiers with scoped capabilities. | WS8, WS13 |
| System physics duplicate | `model-packs/system/cfg/system-physics.yaml` | Delete; `system-physics.json` is the source. Fix the comment in `core/persona_builder.py` that still points at the YAML. | WS8 |
| Custom YAML loader | `core/yaml_loader.py`, called by `core/domain_roles.py`, `core/adapter_indexer.py`, `core/slm.py`, `ingestion/extractors.py`, `ingestion/service.py` | Delete after its callers move to JSON or retire. | WS8 |
| PyYAML | `pyproject.toml` dependency; imported directly by `retrieval/housekeeper.py` | Remove the dependency. The housekeeper indexes JSON only. | WS8 |
| YAML fallbacks in loaders | `core/adapter_indexer.py` (`domain-physics.yaml`), `retrieval/housekeeper.py` (`*.yaml` discovery) | Remove; only JSON is discovered or read. | WS8 |
| Converter tool | `src/lumina/systools/yaml_converter.py`, `model-packs/system/controllers/yaml_converter.py`, the `lumina-yaml-convert` CLI entry, `docs/1-commands/yaml-to-json-converter.md` | Delete after the conversions above. | WS8 |
| Profile migration and legacy guards | `scripts/migrate-profiles-to-json.py`, `reject_unmigrated_yaml_profile` and its callers, the legacy checks in `persistence/filesystem.py` and the UI config loader, the legacy tool-adapter warning, and their tests | Done: removed in #106 and the tool-adapter slice. | WS8 |
| Tool-adapter repo checks | `model-packs/system/controllers/verify_repo.py` (`check_domain_tool_adapter_linkage`) globs `*/*/domain-physics.json`, so it misses the `modules/<module>/` layout. It also only checks `tool-adapters/` for modules that declare adapters. | Remove the `*.y*ml` rejection together with PyYAML. Fix the glob, scan adapter directories whether or not adapters are declared, and add regression cases for the standard layout. | WS8 |
| Ingestion drafts | `ingestion/service.py` and `daemon/tasks.py` carry drafts as `yaml_content` and parse them on approval | Drafts become JSON validated against the target schema. | WS8, WS12 |
| YAML as an uploaded document type | `ingestion/extractors.py`, `ingestion/service.py`, `services/ingestion/routes.py` | Decided: keep the type. Ingest YAML uploads as plain text and never parse them as configuration, so extraction no longer calls `yaml_loader`. | WS8 |
| Examples | `docs/8-admin/meta-authority-policy-template.yaml`, `examples/invite-onboarding-example.yaml` | Convert to JSON or delete. | WS8 |
| Document integrity manifest | `docs/MANIFEST.yaml` | Decided: Git replaces it. Deleted with its consumers in [WS4](ws04-knowledge-revisions-and-retrieval.md#manifestyaml-replacement). | WS4 |
| Tool-owned files | `.github/workflows/*.yml`, `.github/FUNDING.yml`, `docker-compose.test.yml` | Stay YAML; GitHub and Docker require it. | — |

## Open decisions

None. YAML stays an accepted upload type, ingested as plain text.
