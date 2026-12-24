---
title: "Restoration Scope Audit"
version: 0.1.0
last_updated: 2026-12-22
---

# Restoration Scope Audit

This audit measures the Framework against the target set in the
[roadmap](README.md): UI-first interaction, the governed task loop, JSON
configuration with JSON Schema, App Packs, core input hygiene, the
enterprise hierarchy (WS13), and the typed operation catalog (WS14). It
sizes the work; it does not authorize removals. Each item is removed only
when its workstream lands and its [retirement prerequisite](README.md#retirements)
is met.

Verdicts:

- **Keep**: fits the target as is.
- **Change**: reusable, but must be reshaped.
- **Retire**: being replaced; remove with its workstream, not before.
- **Move**: belongs in an App Pack or in Lumina Biz.

Evidence: module and file reads, plus a marker scan of every test and
document for chat-era couplings (turn interpretation, NLP pre-interpreters,
SLM command parsing, role-tier command endpoints, YAML, and vertical
fixtures). Verdicts for individual test files and documents are confirmed
when the owning workstream changes them.

## Summary

The execution core is largely reusable: persistence, the System Log and
commit guard, invariant checking, permissions, integrity tooling, the
daemon utilities, and the existing operation handlers. The chat-era layer
around it is what retires: the chat turn pipeline, interpreters, SLM
command parsing, and chat result cards. Two existing pieces already give WS14
a head start:

- `middleware/command_schema_registry.py` validates admin commands against
  the JSON Schemas in `standards/admin-command-schemas/` and denies any
  operation without a schema. That is the seed of the operation catalog.
- `staging/staging_service.py` runs a stage → review → approve lifecycle
  stored on disk with a System Log record on approval. That is the model for
  the durable approval queue that replaces the in-memory `_STAGED_COMMANDS`.

| Area | Keep | Change | Retire | Notes |
|---|---|---|---|---|
| System and template packs | — | Most | Pre-interpreters, interpreter specs, `admin-operations.yaml` | Pack layout moves to App Packs (WS11). |
| `src/lumina` | ~35% | ~45% | ~20% | The retiring code is concentrated in the chat turn path and the SLM. |
| Standards | Most | Admin command schemas, role and RBAC schemas | Turn task graph schema | Vertical business schemas need review. |
| Web client | Dashboard and panels | Chat entry point, plugins | Slash commands, chat action and query cards | — |
| Tests (151 files) | ~90 | ~35 | ~25 | About 40% of the suite is coupled to something that changes. |
| Docs (99 outside slices) | ~45 | ~40 | ~10 | Many concept docs use archived learning-vertical examples. |

## System and template packs

YAML still present: `system/cfg/admin-operations.yaml`,
`system/cfg/domain-role-defaults.yaml`, `system/cfg/system-physics.yaml`
(duplicated by `system-physics.json`), and
`standards/framework-tier-defaults.yaml`. Both packs already use
`pack.json`.

| Item | Verdict | WS | Reason |
|---|---|---|---|
| `system/cfg/admin-operations.yaml` | Retire | WS14 | Natural-language parameter strings written for the SLM. Replaced by catalog entries. |
| `system/cfg/domain-role-defaults.yaml`, `standards/framework-tier-defaults.yaml` | Change | WS8, WS13 | Convert to JSON and replace fixed tiers with capabilities scoped to the hierarchy. |
| `system/cfg/system-physics.yaml` | Retire | WS8 | Duplicate of `system-physics.json`; keep one JSON source. |
| `*/controllers/nlp_pre_interpreter.py` | Retire | WS12 | Replaced by core hygiene and optional pack `hygiene.json`. |
| `system/domain-lib/reference/command-interpreter-spec-v1.md`, `*/turn-interpretation-spec-v1.md` | Retire | WS12, WS14 | Describe retiring interpreters. |
| `system/controllers/yaml_converter.py` | Retire | WS8 | Migration aid only; remove after the last YAML conversion. |
| `system/controllers/runtime_adapters.py`, `template/controllers/runtime_adapters.py` | Change | WS6, WS12 | Drop interpreter and normalizer hooks; keep only contract hooks. |
| `system/controllers/*` integrity, evidence, freeze, and log validators | Change | WS11 | Executable tools leave the pack for MCP servers or core; the pack keeps contracts. |
| `system/domain-lib/sensors/hw_*`, `system_health` | Change | WS11 | Same: tools move out, health contracts stay. |
| `system/web/components/*` (daemon, escalation, ingestion, System Log panels) | Change | WS9 | Useful pages; render from metadata and call catalog operations. |
| `system/web/components/StagedCommandsPanel` | Change | WS14 | Becomes the approval queue view. |
| `*/prompts/domain-persona-v1.md` | Change | WS6 | Neutral assistant guidance for page-launched tasks, not chat-session flow. |
| `template/` overall | Change | WS11 | First App Pack pilot; its README still teaches turn interpretation and pre-interpreters. |

## Source (`src/lumina`)

| Item | Verdict | WS | Reason |
|---|---|---|---|
| `api/routes/chat.py`, `api/processing.py` | Retire | WS6, WS12 | The chat turn pipeline. Replaced by a page-context task entry point and the task loop. |
| `api/runtime_helpers.py` (interpreter hooks) | Change | WS12 | Remove `turn_interpreter_fn` and `nlp_pre_interpreter_fn` resolution. |
| `api/session.py` | Change | WS6 | Task state moves to the task workspace; keep authentication session handling. |
| `api/pipeline/slm_normalizer.py` | Retire | WS12, WS14 | Replaced by schema validation and catalog operations. |
| `api/pipeline/commands.py`, `gates.py`, `payload.py`, `response.py` | Change | WS6, WS14 | Reshape around task-loop step verification and catalog results. |
| `api/routes/admin.py` | Change | WS14 | One catalog endpoint with per-operation policy; replaces three role-tier endpoints, SLM parsing, and `_STAGED_COMMANDS`. |
| `api/routes/ops/*.py` | Change | WS14 | Keep the handlers as the execution core; register each behind its catalog descriptor. |
| `api/structured_content.py` | Retire | WS9, WS14 | Chat cards replaced by generated list views. |
| `api/governance.py` | Change | WS14 | `min_role` metadata becomes catalog capability and scope. |
| `api/config.py`, `api/models.py`, `api/server.py`, `api/middleware.py` | Change | WS6, WS8, WS13 | Drop YAML compatibility after migration, move to task models, and authorize by capability and scope. |
| `auth/auth.py`, `auth/operating_context.py` | Change | WS3, WS13 | Keep identity; extend organization/site scoping into the unit hierarchy with subtree delegation. |
| `middleware/command_schema_registry.py` | Change | WS14 | Seed of the catalog; add output schemas, effect class, capability, scope, and approval policy. |
| `middleware/invariant_checker.py`, `output_validator.py` | Keep | WS6 | Deterministic checks for task-loop step verification. |
| `middleware/nlp_preprocessor.py` | Retire | WS12 | Phase A regex signal extraction. |
| `middleware/pipeline.py` | Change | WS6, WS12 | Drop the NLP stage; keep schema and invariant stages. |
| `staging/*` | Keep | WS14 | On-disk review and approval lifecycle; model for the durable approval queue. |
| `session/blackbox*`, `ring_buffer.py` | Keep | WS5 | Diagnostics; the black-box snapshot decision is still open. |
| `orchestrator/ppa_orchestrator.py`, `contract_drafter.py`, `knowledge_retriever.py` | Change | WS6 | Packet assembly stays; turn-based inputs become task-loop inputs. |
| `orchestrator/actor_resolver.py`, `system_log_writer.py`, `escalation_policy.py` | Change | WS13, WS14 | Add service actors, hierarchy scope, and catalog audit records. |
| `persistence/*` | Keep | WS6, WS14 | Backs the task workspace and approval queue. |
| `core/yaml_loader.py` | Retire | WS8 | After its callers (`domain_roles`, `adapter_indexer`, `ingestion`, `slm`) move to JSON. |
| `core/slm.py` | Retire | WS12, WS14 | SLM admin-command parsing and physics interpretation. |
| `core/slm_ppa_worker.py` | Change | WS6, WS12 | Remove retired work; remaining enrichment runs as governed tasks. |
| `core/nlp.py` | Retire | WS12 | Glossary-first and spaCy routing that serves the pre-pass. |
| `core/runtime_loader.py`, `persona_builder.py` | Change | WS6, WS12 | Remove turn-interpretation prompts and normalizer hooks. |
| `core/config_contracts.py`, `module_config.py`, `profile_config.py`, `policy_validation.py` | Change | WS8, WS13 | Add the tighten-only configuration cascade, separate from the user profile. |
| `core/pack_*`, `domain_registry.py`, `route_compiler.py`, `knowledge_index.py`, `adapter_indexer.py` | Change | WS4, WS11 | Keep scoped routing; adapt to App Pack layout. |
| `core/permissions.py`, `state_machine.py`, `ttl_manager.py`, `session_unlock.py`, `invite_store.py`, `email_sender.py` | Keep | WS3 | Verify against the WS3 authority model. |
| `daemon/scheduler.py`, `tasks.py`, `task_adapter.py` | Change | WS6, WS14 | Jobs run as governed tasks under a service actor with a lease. |
| `daemon/` load, preemption, resource, report utilities | Keep | — | Generic. |
| `ingestion/interpreter.py` | Retire | WS12 | SLM document interpretation; replaced by structured extraction and review. |
| `ingestion/service.py`, `extractors.py`, `retrieval/*` | Change | WS5, WS8, WS12 | Apply hygiene at ingress, drop YAML parsing, keep raw chat out of institutional memory. |
| `system_log/*` | Keep | WS5 | Audit backbone; add catalog audit records. |
| `systools/*`, `cli/`, `lib/`, `tools/` | Keep | WS4 | Integrity and verification tooling; `yaml_converter` retires with WS8. |
| `connector_routing/` | Change | WS5, WS10 | Align with MCP capability servers. |

## Standards

| Item | Verdict | WS | Reason |
|---|---|---|---|
| `admin-command-schemas/*.json` | Change | WS14 | Input schemas exist; consolidate into catalog descriptors. |
| `turn-task-graph-schema-v1.json` | Retire | WS6 | Replaced by execution traces and task workspace records. |
| `role-definition`, `rbac-permission`, `domain-role`, `capability-route-policy` schemas | Change | WS13, WS14 | Add hierarchy scope and delegation; drop fixed tiers. |
| `action-card-schema-v1.json` | Retire | WS9 | Chat cards replaced by generated views. |
| `business-*` and `wellness-intervention` schemas | Review | WS1 | Vertical shapes; keep only provider-neutral contracts in core. |
| Evidence, escalation, System Log, trace, commitment, and state-transaction schemas | Keep | WS6, WS14 | Bind to task and operation audit records. |
| Pack, module, runtime, registry, UI, profile, and tool-adapter schemas | Keep | WS8, WS11 | Current JSON contracts; extend for App Packs. |

## Web client (`src/web`)

| Item | Verdict | WS | Reason |
|---|---|---|---|
| Dashboard, sidebar, panel registry | Keep | WS9 | Page-first foundation. |
| `app.tsx` chat surface | Change | WS6, WS9 | Chat opens from a page and sends page context. |
| `SlashCommandPalette`, `services/slashCommands.ts` | Retire | WS14 | Hard-codes the three role-tier endpoints. |
| `ActionCard`, `ClarificationCard`, `QueryResultCard` | Retire | WS9, WS14 | Replaced by forms, list views, and task-loop prompts. |
| `plugins/*` | Change | WS11 | Register from App Pack UI metadata. |
| Event stream, transcript, journal stores | Change | WS6 | Task workspace and evidence instead of chat transcripts. |

## Tests

No pack has its own `tests/` folder yet; all 151 files live in root
`tests/`. `test_adapter_indexer.py` and `test_group_libraries.py` skip
because archived vertical packs are missing, and `test_invite_flow.py` skips
when the SLM is unavailable.

| Group | Verdict | Files | Change |
|---|---|---|---|
| Turn interpretation and NLP pre-pass | Retire | `test_multi_task_turn_interpreter`, `test_nlp`, `test_nlp_extended`, `test_nlp_context_hooks`, `test_pipeline_fix`, `test_domain_lib_reference_specs` | Delete with WS12. |
| SLM parsing and normalizer | Retire | `test_slm`, `test_pipeline_helpers`, `test_ingestion_interpreter`, `test_admin_command_regressions` | Delete with WS12/WS14; move any still-valid physics checks to schema tests. |
| Chat pipeline and cards | Retire | `test_routes_chat`, `test_api_chat_tool_log_integration`, `test_processing_timing`, `test_structured_content`, `test_three_features`, `test_multi_domain` | Replace with page-context and task-loop tests. |
| YAML tooling | Retire | `test_yaml_converter` | Delete when the converter goes. |
| Admin command path | Rewrite | `test_admin_command`, `test_hitl_command_gate`, `test_pipeline_commands`, `test_list_domains_modules`, `test_physics_sandbox`, `test_invite_flow`, `test_escalation_prevention` | Call catalog operations directly; durable approvals replace staged commands. |
| Fixed role tiers | Rewrite | `test_admin_auth_separation`, `test_admin_ops`, `test_ingestion_service_routes`, `test_domain_authority_isolation`, `test_dynamic_domain_lookup`, `test_group_permissions`, `test_system_log_service_routes` | Assert capability and subtree scope (WS13). |
| Learning-vertical fixtures | Rewrite | `test_cross_domain_synthesis`, `test_domain_isolation`, `test_profile_templates`, `test_admin_ops_profile_rbac`, `test_domain_roles`, `test_module_state_persistence`, `test_scoped_persistence`, `test_knowledge_index`, `test_admin_operations`, `test_adapter_indexer`, `test_adapter_null`, `test_group_libraries`, `test_system_log_writer_coverage`, `test_sqlite_topup`, `test_knowledge_retriever`, `test_daemon_tasks` | Replace education, algebra, and agriculture fixtures with neutral ones. |
| Pack-specific | Move | `test_system_domain`, `test_system_domain_pack`, `test_template_pack`, `test_domain_pack_structure` | Move to pack `tests/` folders with WS11; drop interpreter cases. |
| Session flow | Rewrite | `test_session_handoff`, `test_escalation_unlock`, `test_persona_builder`, `test_slm_ppa_worker` | Follow task state into the workspace. |
| Everything else | Keep | ~90 files: persistence, System Log, commit guard, integrity, telemetry, daemon utilities, connectors, contracts, schemas, pack layout, scoped routing, selective activation, config and profile contracts | Framework behavior that survives. |

Coverage gaps for the new architecture, with no tests today:

- Configuration cascade: tighten-only enforcement and provenance of each value.
- Catalog operations: input and output schemas, effect class, approval policy, and audit record.
- Durable approval queue across restarts.
- Task loop: one-step proposals, tool lease checks, step and time budgets, resume from the workspace.
- Core hygiene at ingress and on tool results, with pack rules that can only tighten.
- Subtree-scoped administration in the enterprise hierarchy.
- Page context passed to the assistant.

## Documentation

| Group | Verdict | Docs | Change |
|---|---|---|---|
| Retiring features | Retire | `7-concepts/multi-task-turn-interpretation`, `nlp-semantic-router`, `command-execution-pipeline`, `slm-compute-distribution`, `8-admin/llm-assisted-governance-adapters` | Mark superseded and link the roadmap section that replaces each. |
| Pipeline descriptions | Rewrite | `README.md` (root), `7-concepts/prompt-packet-assembly`, `api-server-architecture`, `domain-adapter-pattern`, `authoring-a-domain-pack`, `2-syscalls/lumina-api-server`, `api-routes-reference`, `1-commands/installation-and-packaging` | Describe the task loop, page context, and App Packs. |
| Admin and authority | Rewrite | `8-admin/admin-command-schemas`, `governance-dashboard`, `rbac-administration`, `domain-authority-roles`, `system-domain-operations`, `5-standards/rbac-spec`, `7-concepts/microservice-boundaries`, `1-commands/list-*` | Describe the catalog and subtree-scoped administration. |
| Vertical examples | Update | `lumina-framework-ontology`, `domain-profile-spec`, `domain-evidence-extension`, `dsa-framework`, `orchestrator-system-prompt`, `3-functions/domain-state-lib`, `group-libraries-and-tools`, `graceful-degradation`, `cross-domain-synthesis`, `baseline-before-escalation`, `evaluation-harness` | Replace education, algebra, and agriculture examples with neutral ones. |
| YAML snippets | Update | `artifact-manifest-format`, `document-versioning-policy`, `global-system-prompt`, `manifest-regen-policy`, `lumina-core`, `1-commands/yaml-to-json-converter` | Show JSON; describe the converter as a migration aid only. |
| Terminology | Update | Docs using "model pack" or "neuro-symbolic" | "App Pack" and "governed intelligence platform". |
| Everything else | Keep | Persistence, System Log, telemetry, integrity, escalation, physics sandbox, zero trust, scoped pack layout | Still accurate. |

Roadmap slices:

- Slices 07–24, 26, 27, and 30 are delivered records and stay as history.
- Slices 01–06 are marked Active but describe the coding-agent era; mark them
  historical.
- Slice 25 (global task graph) is superseded by the task loop.
- Slices 31–36 (business ops, ERPNext, auto repair, single-box deployment)
  belong to Lumina Biz, except the provider-neutral connector work already
  covered by WS5.

## Order of retirement

Some items must change together or in sequence:

1. WS14 catalog and durable approvals land before `slm_parse_admin_command`,
   the SLM normalizer, `admin-operations.yaml`, the slash commands, and the
   three role-tier endpoints are removed.
2. Task workspace and task-loop entry point land before the chat turn
   pipeline, session task initialization, and the turn interpreter are
   removed.
3. Core hygiene lands before the NLP pre-interpreters, `nlp_preprocessor`,
   and `core/nlp.py` are removed.
4. The last YAML callers move to JSON before `yaml_loader` and
   `yaml_converter` are removed.
5. Daemon jobs run under a service actor before their SLM task paths are
   removed.
6. Retired tests are deleted in the same change as the feature they cover;
   replacement tests for the new behavior land first.
