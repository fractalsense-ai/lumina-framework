---
title: "Restoration Scope Audit"
version: 0.6.0
last_updated: 2027-01-02
---

# Restoration Scope Audit

This audit measures the Framework against the target set in the
[roadmap](README.md): UI-first interaction, the governed task loop, JSON
configuration with JSON Schema, App Packs, core input hygiene, the
enterprise hierarchy (WS13), and the typed operation catalog (WS14). It
sizes the work; it does not authorize removals. Each item is removed only
when its workstream lands and its [retirement prerequisite](workstreams/ws12-input-hygiene-and-interpreter-retirement.md#retirements)
is met.

Verdicts:

- **Keep**: fits the target as is.
- **Change**: reusable, but must be reshaped.
- **Retire**: being replaced; remove with its workstream, not before.
- **Move**: belongs in an App Pack or in Lumina Biz.

Evidence: every test file and document was reviewed individually. For each
test file that means its `lumina` imports, its module docstring, its test
class and function names, and a count of chat-era markers: turn
interpretation, NLP pre-interpreters, SLM parsing, chat routes, role-tier
command endpoints, YAML, session state, and learning-vertical terms. Files
with ambiguous results were read directly. For each document that means its
title and the same marker counts, with direct reads where the marker count
alone did not decide. The Tests and Documentation sections list every file
with its verdict; nothing is grouped under "everything else".

The pack, source, standards, and web client tables are by module group, not
by file. Those groups are named in full, so the scope is complete, but the
verdict for an individual module inside a group can still differ when its
workstream starts.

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
| `src/lumina` | Persistence, System Log, staging, invariants, permissions, tooling | API, session, orchestrator, daemon, config, auth | Chat turn path, SLM, NLP pre-pass, ingestion interpreter, `yaml_loader` | Per module group below. |
| Standards | Most | Admin command schemas, role and RBAC schemas | Turn task graph schema, action card schema | Vertical business schemas need review. |
| Web client | Dashboard and panels | Chat entry point, plugins | Slash commands, chat action and query cards | — |
| Tests: 150 files, 2,936 cases | 78 files (21 only rename vertical labels) | 50 rewrite, 4 move | 18 | 72 files change; each is listed below. |
| Docs: 103 outside `slices/` | 35 | 36 update, 26 rewrite | 6 | Each is listed below. |
| Roadmap slices: 36 | 21 | 8 mark as history, 4 update | — | 3 move to Lumina Biz. |

## System and template packs

YAML still present: `system/cfg/admin-operations.yaml`,
`system/cfg/domain-role-defaults.yaml`, `system/cfg/system-physics.yaml`
(duplicated by `system-physics.json`), and
`standards/framework-tier-defaults.yaml`. Both packs already use
`pack.json`. The roadmap's
[YAML removal inventory](workstreams/ws08-configuration-contracts.md#yaml-removal-inventory) covers every
remaining YAML file and code path, including those in `src/`. Lumina has
never had a live deployment
([no live deployments](README.md#no-live-deployments)). Every
migration-related verdict here is therefore "delete now", with no
migration window.

| Item | Verdict | WS | Reason |
|---|---|---|---|
| `system/cfg/admin-operations.yaml` | Retire | WS14 | Natural-language parameter strings written for the SLM. Replaced by catalog entries. |
| `system/cfg/domain-role-defaults.yaml` | Retire | WS8 | Nothing reads it. |
| `standards/framework-tier-defaults.yaml` | Retire | WS13 | Not converted; replaced by [roles granted at hierarchy nodes](workstreams/ws13-enterprise-hierarchy-and-provisioning.md#role-model). |
| `system/cfg/system-physics.yaml` | Retire | WS8 | Duplicate of `system-physics.json`; keep one JSON source. |
| `*/controllers/nlp_pre_interpreter.py` | Retire | WS12 | Replaced by core hygiene and optional pack `hygiene.json`. |
| `system/domain-lib/reference/command-interpreter-spec-v1.md`, `*/turn-interpretation-spec-v1.md` | Retire | WS12, WS14 | Describe retiring interpreters. |
| `system/controllers/yaml_converter.py` | Retire | WS8 | Remove after the in-repo YAML is converted; there is no live data to migrate. |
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
| `api/config.py`, `api/models.py`, `api/server.py`, `api/middleware.py` | Change | WS6, WS8, WS13 | Remove the legacy-YAML profile guard, move to task models, and authorize by capability and scope. |
| `api/llm.py` | Change | WS5, WS6 | Keep the provider adapters; replace the process-wide `LUMINA_LLM_PROVIDER` with inference-profile binding resolution ([WS5](workstreams/ws05-governed-mcp-capabilities.md#inference-capabilities)). |
| `retrieval/embedder.py` and embedding settings in `api/config.py` | Change | WS4 | Default to in-process MiniLM; Ollama becomes an optional `inference.embed@1` binding. |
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
| `core/yaml_loader.py` | Retire | WS8, WS13 | WS8 removes the `adapter_indexer`, `ingestion`, `slm`, and `verify_repo` callers; the loader is deleted with `domain_roles`' tier file in WS13. |
| `core/slm.py` | Retire | WS12, WS14 | SLM admin-command parsing and physics interpretation. |
| `core/slm_ppa_worker.py` | Change | WS6, WS12 | Remove retired work; remaining enrichment runs as governed tasks. |
| `core/nlp.py` | Change | WS2, WS4 | Keep `classify_domain` (lexical passes plus a MiniLM fallback replacing the spaCy pass) and `search_domain` as on-demand retrieval. Remove spaCy, `split_sentences`, and `tokenize`. See [resolution order](workstreams/ws02-scoped-routing-and-hmvc.md#resolution-order). |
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
| `connector_routing/` | Change | WS5, WS10 | Becomes capability binding resolution keyed by hierarchy node; keep its precedence and reason codes and wire it into capability execution. It reads node-owned connection and binding records and has no authority to change them ([WS5](workstreams/ws05-governed-mcp-capabilities.md#capability-contracts-and-integrations)). |

## Standards

| Item | Verdict | WS | Reason |
|---|---|---|---|
| `admin-command-schemas/*.json` | Change | WS14 | Input schemas exist; consolidate into catalog descriptors. |
| `turn-task-graph-schema-v1.json` | Retire | WS6 | Replaced by execution traces and task workspace records. |
| `role-definition`, `rbac-permission`, `domain-role`, `capability-route-policy` schemas | Change | WS13, WS14 | Add hierarchy scope and delegation; drop fixed tiers. |
| `action-card-schema-v1.json` | Retire | WS9 | Chat cards replaced by generated views. |
| `business-system-connector-manifest`, `connector-registry-entry`, `connector-*` schemas | Change | WS5 | Become the integration-package manifest and node-scoped connection record; drop the closed vertical `capability_namespace` enum ([WS5](workstreams/ws05-governed-mcp-capabilities.md#capability-contracts-and-integrations)). |
| Other `business-*` and `wellness-intervention` schemas | Review | WS1 | Vertical shapes; keep only provider-neutral contracts in core. |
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

No pack has its own `tests/` folder yet; all 150 files live in root
`tests/`. `test_adapter_indexer.py` and `test_group_libraries.py` skip
because archived vertical packs are missing, and `test_invite_flow.py` skips
when the SLM is unavailable.

Verdicts:

- **Keep**: assertions stay as they are.
- **Keep+L**: assertions stay; only learning-vertical label strings such as
  `domain_id="education"` or `student_id` change to neutral ones.
- **Rewrite**: some cases change. The reason column names which cases stay
  and which go.
- **Retire**: the whole file is deleted with its feature, in the same change
  that lands the replacement tests.
- **Move**: moves to the pack's own `tests/` folder (WS11).

| Verdict | Files | Cases in those files |
|---|---|---|
| Keep | 57 | 841 |
| Keep+L | 21 | 461 |
| Rewrite | 50 | 1,222 |
| Retire | 18 | 291 |
| Move | 4 | 121 |
| Total | 150 | 2,936 |

Case counts are the test functions in each file, before parametrization. For
a Rewrite file the count covers the whole file, not only the cases that
change.

### Admin commands

| File | Tests | Verdict | WS | Reason and replacement |
|---|---|---|---|---|
| `test_admin_command` | 21 | Rewrite | WS14 | RBAC and dispatch cases become catalog endpoint tests; SLM translation cases are deleted. |
| `test_admin_command_regressions` | 6 | Retire | WS14 | Regressions in SLM normalizer hooks and `governed_modules` parsing; the code path is removed. |
| `test_hitl_command_gate` | 16 | Rewrite | WS14 | Stage → resolve flow through `/api/admin/command` becomes the durable approval queue. |
| `test_pipeline_commands` | 15 | Rewrite | WS14 | `build_command_content` reshapes into catalog result rendering. |
| `test_list_domains_modules` | 6 | Rewrite | WS14 | HITL-exempt operations become read-only catalog operations (effect class `read`). |
| `test_physics_sandbox` | 10 | Rewrite | WS14 | Sandbox simulation stays; the command-endpoint plumbing becomes a catalog operation. |
| `test_invite_flow` | 25 | Rewrite | WS14 | Invite store and setup-password cases keep; `TestInviteUserHITLCommand` moves to the catalog. Skips without the SLM today. |
| `test_three_features` | 29 | Rewrite | WS14, WS6 | `list_commands` becomes catalog discovery; identity grounding follows `persona_builder`; chat degradation cases are deleted. |
| `test_graceful_degradation` | 3 | Retire | WS14 | Clarification responses for auto-stage failures; replaced by catalog validation errors. |
| `test_system_query_promotion` | 3 | Retire | WS14 | Promotes chat text like "what commands do I have?" to `admin_command`; replaced by catalog discovery. |
| `test_command_schema_registry` | 49 | Keep+L | WS14 | Default-deny schema validation is the catalog seed; extend with output schema, effect class, and approval policy. |
| `test_staging_service` | 23 | Keep | WS14 | On-disk stage → approve lifecycle; model for the durable queue. |
| `test_admin_daemon_ops` | 17 | Keep+L | WS14 | Daemon operation handlers stay behind catalog descriptors. |
| `test_admin_ops` | 51 | Rewrite | WS13, WS14 | Handlers stay; 41 fixed-role assertions move to capability and subtree scope. |
| `test_admin_ops_profile_rbac` | 27 | Rewrite | WS13 | `admin_rbac` changes from fixed tiers to scoped capabilities; profile cases keep. |
| `test_admin_endpoints` | 33 | Rewrite | WS13, WS14 | User and pack lifecycle endpoints move behind catalog operations with scope checks. |
| `test_admin_operations` | 21 | Keep+L | WS14 | System Log record builders for operations; add catalog audit fields. |

### Authority and roles

| File | Tests | Verdict | WS | Reason and replacement |
|---|---|---|---|---|
| `test_admin_auth_separation` | 45 | Rewrite | WS13 | Separate admin and user token tracks become capability and subtree scope. |
| `test_api_auth_middleware` | 30 | Rewrite | WS13 | Three-track middleware helpers become one scoped authorization check. |
| `test_api_auth_integration` | 4 | Rewrite | WS13 | Root bootstrap and tier gating follow WS13; operating-context switching keeps. Points at an archived pack config. |
| `test_domain_authority_isolation` | 23 | Rewrite | WS13 | Domain-authority token isolation becomes subtree delegation. |
| `test_escalation_prevention` | 12 | Rewrite | WS13 | Token-scope tampering cases keep; tier-endpoint cases follow the catalog. |
| `test_domain_registry` | 19 | Rewrite | WS13 | Role-based default domain resolution becomes scope-based. |
| `test_domain_roles` | 55 | Rewrite | WS13, WS8 | Domain role overlay becomes hierarchy capabilities; YAML loading leaves; archived pack fixture. |
| `test_dynamic_domain_lookup` | 51 | Rewrite | WS13, WS14 | Prefix resolution keeps; discovery operations and tier gating change. |
| `test_group_permissions` | 25 | Rewrite | WS13 | Domain-defined groups fold into hierarchy-scoped capabilities. |
| `test_domain_isolation` | 23 | Rewrite | WS13 | Zero-trust module governance keeps its intent; 92 vertical references and two archived pack paths. |
| `test_hierarchy_visibility` | 8 | Keep | WS13 | Already uses a neutral four-level fixture; extend to subtree administration. |
| `test_permissions` | 20 | Keep | WS3, WS13 | Permission resolution primitives; extend for capability scope. |
| `test_auth` | 23 | Keep | WS3 | Token and password primitives. |
| `test_consent_persistence` | 10 | Keep+L | WS3 | Consent storage and gate. |
| `test_system_log_service_routes` | 38 | Rewrite | WS13 | Log query scoping by fixed role becomes subtree scope. |
| `test_ingestion_service_routes` | 35 | Rewrite | WS13 | 26 fixed-role assertions; authorization becomes scoped capability. |

### Chat turn path

| File | Tests | Verdict | WS | Reason and replacement |
|---|---|---|---|---|
| `test_routes_chat` | 11 | Retire | WS6 | `/api/chat` turn route; replaced by page-context task entry tests. |
| `test_api_chat_tool_log_integration` | 7 | Retire | WS6 | Tool-call logging through a chat turn; replaced by task-loop tool lease and audit tests. |
| `test_processing_timing` | 2 | Retire | WS6 | Chat response latency; replaced by step and time budget tests. |
| `test_pipeline_interceptors` | 24 | Retire | WS6, WS12 | Turn-0, greeting, and glossary interceptors for chat turns. |
| `test_glossary_detection` | 21 | Retire | WS12 | Chat glossary-question detection with algebra fixtures and an archived pack config. |
| `test_structured_content` | 31 | Retire | WS9, WS14 | Action-card builders; replaced by generated list views and catalog results. |
| `test_multi_domain` | 18 | Rewrite | WS6 | Domain listing and info endpoints keep; chat routing cases go to the task entry point. |
| `test_invariant_source_and_verification` | 5 | Rewrite | WS6 | Module-physics invariant source moves from `processing.py` to step verification. |
| `test_pipeline_helpers` | 30 | Rewrite | WS12, WS14 | `response.*` cases keep; `slm_normalizer` cases are deleted. |
| `test_runtime_helpers_coercion` | 51 | Rewrite | WS6, WS12 | Coercion and tool-call policy keep; `normalize_turn_data` cases are deleted. |

### Interpreters and SLM

| File | Tests | Verdict | WS | Reason and replacement |
|---|---|---|---|---|
| `test_multi_task_turn_interpreter` | 16 | Retire | WS6, WS12 | Turn interpreter and turn task graph schema; replaced by one-step proposal tests. |
| `test_pipeline_fix` | 10 | Retire | WS6, WS12 | Turn interpretation and governance SLM routing in the chat pipeline. |
| `test_nlp` | 26 | Rewrite | WS2 | Keep domain classifier tests; drop spaCy primitive tests; add resolution-order, degradation, and no-model-on-deterministic-path tests. |
| `test_nlp_extended` | 7 | Retire | WS12 | Same module, error paths. |
| `test_nlp_context_hooks` | 4 | Retire | WS12 | `_apply_nlp_context_enrichment` in the chat pipeline. |
| `test_domain_lib_reference_specs` | 7 | Retire | WS12 | Validates turn and command interpreter spec files that retire. |
| `test_slm` | 92 | Retire | WS12, WS14 | `core/slm.py`: admin-command parsing, physics interpretation. Move any surviving glossary rendering checks first. |
| `test_slm_ppa_worker` | 17 | Rewrite | WS6 | Remaining enrichment runs as a governed task under a service actor. |
| `test_persona_builder` | 29 | Rewrite | WS6, WS12 | Universal identity keeps; command-translator and physics-interpreter directives are deleted. |

### Session and task state

| File | Tests | Verdict | WS | Reason and replacement |
|---|---|---|---|---|
| `test_session_handoff` | 9 | Rewrite | WS6 | Sealed chat transcripts become task workspace snapshots. |
| `test_transcript_seal` | 11 | Rewrite | WS6 | HMAC seal primitive stays; cases move to workspace records. |
| `test_escalation_unlock` | 35 | Rewrite | WS6 | PIN unlock keeps; `TestFrozenSessionChatFlow` becomes a frozen-task case. |
| `test_default_current_task` | 2 | Rewrite | WS6 | Pack task initializers become task-loop entry with page context. |
| `test_round2_fixes` | 4 | Rewrite | WS6 | Session-close profile flush becomes workspace persistence. |
| `test_escalation_policy` | 7 | Keep+L | WS6 | Pack-declared escalation policy with a neutral fixture domain. |
| `test_sse_and_events` | 8 | Rewrite | WS9, WS13 | Event stream stays for the UI; role-tier token cases move to scope. |
| `test_blackbox` | 13 | Keep | WS5 | Diagnostics; the snapshot decision is still open. |
| `test_ring_buffer` | 13 | Keep+L | WS5 | Bounded buffer. |

### Persistence

| File | Tests | Verdict | WS | Reason and replacement |
|---|---|---|---|---|
| `test_persistence_filesystem` | 3 | Keep | WS6 | Adapter contract. |
| `test_persistence_null_adapter` | 3 | Keep | WS6 | Adapter contract. |
| `test_persistence_sqlite` | 3 | Keep | WS6 | Adapter contract. |
| `test_adapter_null` | 22 | Keep+L | WS6 | Null adapter branches. |
| `test_filesystem_extended` | 32 | Keep+L | WS6, WS8 | Filesystem adapter and JSON profile contract. |
| `test_sqlite_extended` | 25 | Keep+L | WS6 | SQLite adapter. |
| `test_sqlite_topup` | 36 | Keep+L | WS6 | SQLite adapter branches. |
| `test_module_state_persistence` | 22 | Keep+L | WS6 | Per-actor module state across all adapters. |
| `test_scoped_persistence` | 48 | Keep+L | WS5, WS13 | Three-tier ledger routing; extend to unit hierarchy. |
| `test_profile_templates` | 21 | Keep+L | WS8 | Base → domain → role profile layering; stays separate from the configuration cascade. |

### System Log and audit

| File | Tests | Verdict | WS | Reason and replacement |
|---|---|---|---|---|
| `test_alert_store` | 7 | Keep | WS5 | — |
| `test_audit_scanner` | 16 | Keep | WS5 | — |
| `test_commit_guard` | 30 | Keep | WS5 | Commit enforcement. |
| `test_log_bus` | 9 | Keep | WS5 | — |
| `test_log_event_payload` | 11 | Keep | WS5 | — |
| `test_log_router` | 7 | Keep | WS5 | — |
| `test_system_log_integrity` | 28 | Keep+L | WS5 | Ledger hash chain end to end. |
| `test_system_log_rename` | 15 | Keep | WS5 | Guards the CTL → System Log rename. |
| `test_system_log_validator_commands` | 24 | Keep | WS5 | — |
| `test_system_log_validator_extended` | 14 | Keep+L | WS5 | — |
| `test_system_log_writer_coverage` | 19 | Keep+L | WS5, WS14 | Add catalog audit records. |
| `test_system_physics_commitment` | 6 | Keep+L | WS5 | — |
| `test_telemetry_mask` | 29 | Keep | WS5 | — |
| `test_novel_synthesis` | 10 | Keep | WS6 | Trace event metadata and escalation trigger. |

### Middleware and orchestration

| File | Tests | Verdict | WS | Reason and replacement |
|---|---|---|---|---|
| `test_inspection_middleware` | 82 | Rewrite | WS6, WS12 | Pipeline, invariant, and output-validator cases keep; `nlp_preprocessor` cases are deleted. |
| `test_ppa_check_exprs` | 20 | Keep | WS6 | Invariant expression evaluation. |
| `test_ppa_orchestrator` | 9 | Keep+L | WS6 | Standing-order and counter behavior. |
| `test_knowledge_retriever` | 11 | Rewrite | WS6 | Grounding retrieval keeps; vertical glossary content fixtures are replaced. |
| `test_route_compiler` | 20 | Keep | WS4 | — |
| `test_llm_providers` | 38 | Keep | WS6 | Provider dispatch. Six cases fail locally without optional SDKs. |
| `test_utils_templates` | 16 | Keep+L | WS6 | — |
| `test_verbose_formatter` | 15 | Keep | — | Logging formatter. |

### Daemon

| File | Tests | Verdict | WS | Reason and replacement |
|---|---|---|---|---|
| `test_daemon_tasks` | 30 | Rewrite | WS6 | Jobs run under a service actor with a lease; replace vertical glossary content. |
| `test_nightcycle` | 44 | Rewrite | WS6, WS12 | Scheduler and registry keep; `TestSlmHintGeneration` is deleted. |
| `test_nightcycle_context_crawler` | 17 | Rewrite | WS6, WS12 | SLM cases are deleted; the crawler runs as a governed task. |
| `test_nightcycle_gated_staging` | 19 | Rewrite | WS6, WS12 | Never-auto-commit invariant keeps; SLM cases are deleted. |
| `test_task_adapter` | 12 | Rewrite | WS6 | Per-domain runs become governed tasks. |
| `test_cross_domain_synthesis` | 38 | Rewrite | WS6 | Dual-approval proposals keep; 62 vertical content fixtures are replaced. |
| `test_load_estimator` | 7 | Keep | — | — |
| `test_preemption` | 10 | Keep | — | — |
| `test_resource_monitor` | 11 | Keep | — | — |
| `test_telemetry_window` | 15 | Keep | — | — |
| `test_logic_scraper` | 26 | Keep+L | WS6 | Probing tool; runs as a governed task later. |

### Knowledge and ingestion

| File | Tests | Verdict | WS | Reason and replacement |
|---|---|---|---|---|
| `test_knowledge_index` | 18 | Rewrite | WS4, WS12 | Index build keeps; `TestNlpGlossaryRouting` is deleted; vertical glossary fixtures are replaced. |
| `test_scoped_glossary_routing` | 9 | Keep | WS4 | Scoped glossary routing gates. |
| `test_adapter_indexer` | 25 | Rewrite | WS4, WS11 | Skips today: archived packs are missing. Needs a neutral fixture pack. |
| `test_group_libraries` | 20 | Rewrite | WS11 | Skips today for the same reason; groups move to App Packs. |
| `test_retrieval` | 55 | Keep | WS5 | Embedder, vector store, housekeeper. |
| `test_edge_vectorization` | 20 | Keep+L | WS5 | — |
| `test_institutional_memory` | 10 | Keep | WS5 | — |
| `test_ingestion` | 44 | Rewrite | WS12 | Extractors and service lifecycle keep; `TestInterpreter` is deleted. |
| `test_ingestion_interpreter` | 5 | Retire | WS12 | `ingestion/interpreter.py` SLM document interpretation. |
| `test_extractors` | 15 | Keep | WS12 | Apply hygiene at ingress later. |

### Packs and configuration

| File | Tests | Verdict | WS | Reason and replacement |
|---|---|---|---|---|
| `test_system_domain` | 74 | Move | WS11, WS12 | To `model-packs/system/tests/`; 21 turn-interpreter and 23 pre-interpreter references are deleted. |
| `test_system_domain_pack` | 10 | Move | WS11 | Pack structure and shim imports. |
| `test_system_evidence_commit_and_teardown` | 5 | Move | WS11 | Loads System pack controllers directly. |
| `test_template_pack` | 32 | Move | WS11, WS12 | To the template pack; adapter-callable and interpreter cases change. |
| `test_domain_pack_structure` | 9 | Rewrite | WS11 | Becomes the App Pack layout check over installed packs. |
| `test_pack_identity` | 3 | Keep | WS11 | — |
| `test_pack_layout` | 6 | Keep | WS11 | Extend for App Pack layout. |
| `test_pack_manifest` | 4 | Keep | WS11 | Extend for `plugin.json`. |
| `test_selective_activation` | 9 | Keep | WS4 | — |
| `test_framework_boundary` | 3 | Keep | WS1 | Guards `src/` against vertical references. |
| `test_runtime_loader_yaml` | 15 | Rewrite | WS8 | Becomes a JSON-only runtime guard when `yaml_loader` retires; keep UI config cases. |
| `test_schema_versioning` | 17 | Rewrite | WS8 | Drop YAML artifact cases. |
| `test_yaml_converter` | 16 | Retire | WS8 | Removed with the converter. |
| `test_file_writer` | 11 | Keep | WS14 | Atomic writes. |
| `test_template_registry` | 12 | Keep | — | — |
| `test_ttl_manager` | 24 | Keep | WS3 | — |
| `test_state_machine` | 51 | Keep | WS6 | State transaction kernel. |
| `test_services_registry` | 7 | Keep | — | — |
| `test_routes_panels` | 23 | Keep | WS9 | Panel routes, including the #106 profile guards. |
| `test_routes_dashboard` | 9 | Rewrite | WS9 | Dashboard stays; fixture points at an archived pack config. |

### Contracts and connectors

| File | Tests | Verdict | WS | Reason and replacement |
|---|---|---|---|---|
| `test_business_system_contract_schemas` | 16 | Keep | WS5, WS1 | Follows the WS1 review of `business-*` schemas. |
| `test_business_system_fixture_validation` | 12 | Keep | WS5, WS1 | Same. |
| `test_connector_routing` | 9 | Keep | WS5, WS10 | — |
| `test_connector_routing_contracts` | 5 | Keep | WS5, WS10 | — |
| `test_memory_record_schemas` | 5 | Keep | WS5 | — |

### Tooling

| File | Tests | Verdict | WS | Reason and replacement |
|---|---|---|---|---|
| `test_cli_entry_points` | 12 | Keep | WS4 | — |
| `test_cli_tools` | 9 | Keep | WS4 | — |
| `test_manifest_integrity` | 20 | Retire | WS4 | Git replaces `docs/MANIFEST.yaml`. |
| `test_security_freeze` | 15 | Keep | WS4 | — |
| `test_verify_repo` | 30 | Keep | WS4 | — |
| `test_verify_repo_checkers` | 21 | Keep | WS4 | — |
| `test_verify_repo_extended` | 11 | Keep | WS4 | — |
| `test_hw_gpu` | 1 | Keep | WS4 | — |
| `test_hw_http_queue` | 6 | Keep | WS4 | — |
| `test_hw_loop_latency` | 5 | Keep | WS4 | — |
| `test_system_health` | 32 | Keep | WS4 | — |

Coverage gaps for the new architecture, with no tests today:

- Configuration cascade: tighten-only enforcement and provenance of each value.
- Catalog operations: input and output schemas, effect class, approval policy, and audit record.
- Durable approval queue across restarts.
- Task loop: one-step proposals, tool lease checks, step and time budgets, resume from the workspace.
- Core hygiene at ingress and on tool results, with pack rules that can only tighten.
- Subtree-scoped administration in the enterprise hierarchy.
- Page context passed to the assistant.

## Documentation

Verdicts: **Keep** (accurate), **Update** (replace examples, YAML snippets,
or references to retired parts), **Rewrite** (describes a retiring design),
and **Retire** (mark superseded and link the roadmap section that replaces
it, then remove). Terminology moves to "App Pack" and "governed intelligence
platform" as each document is touched.

| Verdict | Documents |
|---|---|
| Keep | 35 |
| Update | 36 |
| Rewrite | 26 |
| Retire | 6 |
| Total | 103 |

| Document | Verdict | WS | Reason |
|---|---|---|---|
| `README.md` | Update | WS11 | Index; App Pack and positioning terminology. |
| `1-commands/README.md` | Update | WS14 | Index follows the list-* changes. |
| `1-commands/daemon-tasks.md` | Update | WS6 | Jobs run as governed tasks. |
| `1-commands/installation-and-packaging.md` | Rewrite | WS11, WS12 | 27 SLM and 5 pre-interpreter references; App Pack install. |
| `1-commands/integrity-check.md` | Retire | WS4 | Git replaces `docs/MANIFEST.yaml`. |
| `1-commands/list-commands.md` | Rewrite | WS14 | Becomes catalog discovery. |
| `1-commands/list-domains.md` | Rewrite | WS14 | Read-only catalog operation. |
| `1-commands/list-modules.md` | Rewrite | WS14 | Read-only catalog operation. |
| `1-commands/manifest-regenerate.md` | Retire | WS4 | Git replaces `docs/MANIFEST.yaml`. |
| `1-commands/ppa-orchestrator-demo.md` | Keep | WS6 | — |
| `1-commands/system-log-validator.md` | Keep | WS5 | — |
| `1-commands/verify-repo-integrity.md` | Keep | WS4 | — |
| `1-commands/yaml-to-json-converter.md` | Retire | WS8 | Removed with the converter; nothing to migrate. |
| `2-syscalls/README.md` | Update | WS6 | Index. |
| `2-syscalls/api-routes-reference.md` | Rewrite | WS6, WS14 | Chat and role-tier command routes. |
| `2-syscalls/lumina-api-server.md` | Rewrite | WS6, WS14 | Describes the chat turn pipeline. |
| `3-functions/README.md` | Keep | — | — |
| `3-functions/auth.md` | Keep | WS3 | — |
| `3-functions/domain-state-lib.md` | Update | WS1 | 15 learning-vertical examples. |
| `3-functions/permissions.md` | Update | WS13 | Capability scope. |
| `3-functions/persistence-adapter.md` | Keep | WS6 | — |
| `4-formats/README.md` | Keep | — | — |
| `4-formats/artifact-manifest-format.md` | Retire | WS4 | Git replaces `docs/MANIFEST.yaml`. |
| `4-formats/entity-profile-format.md` | Update | WS8 | Drop the YAML migration-source wording; JSON is the only format. Done in #106. |
| `4-formats/tool-adapter-versioning.md` | Update | WS8 | Tool adapters are JSON. |
| `5-standards/README.md` | Keep | — | — |
| `5-standards/adapter-naming-convention.md` | Update | WS12 | Drop interpreter adapter names. |
| `5-standards/document-versioning-policy.md` | Update | WS8 | YAML examples. |
| `5-standards/domain-library-lifecycle.md` | Update | WS11 | Domain libraries in App Packs. |
| `5-standards/global-system-prompt.md` | Rewrite | WS6 | Conversational base prompt; becomes assistant guidance for page-launched tasks. |
| `5-standards/lumina-core.md` | Update | WS8, WS1 | YAML and vertical examples. |
| `5-standards/manifest-regen-policy.md` | Retire | WS4 | Git replaces `docs/MANIFEST.yaml`. |
| `5-standards/orchestrator-system-prompt.md` | Update | WS1 | 18 learning-vertical examples. |
| `5-standards/rbac-spec.md` | Rewrite | WS13 | Fixed tiers become hierarchy-scoped capabilities. |
| `5-standards/system-log.md` | Keep | WS5 | — |
| `6-examples/README.md` | Keep | — | — |
| `7-concepts/README.md` | Update | WS12 | Index; drop retired concepts. |
| `7-concepts/ai-governance-principles.md` | Keep | — | — |
| `7-concepts/api-server-architecture.md` | Rewrite | WS6 | Chat turn path. |
| `7-concepts/authoring-a-domain-pack.md` | Rewrite | WS11 | Teaches turn interpretation; becomes App Pack authoring. |
| `7-concepts/baseline-before-escalation.md` | Update | WS1 | Vertical examples. |
| `7-concepts/business-system-capability-taxonomy.md` | Keep | WS5 | — |
| `7-concepts/command-execution-pipeline.md` | Retire | WS14 | Superseded by the operation catalog section. |
| `7-concepts/compressed-state-pattern.md` | Rewrite | WS6, WS12 | Built around an SLM compression layer. |
| `7-concepts/context-is-not-conversation.md` | Update | WS12 | Aligned with the direction; drop turn interpreter references. |
| `7-concepts/cross-domain-synthesis.md` | Update | WS1 | Vertical examples. |
| `7-concepts/domain-adapter-pattern.md` | Rewrite | WS11, WS12 | Pre-interpreter adapters and vertical examples. |
| `7-concepts/domain-evidence-extension.md` | Update | WS1 | Vertical examples. |
| `7-concepts/domain-pack-anatomy.md` | Rewrite | WS11 | Becomes App Pack anatomy. |
| `7-concepts/domain-profile-spec.md` | Update | WS1 | 21 vertical examples. |
| `7-concepts/domain-role-hierarchy.md` | Rewrite | WS13 | Unit hierarchy and delegation. |
| `7-concepts/dsa-actor-model.md` | Update | WS1 | Vertical examples. |
| `7-concepts/dsa-framework.md` | Update | WS1, WS12 | Vertical examples; turn interpreter references. |
| `7-concepts/edge-vectorization.md` | Update | WS12 | Pre-interpreter references. |
| `7-concepts/escalation-auto-freeze.md` | Keep | WS6 | — |
| `7-concepts/execution-route-compilation.md` | Keep | WS4 | — |
| `7-concepts/file-generation-staging.md` | Keep | WS14 | — |
| `7-concepts/framework-boundary.md` | Keep | WS1 | — |
| `7-concepts/graceful-degradation.md` | Rewrite | WS14 | Clarification cards become catalog validation errors. |
| `7-concepts/group-libraries-and-tools.md` | Rewrite | WS11 | Groups move to App Packs and MCP servers. |
| `7-concepts/hmvc-heritage.md` | Keep | WS4 | — |
| `7-concepts/identity-and-scoped-memory.md` | Keep | WS5 | — |
| `7-concepts/ingestion-pipeline.md` | Rewrite | WS12 | SLM interpretation stage. |
| `7-concepts/inspection-middleware.md` | Update | WS12 | Drop the NLP stage. |
| `7-concepts/institutional-vector-memory.md` | Keep | WS5 | — |
| `7-concepts/ledger-tier-separation.md` | Keep | WS5 | — |
| `7-concepts/lumina-framework-ontology.md` | Update | WS1, WS11 | Vertical examples; App Pack terminology. |
| `7-concepts/memory-spec.md` | Keep | WS5 | — |
| `7-concepts/microservice-boundaries.md` | Rewrite | WS14 | Command endpoints. |
| `7-concepts/multi-task-turn-interpretation.md` | Retire | WS6, WS12 | Superseded by the governed task loop. |
| `7-concepts/nlp-semantic-router.md` | Retire | WS12 | Superseded by core hygiene. |
| `7-concepts/novel-synthesis-framework.md` | Update | WS6, WS12 | 25 SLM references. |
| `7-concepts/parallel-authority-tracks.md` | Rewrite | WS13 | Separate tracks become subtree scope. |
| `7-concepts/physics-sandbox.md` | Keep | WS14 | — |
| `7-concepts/principles.md` | Keep | — | — |
| `7-concepts/prompt-packet-assembly.md` | Rewrite | WS6 | Turn-based assembly with SLM stages. |
| `7-concepts/rag-contracts.md` | Keep | WS5 | — |
| `7-concepts/resource-monitor-daemon.md` | Keep | — | — |
| `7-concepts/scoped-pack-layout.md` | Update | WS11 | App Pack layout. |
| `7-concepts/slm-compute-distribution.md` | Retire | WS12, WS14 | SLM layer retires. |
| `7-concepts/state-change-commit-policy.md` | Keep | WS5 | — |
| `7-concepts/system-log-micro-router.md` | Update | WS12 | SLM worker examples. |
| `7-concepts/telemetry-and-blackbox.md` | Keep | WS5 | Snapshot decision open. |
| `7-concepts/telemetry-masking.md` | Keep | WS5 | — |
| `7-concepts/zero-trust-architecture.md` | Update | WS12 | Pre-interpreter references. |
| `8-admin/README.md` | Update | WS14 | Index. |
| `8-admin/admin-command-schemas.md` | Rewrite | WS14 | Becomes the catalog descriptor reference. |
| `8-admin/air-gapped-admin-architecture.md` | Rewrite | WS13 | Admin track becomes delegated subtree administration. |
| `8-admin/audit-and-rollback.md` | Keep | WS5 | — |
| `8-admin/audit-log-spec.md` | Update | WS1, WS14 | Vertical examples; catalog audit fields. |
| `8-admin/daemon-batch-processing.md` | Update | WS6 | Service actor and lease. |
| `8-admin/domain-authority-roles.md` | Rewrite | WS13 | Fixed tiers. |
| `8-admin/escalation-pin-unlock.md` | Update | WS1 | Vertical examples. |
| `8-admin/evaluation-harness.md` | Update | WS1, WS12 | Vertical examples; turn interpreter references. |
| `8-admin/governance-dashboard.md` | Rewrite | WS9, WS14 | Chat command entry points. |
| `8-admin/llm-assisted-governance-adapters.md` | Retire | WS12, WS14 | SLM governance adapters. |
| `8-admin/logic-scraping.md` | Update | WS1 | Vertical examples. |
| `8-admin/rbac-administration.md` | Rewrite | WS13, WS14 | Tier administration. |
| `8-admin/reports-spec.md` | Keep | — | — |
| `8-admin/secrets-and-runtime-config.md` | Update | WS8, WS12 | SLM configuration section. |
| `8-admin/system-domain-operations.md` | Rewrite | WS14 | Operations become catalog entries. |
| `roadmap/README.md` | Keep | — | Rewritten in 2.0.0 around the Framework scope boundary; workstream detail lives in `roadmap/workstreams/` and the slice index in `roadmap/slice-history.md`. |
| `roadmap/restoration-scope-audit.md` | Keep | — | This document. |

### Roadmap slices

Verdicts: **Keep** (delivered record), **History** (mark as historical; the
design no longer applies), **Update** (status or scope is wrong), and
**Move** (belongs in Lumina Biz).

| Verdict | Slices |
|---|---|
| Keep | 21 |
| History | 8 |
| Update | 4 |
| Move | 3 |
| Total | 36 |

| Slice | Verdict | Reason |
|---|---|---|
| `01-framework-boundary` | History | Coding-agent era; status says Active. |
| `02-system-update-vocabulary` | History | Same. |
| `03-request-intake-and-classification` | History | Same. |
| `04-system-pack-authority-gate` | History | Same. |
| `05-system-pack-sole-coding-agent-ingress` | History | Same. |
| `06-coding-agent-model-pack-architecture-v2` | History | Same. |
| `07-coding-agent-pack-skeleton` | Keep | Delivered record. |
| `08-job-intake-micro-context` | Keep | Delivered record. |
| `09-context-staging-and-job-interpretation` | History | Planned, never delivered; superseded by the task loop. |
| `10-tool-call-policy-enforcement` | Keep | Delivered record. |
| `11-three-tier-execution-interface` | Keep | Delivered record; add the missing status. |
| `12-tier-2-decomposer` | Keep | Delivered record. |
| `13-tier-1-architect` | Keep | Delivered record. |
| `14-dag-correct-compute-orchestration` | Keep | Delivered record. |
| `15-tier3-execution-gating` | Keep | Delivered record. |
| `16-execution-state-persistence` | Keep | Delivered record. |
| `17-multi-slice-orchestration-loop` | Keep | Delivered record. |
| `18-orchestration-hardening-and-determinism` | Keep | Delivered record. |
| `19-execution-telemetry-and-trace-export` | Keep | Delivered record. |
| `20-tiered-model-and-api-key-routing` | Keep | Delivered record. |
| `21-framework-boundary-reconciliation` | Keep | Delivered record. |
| `22-system-pack-activation-gate` | Keep | Delivered record. |
| `23-evidence-harvest-and-teardown` | Keep | Delivered record. |
| `24-system-led-evidence-commit-and-teardown-confirmation` | Keep | Delivered record. |
| `25-b2b-workstream-boundary-and-task-graph` | History | Planned; the global task graph is superseded by the task loop (WS6) and hierarchy (WS13). |
| `26-tenant-site-actor-memory-contracts` | Keep | Delivered record. |
| `27-institutional-vector-memory-layer` | Keep | Delivered record. |
| `30-canonical-contracts-execution-plan` | Keep | Delivered record. |
| `30-erpnext-adapter-foundation-and-fixtures` | Keep | Delivered record; the file name says ERPNext but the content is canonical contracts. |
| `31-business-ops-pack-bootstrap` | Update | Says planned, but `connector_routing/router.py` and its tests exist; reconcile under WS5. |
| `31-connector-registry-capability-routing-execution-plan` | Update | Same. |
| `32-auto-repair-mvp-and-single-box-deployment` | Move | Auto repair vertical; belongs to Lumina Biz. |
| `33-erpnext-reference-connector-and-fixtures` | Move | ERPNext connector; belongs to a Biz MCP server. |
| `34-secondary-provider-connector-and-conformance-harness` | Update | Split: the conformance harness is WS10; the second provider connector belongs to Biz. |
| `35-auto-repair-mvp-over-connector-abstractions` | Move | Auto repair vertical; Lumina Biz. |
| `36-single-box-deployment-and-operational-hardening` | Update | Single-box is one deployment shape under WS13 provisioning; fold in there. |

## Order of retirement

Some items must change together or in sequence:

1. WS14 catalog and durable approvals land before `slm_parse_admin_command`,
   the SLM normalizer, `admin-operations.yaml`, the slash commands, and the
   three role-tier endpoints are removed.
2. Task workspace and task-loop entry point land before the chat turn
   pipeline, session task initialization, and the turn interpreter are
   removed.
3. Core hygiene lands before the NLP pre-interpreters and `nlp_preprocessor`
   are removed. spaCy leaves `core/nlp.py` only after the MiniLM fallback
   passes routing accuracy and regression tests.
4. The last YAML callers move to JSON before `yaml_loader` and
   `yaml_converter` are removed.
5. Daemon jobs run under a service actor before their SLM task paths are
   removed.
6. Retired tests are deleted in the same change as the feature they cover;
   replacement tests for the new behavior land first.
