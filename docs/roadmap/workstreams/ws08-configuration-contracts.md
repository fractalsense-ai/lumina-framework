---
title: "WS8. Configuration contracts"
version: 0.3.0
last_updated: 2026-12-30
---

# WS8. Configuration contracts

Roadmap part: [Platform runtime](../README.md#platform-runtime). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | In progress: #105, #106, #107, and the first cleanup PR landed. The rest of the [YAML removal inventory](#yaml-removal-inventory) is open. |
| Phases | 2–3 |
| Depends on | WS2 |
| First deliverable | Migrate runtime configuration and the domain registry to JSON Schema first; then publish UI, profile, and tool-adapter schemas. |
| Done when | Every item the [YAML removal inventory](#yaml-removal-inventory) assigns to WS8 is done. The Framework reads no YAML at runtime except `standards/framework-tier-defaults.yaml` through `core/domain_roles.py`, and `yaml_converter` is gone. Deleting that file, `yaml_loader`, and PyYAML is a [WS13](ws13-enterprise-hierarchy-and-provisioning.md#role-model) completion criterion, not a WS8 one, so WS8 does not wait on WS13. |

## Progress

- [#105](https://github.com/fractalsense-ai/lumina-framework/pull/105): runtime
  configuration and the domain registry moved to schema-validated JSON.
- [#106](https://github.com/fractalsense-ai/lumina-framework/pull/106): pack UI
  sidecars and runtime profiles moved to schema-validated JSON. The profile
  migration script and legacy-YAML guards were removed before merge because
  there are [no live deployments](../README.md#no-live-deployments).
- [#107](https://github.com/fractalsense-ai/lumina-framework/pull/107): tool
  adapter declarations are JSON validated against `tool-adapter-schema-v1.json`.
- Cleanup PR 1: deleted `system-physics.yaml`, `domain-role-defaults.yaml`,
  and both example YAMLs. Docs now treat `system-physics.json` as the source,
  edited directly and validated against its schema, which gained the
  `universal_base_identity` property the file already used. The YAML-only
  `deterministic_gating_contract` section was dropped: nothing read it, and
  it described pipeline stages the [governed runtime](ws14-typed-operation-catalog.md)
  retires.

## YAML removal inventory

From a full scan of tracked files and of every `yaml` reference in `src/`.
With [no live deployments](../README.md#no-live-deployments), each item is converted or
deleted directly.

| Item | Where | Action | WS |
|---|---|---|---|
| Admin operation definitions | `model-packs/system/cfg/admin-operations.yaml`, read by the SLM admin-command parser in `core/slm.py` and by its command validation in `model-packs/system/controllers/tool_adapters.py` | Not converted. No deployment runs an SLM, and WS14 replaces the admin-command parser, so in WS8 both readers stop reading the file; `slm.py` uses its built-in fallback list. The rest of `core/slm.py` stays until [WS12](ws12-input-hygiene-and-interpreter-retirement.md) and WS14 retire it. The file stays as WS14's checklist until catalog entries replace it. | WS8, WS14 |
| Unused role defaults | `model-packs/system/cfg/domain-role-defaults.yaml` | Done: deleted; nothing read it. | WS8 |
| Fixed tier ladder | `standards/framework-tier-defaults.yaml`, read by `core/domain_roles.py` | Not converted. WS13 replaces fixed tiers with [roles granted at hierarchy nodes](ws13-enterprise-hierarchy-and-provisioning.md#role-model) and deletes the file. | WS13 |
| System physics duplicate | `model-packs/system/cfg/system-physics.yaml` | Done: deleted; `system-physics.json` is the source. Its YAML-only `deterministic_gating_contract` section was unused and dropped. | WS8 |
| Custom YAML loader | `core/yaml_loader.py`, called by `core/domain_roles.py`, `core/adapter_indexer.py`, `core/slm.py`, `ingestion/extractors.py`, `ingestion/service.py`, and the uncalled `load_yaml` helper in `model-packs/system/controllers/verify_repo.py` | WS8 removes every other caller and deletes the uncalled helper. `core/domain_roles.py` keeps it until WS13 deletes the tier file; delete the loader then. | WS8, WS13 |
| PyYAML | `pyproject.toml` dependency; imported directly by `retrieval/housekeeper.py` and `model-packs/system/controllers/tool_adapters.py` | The housekeeper indexes JSON only, and `tool_adapters.py` stops parsing `admin-operations.yaml` (both WS8). Remove the dependency together with `yaml_loader`. | WS8, WS13 |
| YAML fallbacks in loaders | `core/adapter_indexer.py` (`domain-physics.yaml`), `retrieval/housekeeper.py` (`*.yaml` discovery) | Remove; only JSON is discovered or read. | WS8 |
| Converter tool | `src/lumina/systools/yaml_converter.py`, `model-packs/system/controllers/yaml_converter.py`, the `lumina-yaml-convert` CLI entry, `docs/1-commands/yaml-to-json-converter.md`, and the YAML-to-JSON step in `model-packs/template/README.md` | Delete after the conversions above. | WS8 |
| Profile migration and legacy guards | `scripts/migrate-profiles-to-json.py`, `reject_unmigrated_yaml_profile` and its callers, the legacy checks in `persistence/filesystem.py` and the UI config loader, the legacy tool-adapter warning, and their tests | Done: removed in #106 and the tool-adapter slice. | WS8 |
| Tool-adapter repo checks | `model-packs/system/controllers/verify_repo.py` (`check_domain_tool_adapter_linkage`) globs `*/*/domain-physics.json`, so it misses the `modules/<module>/` layout. It also only checks `tool-adapters/` for modules that declare adapters. | Remove the `*.y*ml` rejection together with PyYAML. Fix the glob, scan adapter directories whether or not adapters are declared, and add regression cases for the standard layout. | WS8 |
| Ingestion drafts | `ingestion/service.py` and `daemon/tasks.py` carry drafts as `yaml_content` and parse them on approval | Drafts become JSON validated against the target schema. | WS8, WS12 |
| YAML as an uploaded document type | `ingestion/extractors.py`, `ingestion/service.py`, `services/ingestion/routes.py` | Decided: keep the type. Ingest YAML uploads as plain text and never parse them as configuration, so extraction no longer calls `yaml_loader`. | WS8 |
| Examples | `docs/8-admin/meta-authority-policy-template.yaml`, `examples/invite-onboarding-example.yaml` | Done: deleted. The invite flow is covered by the API routes reference. | WS8 |
| Document integrity manifest | `docs/MANIFEST.yaml` | Decided: Git replaces it. Deleted with its consumers in [WS4](ws04-knowledge-revisions-and-retrieval.md#manifestyaml-replacement). | WS4 |
| Tool-owned files | `.github/workflows/*.yml`, `.github/FUNDING.yml`, `docker-compose.test.yml` | Stay YAML; GitHub and Docker require it. | — |

## Open decisions

None. YAML stays an accepted upload type, ingested as plain text. Files the
redesign replaces are not converted: WS13 deletes the fixed tier ladder, and
the SLM admin-command parser and its validation stop reading `admin-operations.yaml`.
