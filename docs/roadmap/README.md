---
version: 1.14.0
last_updated: 2026-12-24
---

# Lumina Framework Roadmap

**Version:** 1.14.0
**Status:** Active
**Last updated:** 2026-12-24

---

## Overview

The Lumina Framework roadmap is delivered one slice at a time. Each slice is
a focused, reviewable unit of work with explicit scope, contracts, and
acceptance criteria.

Slices are numbered sequentially. Each slice is documented in its own file
under `docs/roadmap/slices/` and delivered as a focused PR.

---

## Framework Restoration: Current Priority

Restore and validate the domain-independent Framework before resuming Lumina
Biz application work. Lumina Biz owns business packs, modules, applications,
and capability servers; it consumes the Framework rather than adding vertical
logic to the core. Lumina Dev owns software-development orchestration.
The [slice index](#slice-index) retains existing work and status records; it
does not set the restoration order or establish readiness.

### Current restoration status

The archive tag `archive/learning-verticals-2026-12` has been created. WS1
boundary and escalation work landed through [#100](https://github.com/fractalsense-ai/lumina-framework/pull/100);
the learning-vertical and signals removal from [#101](https://github.com/fractalsense-ai/lumina-framework/pull/101)
landed on `main` through [#102](https://github.com/fractalsense-ai/lumina-framework/pull/102),
because #101 merged into its stacked base after #100 had already merged.
WS2 landed through [#103](https://github.com/fractalsense-ai/lumina-framework/pull/103)
and [#104](https://github.com/fractalsense-ai/lumina-framework/pull/104): scoped
glossary routing, JSON pack and module contracts, and selective activation.
WS8 is underway. Runtime configuration and the domain registry moved to
schema-validated JSON in [#105](https://github.com/fractalsense-ai/lumina-framework/pull/105).
[#106](https://github.com/fractalsense-ai/lumina-framework/pull/106) adds
schema-validated JSON for pack UI sidecars and runtime profiles, and
tool-adapter declarations are now JSON validated against
`tool-adapter-schema-v1.json`. Because there are
[no live deployments](#no-live-deployments), neither has a YAML fallback or
migration path; #106 removed the profile migration script and legacy-YAML
guards before merge. The remaining WS8 work removes YAML outright. The
[YAML removal inventory](#yaml-removal-inventory) lists everything that is left.

The December 2026 architecture review set the target runtime model: a
UI-first, governed task loop in which the model proposes each step and Lumina
verifies it, App Pack packaging, and core input hygiene. It retires the turn
interpreter, the turn task graph, and per-pack NLP pre-interpreters. See
[governed runtime direction](#governed-runtime-direction); WS6, WS11, and WS12
carry the work.

The enterprise review added multi-business tenancy: an enterprise → business
unit → site hierarchy, delegated subtree administration, deployment templates,
and a configuration cascade kept separate from the user profile. Lumina Guild
became the primary cross-domain reference scenario. See
[enterprise administration direction](#enterprise-administration-direction);
WS9 and the new WS13 carry the work.

A follow-up review of the System pack found that its admin command path was
built for the chat interface: natural-language parameter strings for the SLM,
an SLM parser and normalizer, three endpoints with fixed role tiers, staged
commands held only in memory, and query results rendered as chat cards. WS14
replaces it with a [typed operation catalog](#typed-operation-catalog) that
forms, the assistant, and the scheduler share. The
[restoration scope audit](restoration-scope-audit.md) records what each
workstream keeps, changes, and retires across the codebase.

### No live deployments

Lumina began as a learning environment, and the Framework took shape during
that learning. It has never run as a live system, so there are no deployments,
user profiles, ledgers, or configuration to preserve. The restoration
standardizes the Framework; it does not upgrade an installed base. That
means:

- Formats are replaced directly. There are no migration scripts, legacy
  readers, compatibility shims, or deprecation windows.
- Files in the repository (pack configuration, fixtures, examples) are
  converted in place in the same change that drops the old format.
- Tests that only guard a migration or a legacy format are deleted, not kept.
- Existing migration code is removed when its workstream touches it. The
  `scripts/migrate-*.py` scripts (profiles to JSON, profiles to database,
  module-keyed profiles, module states to database, ledger tiers) all assume
  existing data. Each is removed after confirming nothing else calls it.

Compatibility work starts with the first real deployment, which is a Lumina
Biz pilot. From then on, format changes need a migration path.

### Baseline and evidence

The starting point is Framework `origin/main` at `b14805e`. That revision
includes the [Slice 31 connector routing core](https://github.com/fractalsense-ai/lumina-framework/pull/93);
deterministic connector resolution is not execution authority or evidence of
MCP interoperability.

The three candidate patches are available for review. Their starting file
fingerprints match `b14805e` or the expected output of an earlier patch, not
the local Slice 51 feature tip as a set. That establishes compatibility with
this baseline, not the exact source commit. None was applied or runtime-tested.
These patch labels do not refer to numbered slices 01–03 below.

| Candidate | Verified so far | Review before integration |
|---|---|---|
| 01. Scoped glossary routing | Integrated in WS2. See [WS2 scope decisions](#ws2-scope-decisions). | Reviewed: routing is limited to the actor's accessible domains and never runs for unauthenticated callers; no consumer outside the index reads the removed invariant, standing-order, module, or artifact nodes. |
| 02. HMVC foundations | Passes a standalone `git apply --check` on the Framework baseline. | Confirm the module glossary reader is only called after authorization; pack-layout validation is not authorization. |
| 03. Selective activation | Not standalone: expected starting fingerprints match outputs from both 01 and 02. The full stack was not applied. | Verify authorization before activation on each entry path and reject malformed request bodies instead of passing an empty body to handlers. |

### Infrastructure adoption review

Use maintained, specialized infrastructure where it removes duplicated
mechanics without moving Lumina's operational rules into a dependency. This is
a staged evaluation, not a commitment to add every technology. Keep the
default deployment suitable for a business-owned workstation; add services
only when a demonstrated requirement justifies their operational cost.

| Responsibility | Existing or standard option | Direction and adoption trigger |
|---|---|---|
| Repository-managed document revisions | Git | Adopt as the revision source during restoration. Inventory every `MANIFEST.yaml` consumer before retiring document hashes. Keep execution and audit-chain evidence separate from source revision tracking. |
| External capability interface | MCP | Prefer MCP for tools and supporting information scoped by business category. Packs retain contracts and operational rules, and reference capabilities rather than duplicating tool implementations. Prove backend substitution without core changes. |
| Structural validation | JSON Schema (`jsonschema`); Pydantic for API models | JSON Schema is the contract format for configuration and records, validated with the maintained `jsonschema` library instead of hand-written checks. Pack and module configuration moves from YAML to schema-validated JSON (see [configuration-driven direction](#configuration-driven-direction)). Pydantic stays for API request and response models. Lumina owns domain validity and progression rules. |
| Dependency ordering | Python `graphlib` | Evaluate when restoring multi-operation execution. Replace custom ordering only if it preserves the required validation, error reporting, and deterministic behavior. |
| Authorization policy | Tool Token; evaluate OPA | Implement token-scoped enforcement first. Keep identity, scope, and policy decisions distinct from domain physics and invariants. Add OPA only if policy complexity or deployment needs justify it. |
| Authentication | Existing identity provider / OpenID Connect; maintained token libraries | Audit current authentication and token handling during the Tool Token phase. Prefer standards-based provider integration where required; do not make an external identity service mandatory for local deployments. |
| Workflow persistence | Existing lightweight persistence; evaluate Temporal | Keep the workstation-friendly path. Evaluate Temporal only if durable, distributed workflow requirements cannot be met by the existing persistence and checkpoint model. |
| Event delivery | Existing in-process log bus; evaluate NATS/JetStream | Keep in-process dispatch for single-process deployments. Consider NATS only when cross-process or distributed delivery, persistence, or replay is a real requirement. |
| Exact-term retrieval | SQLite FTS5 | Evaluate during knowledge restoration for scoped lexical retrieval; it complements rather than replaces source-of-truth data or semantic routing. |
| Semantic retrieval | Existing NumPy vector store; evaluate FAISS or an embedded alternative | Keep the current implementation until representative benchmarks show a scale or performance gap. Any replacement must preserve retrieval scoping and lazy activation. |
| Observability | OpenTelemetry | Adopt for diagnostic traces and metrics in place of custom diagnostic plumbing. OpenTelemetry does not replace the System Log, escalation records, or integrity checks, which remain authoritative evidence. Whether the bounded black-box snapshot is retired is an open decision. |
| App Pack packaging | Agent Plugins (`plugin.json`, `mcp.json`, `skills/`) | Adopt as the portable outer layer of an App Pack (WS11). Lumina-specific contracts live in a reverse-domain namespace directory. Installation is not activation, and Lumina's mandatory checks never depend on portable hooks. |
| Tool and service authorization | OAuth 2.1 / short-lived JWT | Lumina issues short-lived, scoped tool leases for internal invocation (WS3). Protected HTTP MCP servers use the MCP authorization flow separately. Credentials never enter model context. |
| Mathematical computation | SymPy, NumPy, SciPy as appropriate | Use established libraries for supported calculations when needed. Lumina retains the domain-specific constraints, inputs, and validation of results. |
| Inference serving | Deployment-selected provider (for example, vLLM) | Keep serving/runtime selection outside the core. Lumina owns model selection and invocation policy, not a mandatory inference server. |

### Restoration sequence

| Phase | Work | Evidence required to exit |
|---|---|---|
| 1. Establish the baseline | Review the three candidate diffs against Framework main, inventory existing runtime and test coverage, and reconcile overlapping slice status. | Pin the baseline commit and test results. For each patch, record what already exists and what needs integration or replacement. |
| 2. Restore scoped packs and routing | Integrate only the missing behavior from the earlier patches: scoped glossary routing, declarative HMVC pack/module contracts, and selective activation. Authenticate the actor and mint a Tool Token before spaCy triage and MiniLM glossary routing. | Route to the right pack and module without loading unrelated knowledge, modules, or capabilities. Ambiguity must not broaden access; selection never grants authority. |
| 3. Separate knowledge versioning from runtime evidence | Use Git as the revision source for repository-managed knowledge and configuration. Activate pack/module libraries lazily and invalidate only affected index scopes. Retire redundant document-version tracking only after its consumers are accounted for. | A knowledge change refreshes affected scopes without a full rebuild. Source revisions remain distinct from execution evidence; this roadmap change does not remove current integrity checks. |
| 4. Standardize governed capabilities | Use MCP as the preferred external interface. Packs declare capability references rather than duplicate native tools; cross-domain calls use the owning domain's API. External systems remain authoritative for their data, with Frappe/ERPNext optional. | Swap a compatible MCP backend without modifying core orchestration. Denied capabilities are absent from generated context and rejected at execution; connector discovery alone never authorizes invocation. |
| 5. Restore invariant-driven PPA | Use standing orders, current state, and invariant requirements to resolve what an operation still needs. Execute established workflows deterministically. Build a just-in-time Prompt Packet Assembly (PPA) payload for each inference step, using page context, relevant knowledge, and capabilities authorized by the Tool Token. | An established workflow makes zero reasoning-model calls. Each inference step excludes unrelated context and unauthorized tools. Missing required evidence prevents progression. |
| 6. Complete bounded execution and governance | Run the [governed task loop](#governed-task-loop): the model proposes one step at a time, and Lumina checks authorization, schema, and contract rules before executing it. Results persist in a task workspace outside the model. Keep transactional state in the owning system of record and SOPs/playbooks in institutional memory; never store raw chat there. | Resume an interrupted task after a restart or model swap without re-running completed steps. Verify that unauthorized reads, actions, and transitions are denied, that completion is checked deterministically, and that trace integrity holds independently of model assertions. |
| 7. Validate across domains | Run the Lumina Guild reference scenario (a real, established virtual economy: inventory, procurement, production planning, and market intelligence) and a structurally different Lumina Biz scenario through the same core, plus the enterprise provisioning scenario in WS13. Prefer local execution where practical and authorize any external inference. | Each scenario passes without domain-specific core edits. Record commands, outcomes, performance baselines, and time to first working integration before approving the Lumina Biz handoff. |

### Restoration workstreams

Deliver the phases through focused workstreams. Each workstream starts from the
current Framework main, lands in small reviewable PRs, and records the commands
and results that satisfy its exit evidence. A workstream may begin in parallel
only when its listed dependencies are satisfied.

| Workstream | Phases | Depends on | First deliverable | Done when |
|---|---|---|---|---|
| WS0. Baseline and governance | 1 | — | Merge this roadmap update and record the baseline test and demo results. | Restoration work has a pinned baseline, reconciled branch source, and repeatable validation commands. |
| WS1. Framework boundary cleanup | 1–2 | WS0 | Establish a pack-declared NLP context hook, then add a boundary test that fails when `src/` references a vertical pack path or vertical-specific vocabulary, with an allowlist of current violations. | `model-packs/` contains only `system` and `template`; `src/` loads no vertical pack by path; actor roles, escalation targets, and subject fields come from pack physics rather than core constants; core tests use neutral fixtures. |
| WS2. Scoped routing and HMVC | 2 | WS1 | Integrate candidate patch 01 with discovery-index regressions checked. | Routing selects the correct pack and module without broad loading; patch 02 and 03 concerns are resolved before their behavior lands. |
| WS3. Actor authority and Tool Token | 2, 4–6 | WS1 | Define the Tool Token contract and a minimal fixture-backed issuance and validation path. | Authority constrains routing, retrieval, prompt context, and capability execution. Tool leases are short-lived and scoped, and can be widened only within the actor's existing permissions. Current token handling has been reviewed against maintained standards. |
| WS4. Knowledge revisions and retrieval | 3 | WS2 | Inventory `MANIFEST.yaml` consumers and identify Git revision inputs. | Repository revisions drive scoped refresh, integrity responsibilities are preserved, and FTS5 is adopted or rejected based on evaluation. |
| WS5. Governed MCP capabilities | 4 | WS2, WS3 | Add capability references and one fixture-backed business-category MCP server. | One compatible backend can be swapped without core changes. Unauthorized capabilities are absent from context and rejected on execution. A tool is activated only after [sandbox verification](#sandbox-first-tool-verification). |
| WS6. Governed task loop and PPA | 5–6 | WS2, WS3 | Implement the [first task-loop milestone](#first-task-loop-milestone). | Deterministic workflows avoid inference, the model proposes each step and Lumina verifies it, required evidence gates completion, and interrupted tasks resume from the task workspace. |
| WS7. Cross-domain validation and benchmarks | 7 | WS4, WS5, WS6, WS13 | Define the Guild, Biz, and enterprise provisioning scenarios, metrics, and budgets. | The scenarios pass on a pinned revision with published evidence for the Lumina Biz gate. Scenario packs and game-specific integrations live in their application repositories or external fixtures, not in Framework `model-packs/`. |
| WS8. Configuration contracts | 2–3 | WS2 | Migrate runtime configuration and the domain registry to JSON Schema first; then publish UI, profile, and tool-adapter schemas. | Every item in the [YAML removal inventory](#yaml-removal-inventory) is done: the Framework reads no YAML at runtime, `yaml_loader` and `yaml_converter` are gone, PyYAML is not a dependency, and the profile migration script and legacy-YAML guards are removed. System admin operations move to WS14 rather than being converted to JSON one-for-one. |
| WS9. Metadata layer and admin UI | 2–6 | WS8, WS3, WS13, WS14 | Define a DocType-style metadata layer over the configuration schemas and render one pack-manifest form and list view from it. | Administrators can view and edit configuration through generated forms and lists, with server-side schema validation and authorization on every write. The admin console scopes every view and write to the administrator's subtree of the [enterprise hierarchy](#enterprise-administration-direction). Each page can supply page context to the chat assistant. Every WS14 catalog operation is available as a generated form, and read operations as list views. |
| WS10. Pack and MCP builders | 4–6 | WS9, WS5 | Build a pack builder that creates a valid pack from the template through the admin UI. | A pack can be created and configured, and MCP servers registered, scoped, validated, and test-invoked, through deterministic builders; AI assistance only suggests. Generated MCP manifests are reviewable and default to read-only. |
| WS11. App Pack packaging | 2–4 | WS8, WS5 | Convert the `template` pack to the [App Pack layout](#app-pack-layout) as a pilot, with a converter for existing packs. | `system` and `template` use the App Pack layout, Lumina loads contracts from the namespace directory, a non-Lumina Agent Plugins client can read the portable layer, and installation stays separate from activation. |
| WS12. Input hygiene and interpreter retirement | 5–6 | WS6, WS8, WS14 | Implement the core hygiene baseline at ingress and on MCP tool results. | Core hygiene is in place, and pack rules can only tighten it. The turn interpreter, the turn task graph, per-pack NLP pre-interpreters, and the SLM normalizer are removed only after the [retirement prerequisites](#retirements) are met. |
| WS13. Enterprise hierarchy and provisioning | 2–4 | WS3, WS8 | Extend the Slice 26 organization/site model into a unit hierarchy with subtree-scoped administrator roles, using a neutral fixture enterprise. | An enterprise administrator can provision a new site from a deployment template by supplying only site-specific values. Delegated administrators manage only their subtree. Policies set higher in the hierarchy cannot be weakened lower down, and every effective setting shows where it came from. |
| WS14. Typed operation catalog | 2–6 | WS3, WS8, WS13 | Define the operation descriptor schema and move the read-only System operations (list and status queries) into the catalog behind one endpoint, keeping the existing handlers. | Every System admin operation is a catalog entry with input and output JSON Schemas, effect class, required capability and scope, approval policy, and audit record. Forms, the assistant, and the scheduler call the same catalog. Approvals are durable. The SLM command parser, `admin-operations.yaml`, and the fixed role-tier endpoints are removed. |

The history tag already preserves the education, agriculture, assistant,
coding-agent, and business-ops packs. WS1 removed those packs and their core
dependencies. WS8 follows the completed WS2, before other workstreams build
on configuration, so later work uses the published contracts.
Begin WS3 contract work once the boundary and routing contracts are
aligned, so later MCP, PPA, and admin UI changes use the same authority model.
WS4 also covers the knowledge service: a service that indexes and retrieves
pack knowledge libraries, a storage abstraction that scales beyond flat files,
and a Knowledge MCP interface for authorized model-driven retrieval alongside
direct PPA access. WS5 replaces custom tool description and exposure with MCP;
tool input contracts are JSON Schema.

#### WS1 scope decisions

| Item | Decision |
|---|---|
| Vertical pack history | Pre-removal state is preserved in `archive/learning-verticals-2026-12`; WS1 removes `education`, `agriculture`, `assistant`, and `coding-agent` from the Framework. |
| `business-ops` pack | Remove from the Framework. Lumina Biz holds its copy. Core routes that hardcode its thread-routing and decision-precedent policies are removed rather than generalized. |
| Journal and affect processing | Keep as an opt-in pack-declared NLP context hook. The core passes opaque `nlp_options` to the active pack's configured hook and never imports a pack file by path or interprets pack-specific option keys. |
| Physics Sandbox | The former Holodeck surface is renamed to **Physics Sandbox** (`/api/sandbox/simulate`, `sandbox-{uuid}` session IDs) with no deprecated alias. The sandbox is isolated and does not change live physics. |
| Default domain | `system` becomes the default and unauthenticated domain; `template` stays as the authoring scaffold. |

The WS1 boundary guard is intended to reject retired learning-pack paths and
vocabulary in `src/`, and the system-only registry removes the prior default
dependency on vertical packs. The temporary Education vocabulary exception
has been removed. Review of PR #101 found remaining `learning_state` references
in `lumina.signals`. PR #101 resolves them by removing `lumina.signals`, the
`rhythm_fft_analysis` daemon task, the domain-physics `signals` block, and the
spectral advisory schema. That machinery grew out of the education affect
monitor; signals are now treated as contract evidence (see
[operational contract model](#operational-contract-model)). Domain-role resolution
remains pack-owned; the framework must not assume student/teacher defaults.

#### WS2 scope decisions

| Item | Decision |
|---|---|
| Candidate patch 01 | Integrated. The discovery index keeps glossary terms, aliases, and related-term edges with every candidate domain; invariants, standing orders, modules, and artifacts stay in their owning physics. Grounding uses exact scope, never substring or global matches. |
| Routing scope | Semantic routing only selects among domains the authenticated actor can already reach. Unauthenticated callers go to `unauthenticated_domain`. Chat previously imported a nonexistent `core_nlp` module, so semantic routing never ran; the fix activates it only within this scope. |
| Pack glossary source | `pack.json` may declare `routing.glossary_source`, a JSON physics file inside the pack. The `system` pack points to `modules/system-core/domain-physics.json`, so its glossary stays routable. Paths outside the pack are rejected. |
| Pack manifest format | `pack.yaml` becomes `pack.json`, validated against `standards/pack-manifest-schema-v1.json` with `jsonschema`, which becomes a runtime dependency. The custom YAML loader dropped every key after a folded block scalar, so `pack.yaml` routing and `default_module` declarations were unreliable. |
| HMVC and selective activation | WS2 integrates pack/module layout validation, selected-pack module glossary discovery, and lazy module/route activation. Pack and module contracts use JSON Schema; WS8 handles the remaining configuration formats. Module discovery does not grant authorization, and activation follows the existing access gate. |

### Configuration-driven direction

Lumina is a modular, configuration-driven orchestration and application
framework. It uses industry standards to integrate deterministic services,
structured knowledge, neural networks, and conventional application
interfaces. Like Frappe, developers and administrators configure the system
through standard contracts and generated interfaces; custom code is the
exception, not the default. The Framework stays domain-independent; Lumina
Biz and later verticals extend it.

| Area | Direction | Workstream |
|---|---|---|
| Configuration contracts | Pack, module, runtime, domain registry, UI, and profile configuration use JSON validated by published JSON Schemas. Runtime profile reads and writes are JSON-only, and tool adapters are JSON validated against `tool-adapter-schema-v1.json`. Everything still in YAML is listed in the [YAML removal inventory](#yaml-removal-inventory). | WS2 (pack manifest and module config), WS8 |
| Metadata-driven admin UI | A DocType-style metadata layer over JSON Schema defines forms, lists, field help, and layout. The admin frontend generates its views from that metadata instead of hand-built screens. | WS9 |
| Pack and MCP builders | Deterministic builders create and configure packs, and register MCP servers, tool schemas, backing services, and capability scopes, with validation and test invocation. AI may retrieve information and suggest values; it does not control the build. | WS10 |
| MCP capabilities | MCP is the standard interface for tool discovery and invocation, not the implementation. Lumina decides which capabilities an actor may use and which are relevant to a request; backends such as ERPNext, databases, and APIs sit behind MCP servers. | WS5 |
| Knowledge service | Knowledge libraries keep their pack and module boundaries. A knowledge service indexes and retrieves them, a storage abstraction scales from flat files, and a Knowledge MCP gives authorized models standard access. | WS4 |

These are direction decisions. Each workstream confirms its contracts against
the repository before implementation.

#### YAML removal inventory

From a full scan of tracked files and of every `yaml` reference in `src/`.
With [no live deployments](#no-live-deployments), each item is converted or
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
| YAML as an uploaded document type | `ingestion/extractors.py`, `ingestion/service.py`, `services/ingestion/routes.py` | Open decision: ingest YAML uploads as plain text, or drop the type. | WS8 |
| Examples | `docs/8-admin/meta-authority-policy-template.yaml`, `examples/invite-onboarding-example.yaml` | Convert to JSON or delete. | WS8 |
| Document integrity manifest | `docs/MANIFEST.yaml` | WS4 decides whether Git revisions replace it. | WS4 |
| Tool-owned files | `.github/workflows/*.yml`, `.github/FUNDING.yml`, `docker-compose.test.yml` | Stay YAML; GitHub and Docker require it. | — |

### Operational contract model

Restoration uses one model for what an operation requires. Packs declare the
contract; the core evaluates it, enforces it, and records evidence. Each element
maps to an existing or planned mechanism rather than a new subsystem.

| Element | Meaning | Mechanism |
|---|---|---|
| Preconditions | What must hold before the operation may start. | Actor authentication, Tool Token scope, and routing gates (WS2, WS3). |
| Invariants | What must hold on every turn while the operation is active. | Domain physics invariants evaluated per turn; failures already appear in `TraceEvent` records. |
| Postconditions | What must be true after a state transition. | Governed state progression (WS6). |
| Acceptance criteria | When the operation counts as complete. | Standing orders and completion checks (WS6). |
| Evidence requirements | What must be recorded to prove the result. | System Log records. Evidence captures decisions and state changes, not conversation content. |
| Capability dependencies | The tools and information sources the operation needs. | Capability references resolved through MCP and constrained by the Tool Token (WS3, WS5). |
| Validation mechanisms | How each requirement is checked. | Deterministic checks first; inference only when a requirement cannot be resolved deterministically (WS6). |
| Exception and escalation policy | What happens when any element above fails. | A pack-declared escalation policy, recorded as an `EscalationRecord`. |

**Signals are evidence.** A signal is a measurement a pack uses to decide
whether a contract element holds. Examples include completion time and
correctness for a learning exercise, a weather forecast for a field operation,
and open-ticket age for a service bay. Packs declare which signals exist, where
they come from, and which acceptance criteria or invariants they support. The
core evaluates the declared criteria and records the outcome in the System Log.
When a criterion is met, the postcondition opens the next operation, such as
advancing to harder material. Signal computation that needs more than a
deterministic check, such as statistics or forecasting, uses standard libraries
or a pack's MCP capability. The Framework does not maintain its own signal
analysis library.

Escalation is the contract's failure branch, not a vertical feature. The pack
declares, per trigger, the target role, how the target is resolved, the service
level, and the session effect (`continue` or `freeze`; a `pause` effect may be
added later if a pack needs it). The core validates and executes that
declaration and records it in the System Log.
Learning-specific behavior, such as freezing a student session until a teacher
unlocks it, becomes one pack's declaration rather than a core default.

The System Log records how the system changed on each interaction, whether the
input came from a user, a model, or a sensor, without retaining the
conversation. Short-term context lives in an in-memory sliding window, and the
client owns conversation history. A trigger-gated black-box snapshot of the
last *N* turns is the only bounded exception; see
[memory-spec](../7-concepts/memory-spec.md).

#### WS1 escalation slice (done on `feat/ws1-framework-boundary`)

1. Define the escalation policy shape in pack physics, extending the existing
   `escalation_triggers` entries (`target_role`, `sla_minutes`) with target
   resolution and session effect.
2. Prove the behavior with a neutral fixture pack: recipient, role, SLA,
   session effect, and failure handling when a trigger has no matching policy.
3. Remove core defaults that assume a learning domain: the `teacher` target
   role, the `assigned_teacher_id` lookup, `student_id` subject fallbacks, and
   default session freezing. The framework default is to record the escalation
   without freezing the session.
4. Retire the Education-specific escalation behavior with its pack. Keep
   generic escalation routing and session unlock in the system pack, and
   move any future vertical-specific behavior into its consuming pack.

#### WS1 follow-up: pack-owned tests

Tests follow the same boundary as code. The root `tests/` folder holds only
framework tests that use neutral inline fixtures and never load files from
`model-packs/`. Each pack owns its tests in `model-packs/<pack>/tests/`, so
removing a pack removes its tests without breaking the framework suite.

1. Add `tests/` to the `template` pack and move the `system` pack's tests into
   `model-packs/system/tests/`.
2. Configure pytest to collect root and pack tests, with a way to run the
   framework suite or a single pack on its own.
3. Extend the boundary guard so root tests cannot reference pack paths.
4. Prune end-to-end tests that duplicate framework or pack coverage once each
   test has a clear owner.

### Governed runtime direction

Recorded from the December 2026 architecture review. The model provides the
reasoning. Lumina holds state, tools, knowledge, governance, and the record of
past work. Models are stateless and replaceable; tasks are stateful, so a task
survives the conversation and the model that started it.

#### Positioning and terminology

| Term | Meaning |
|---|---|
| Lumina Framework | A domain-independent, local-first **governed intelligence platform** (in full, a governed intelligence infrastructure platform). Deterministic code outside the model enforces authorization, invariants, hygiene, and tool execution (control plane); the model reasons over the context it is given (data plane). The intelligence is a property of the assembled system, not of the model alone. This replaces the "neuro-symbolic" label. |
| Domain | The real-world environment Lumina operates in, such as a business, home, or farm. |
| Module | A bounded context inside a pack, activated only when needed. |
| App Pack | A portable, installable bundle of contracts, schemas, UI views, and tool references for a user-facing domain. It replaces the term "model pack"; physical paths change in WS11. |
| System Pack | Lumina's internal governance pack (`model-packs/system/`). |
| Lumina Biz | A separate application built on the Framework. It owns business App Packs, BI, forecasting, scheduling, dashboards, and integrations such as ERPNext. |

#### Interaction model

The UI is the primary interface. Most work happens through generated forms and
lists, which send typed data that Lumina validates against the metadata schema
without calling a model. When a person needs help, they open the chat
assistant from the page they are on. The prompt then includes page context:
the active page, selected record, filters, and the actor's role. Page context
is a routing hint, not an authority claim; Lumina resolves authority on the
server. Chat-only interaction remains supported but is no longer the design
center.

#### Governed task loop

The task contract is fixed; the plan is not. The pack and page context define
the goal, the rules, and what counts as done. The model decides the steps one
at a time, so it can request tools that were not anticipated when the task
started.

```text
Person opens the chat assistant on a page
  → Lumina opens a task: durable ID, task contract, page context, tool lease
  → loop:
      PPA compiles a small context for this step:
        objective, rules, page context, compact index of results so far
      The model proposes one action:
        a tool call, a question for the person, or "done"
      Lumina checks it:
        tool lease (authorization) → argument schema → preconditions and invariants
        → approval gate for anything that writes data
      Lumina runs the tool and stores the full result in the task workspace
      → the model receives only a summary and a result ID
  → The model reports "done"
  → Lumina evaluates completion criteria and required evidence
      pass → complete | fail → corrective feedback or escalation
```

Loop rules:

- **Budgets:** each task has limits on steps, tool calls, and time, and repeated
  identical calls are detected. Exceeding a limit escalates instead of looping.
- **Lease widening:** if the model needs a tool outside the current lease,
  Lumina checks the actor's permissions. It adds the tool only if the actor
  already holds that permission; otherwise it asks the person or escalates.
- **Writes:** read-only steps run under the lease. Steps that change data in a
  system of record require approval as the pack declares.
- **Completion:** the model can report that it is done, but Lumina decides
  whether the completion criteria are met.
- **Model plans:** a plan the model writes is stored as a revisable
  observation, never as a contract.

#### Task workspace and memory

Each active task has a workspace outside the context window. Lumina captures
permitted, validated tool results automatically, with explicit retention, and
returns a compact descriptor (`result_id`, tool, status, summary, record count,
schema reference). Later tools can take a typed `result_id` reference; Lumina
resolves the data without passing it through the model. A result ID is not a
capability: every dereference rechecks the current actor, scope, and the
receiving tool's schema. Tool results are immutable and keep their provenance.
Observations are model-written, revisable hypotheses that cite evidence.

| Tier | Holds | Mechanism |
|---|---|---|
| Working memory | The context for the current step. | PPA, compiled per step; stale raw results are dropped. |
| Task memory | Results and observations for an active task. | Task workspace; becomes inactive, not deleted, when the task ends. |
| Episodic memory | Completed tasks, failures, corrections, and outcomes. | System Log and execution history for audit, replay, and evaluation. It records decisions and evidence references, not datasets or conversation. |
| Semantic memory | Curated, validated knowledge shared across tasks. | Knowledge service and Knowledge MCP (WS4). Nothing moves here automatically from logs or observations. |

Turn task graph IDs are integers scoped to one turn and are not durable keys;
the workspace uses a runtime-issued task ID that survives restarts and model
swaps.

##### First task-loop milestone

One verified, read-only MCP tool produces a permitted result. A second tool
consumes it through a typed `result_id` reference. After a restart or model
swap, the task continues with the same evidence without re-running the first
call. A different or revoked actor cannot read or reuse the result.
Deterministic acceptance is unchanged. Start with bounded `result_list` and
`result_read` workspace tools; defer generic result queries and editable
observations.

#### Input hygiene

Deterministic hygiene runs at ingress and again on MCP tool results before they
reach the model. It replaces per-pack regex pre-interpreters.

- **Core baseline (cannot be weakened):** seal verification against the
  original bytes before any transformation, Unicode and payload
  normalization, and field-aware redaction of secrets and personal data.
- **Pack and department rules (optional):** declarative JSON rules (`redact`,
  `block`, `normalize`) that can only add restrictions. Redaction uses
  class-preserving placeholders such as `<PROJECT_1>`.

Optional conversation or affect analysis stays a pack-owned hook, not a core
step.

#### Retirements

| Component | Replacement | Prerequisite before removal |
|---|---|---|
| Turn interpreter (`interpret_turn_input`, turn-interpretation spec) | The model infers intent from page context and the request inside the task loop. | The task loop provides the evidence that interpreted turns currently feed to invariants and the System Log. |
| Turn task graph | An execution trace that records the steps actually taken, and the task workspace for blocked or waiting tasks. | Durable task status (open, waiting on a person, escalated, completed) replaces blocked-task carry-forward. |
| Per-pack NLP pre-interpreters (`controllers/nlp_pre_interpreter.py`) and their hooks | Core input hygiene plus optional pack JSON rules. | Core hygiene runs at ingress and on tool results. |
| SLM normalizer (`api/pipeline/slm_normalizer.py`) | MCP `inputSchema` and `outputSchema` validation, structured tool errors (`isError: true`), and typed commands and forms. | System admin operations move to the WS14 typed operation catalog, because the normalizer still maps their parameters and role aliases. |
| SLM admin-command parser (`slm_parse_admin_command`) and the command-interpreter spec | WS14 catalog operations called from forms, or proposed by the assistant as task-loop steps and validated against the operation's input schema. | Every operation in `admin-operations.yaml` exists in the catalog, and the web client no longer sends free-text admin commands. |

Scoped routing (WS2) stays; it selects which pack and module context to load,
not what the model does.

#### App Pack layout

The App Pack adopts the Agent Plugins layout for portability. Lumina-specific
contracts live in a reverse-domain namespace directory that other clients
ignore. `org.example.lumina/` is a placeholder until a namespace is chosen.

```text
my-app-pack/
├── plugin.json               # portable manifest; replaces pack.json as the root
├── mcp.json                  # MCP server configuration (replaces tool-adapters/)
├── skills/                   # optional portable skills
└── org.example.lumina/       # placeholder namespace; Lumina-only
    ├── pack.json             # Lumina manifest: version, compatibility, entry points
    ├── physics.json          # pack-wide invariants and policy gates
    ├── hygiene.json          # optional, additive-only hygiene rules
    ├── roles.json            # role definitions and default UI layouts per role
    ├── contracts/            # task contracts: goal, rules, completion, evidence, escalation
    ├── modules/<module>/     # bounded contexts: module.json, physics, contracts, glossary
    ├── knowledge/            # scoped knowledge libraries and indexes
    ├── ui/                   # metadata-driven views
    └── fixtures/<tool>.json  # sandbox verification fixtures, one file per tool
```

`roles.json` defines which roles exist; who holds a role comes from the
external system of record. The physical restructure follows WS11 as one step:
pilot on `template`, provide a converter, and do not keep the old layout working
in parallel. Installing a pack, discovering it, verifying it, activating it,
and invoking its tools are separate steps with separate checks.

#### Sandbox-first tool verification

A tool cannot be activated until it passes verification:

1. **Automatic conformance:** layout and path checks, a valid input schema and
   (where Lumina requires one) output schema, and negative and boundary inputs
   that must produce structured tool errors instead of crashes.
2. **Declared fixtures:** each tool's fixture file lists normal, edge, and
   error cases with expected outputs. Optional pack `pytest` tests run only for
   trusted packs, in isolation, and never as an installation side effect.

#### Deferred work

These are recorded so they are not lost. Each starts only after the first
task-loop milestone works.

| Item | Direction |
|---|---|
| Manifest-driven MCP generation (WS10) | One generic, data-driven MCP server runtime with backend adapters, such as Frappe/ERPNext REST. Introspect backend metadata, compile it to JSON Schema tool manifests that default to read-only or draft-only, verify them in the sandbox, and register them through the connector router. Generate reviewable manifests, not per-backend server code. |
| Sensor and telemetry ingest | A core telemetry envelope (device, UTC timestamp, sensor type, status, readings) with an HTTP ingest endpoint and an optional local MQTT bridge. Packs define reading schemas and threshold invariants that are evaluated without calling a model. A separate read-only MCP server exposes summaries such as latest reading, threshold breaches, and 24-hour rollups. Pilot with one consuming pack before committing the Framework to a storage choice. |
| Vector storage adapters | Keep scoped `.npz` plus `metadata.json` storage behind a clean interface. Evaluate `sqlite-vec` or LanceDB only when measurements show a scope has outgrown it. |
| Reflection and learning | Use curated execution history for model benchmarking, regression test generation, and promoting frequently repeated successful tool sequences into deterministic operators. |
| Roadmap cleanup | Move business-specific slices (25 and 30–36) to Lumina Biz, keeping only cross-domain scenarios the Framework needs to prove generic behavior. Standardize architecture docs on design by contract, control plane and data plane, bounded contexts, and observation space (PPA) and action space (MCP). |

#### Open decisions

- The reverse-domain namespace for the App Pack directory (placeholder:
  `org.example.lumina/`).
- Retention periods for task workspaces and episodic records.
- Whether the bounded black-box snapshot remains once OpenTelemetry covers
  diagnostics.

### Enterprise administration direction

Recorded from the December 2026 enterprise review. The target adopter is a
multi-business enterprise, not only a single shop. The Framework must make
deployment easy for central IT while letting each business unit run itself.

#### Reference shape

Illustrative example (neutral, not a real customer): an enterprise group owns
convenience stores, a warehouse and distribution operation, hotels, and several
casinos, one of them the flagship. Each line of business operates differently
and has its own operations head (store ops, hotel ops, casino ops). A central
IT group serves the whole enterprise. Casino IT separately administers gaming
equipment and answers to its own regulatory boundary.

Requirements drawn from that shape:

- **Hierarchy, not a flat tenant list:** enterprise → business unit (brand or
  line of business; units may nest) → site. This extends the Slice 26
  `organization_id`/`site_id` model rather than replacing it.
- **Delegated administration:** administrator roles are granted at a node and
  apply only to that node's subtree. Central IT administers the enterprise
  node; casino IT administers the casino unit, including its own technical
  policy. Operations heads govern operational policy for their unit and do not
  automatically get IT rights.
- **Easy provisioning:** central IT creates a site from a deployment template
  and supplies only site-specific values. Templates hold credential
  references, never secrets.
- **Different App Packs per unit:** each unit enables the App Packs it needs;
  units share the Framework, not their domain configuration.

#### Hub and spoke

The hub is the enterprise-level administration console (comparable to a
hosting control panel's server-wide view): hierarchy, templates, App Pack
availability, enterprise policy, and fleet health. Spokes are unit- and
site-level consoles (comparable to a per-account panel) that show only the
administrator's subtree. Both are generated from the WS9 metadata layer.

First implementation: one deployment, logically partitioned by the hierarchy.
Keep identifiers and policy resolution independent of the process so a spoke
can later run as a separate installation that reports to the hub. A regulated
environment, such as gaming equipment, may require that.

#### Configuration cascade versus user profile

These are separate mechanisms and must not be merged:

| Mechanism | Holds | Rules |
|---|---|---|
| Configuration cascade | Policy and settings: System → enterprise → business unit(s) → site → App Pack/module → role. | A lower level can tighten but never weaken a higher level's policy, matching the hygiene and physics rule. Each effective value records which level set it, so administrators can see why it applies. |
| User profile | Preferences, accessibility, and competency or learning state. | Personal settings only. Never used for authorization; cannot loosen anything the cascade sets. |

#### Administration as governed work

- Admin actions are entries in the
  [typed operation catalog](#typed-operation-catalog), rendered as forms
  and also callable by the assistant through the same validation.
- Scheduled and maintenance jobs (`daemon/scheduler.py`) run as governed
  tasks under a service actor with a lease, not as unrestricted background
  code.
- Every administrative write is checked against the actor's subtree and
  recorded in the audit log.

#### Typed operation catalog

The System pack's admin command path was built for chat. WS14 keeps the
operation handlers (`api/routes/ops/`), the System Log records, and the
commit guard, and replaces everything around them with one catalog.

Each catalog entry declares:

- input and output JSON Schemas;
- an effect class: read, write, or destructive;
- the required capability and the hierarchy scope it applies to;
- an approval policy: run immediately, or require approval and by whom;
- the audit record it writes.

Three entry points share the catalog and its validation:

| Entry point | Use |
|---|---|
| Generated forms and list views (WS9) | People working in the admin console. Read operations become list views. |
| Assistant | The model proposes a catalog operation as a task-loop step; Lumina validates it like any other tool call. Catalog operations may also be exposed as internal MCP tools. |
| Scheduler | Scheduled jobs call operations as a service actor with a lease. |

| Current | Replacement |
|---|---|
| `admin-operations.yaml` with free-text parameter descriptions for the SLM | Catalog entries. `middleware/command_schema_registry.py` and `standards/admin-command-schemas/` are the starting point. |
| `slm_parse_admin_command` and the SLM normalizer | Forms submit typed input; the assistant proposes typed steps. |
| `/api/command`, `/api/domain/command`, `/api/admin/command` with fixed role tiers | One endpoint; each operation's capability and scope decide access (WS13). |
| Staged commands held in memory (`_STAGED_COMMANDS`) | A durable approval queue, modeled on the on-disk lifecycle in `staging/staging_service.py`. |
| Query results returned as chat cards | List views generated from the output schema. |

The [restoration scope audit](restoration-scope-audit.md) lists what each
workstream keeps, changes, and retires across code, packs, standards, tests,
and docs, and the order in which retirements must happen.

#### Enterprise deferred work

| Item | Direction |
|---|---|
| Multi-installation fleet | Separate spoke installations that register with the hub, report health, and receive signed configuration. Start after WS13 works in a single deployment. |
| Lifecycle management | Staged rollout of App Pack and configuration versions by site, drift detection against the template, and rollback. Prefer Git-backed, signed configuration history. |
| Data synchronization | Keep synchronization in connectors and MCP services, with the system of record winning. Add reusable sync helpers only once two consumers need them. |
| Learning engine | Built as an App Pack. The Framework supplies page context, competency fields in the user profile, and sandbox practice environments. Demographic data is opt-in through the consent mechanism. |
| Developer experience | Pack scaffolding, local sandbox runs, and a published "time to first working integration" metric, measured in WS7. |
| Reference applications | Lumina Guild (an established virtual economy) is the primary WS7 reference scenario. Lumina Biz follows. A trading application (paper trading only) and a home application are later reference apps and are not Framework dependencies. |

#### Enterprise open decisions

- Which spokes, if any, must be separate installations from the start (for
  example, a gaming-equipment environment).
- Whether business units nest without limit or to a fixed depth.

### Lumina Biz resume gate

Lumina Biz application work stays paused until the restoration exit criteria
are demonstrated on a pinned Framework revision. Publish repeatable evidence,
including packet token counts as unrelated knowledge grows, reasoning call
counts, capability discovery and module activation costs, model memory, index
refresh scope, and deterministic workflow latency. Set measurable budgets
against the baseline rather than assuming improvement. Missing evidence or a
failed gate keeps the handoff closed.

Terms in the restoration brief are not automatically new contracts. In
particular, its Domain–State–Action terminology differs from the current
[Domain–State–Actor contract](../7-concepts/dsa-framework.md). Resolve that
terminology during baseline reconciliation; do not silently rename the
existing contract. Capability registry, invariant-state, and multi-operation
schemas likewise require review before implementation.

---

## Slice Index

| Slice | Title | Status |
|-------|-------|--------|
| [01](slices/01-framework-boundary.md) | Framework Boundary and Final Shape Documentation | Active |
| [02](slices/02-system-update-vocabulary.md) | System Update Vocabulary | Active |
| [03](slices/03-request-intake-and-classification.md) | Request Intake and Classification | Active |
| [04](slices/04-system-pack-authority-gate.md) | System Pack Authority Gate | Active |
| [05](slices/05-system-pack-sole-coding-agent-ingress.md) | System Pack as Sole Coding Agent Ingress | Active |
| [06](slices/06-coding-agent-model-pack-architecture-v2.md) | Coding Agent Model Pack Architecture V2 | Active |
| [07](slices/07-coding-agent-pack-skeleton.md) | Coding Agent Pack Skeleton | Delivered |
| [08](slices/08-job-intake-micro-context.md) | Job Intake and Micro-Context Injector | Delivered |
| [09](slices/09-context-staging-and-job-interpretation.md) | Context Staging and Job Interpretation | Delivered |
| [10](slices/10-tool-call-policy-enforcement.md) | Tool-Call Policy Enforcement & Real Test Runner | Delivered |
| [11](slices/11-three-tier-execution-interface.md) | Three-tier Execution Interface | Delivered |
| [12](slices/12-tier-2-decomposer.md) | Tier-2 Decomposer & DAG Planner | Delivered |
| [13](slices/13-tier-1-architect.md) | Tier-1 Architect & SLM Routing | Delivered |
| [14](slices/14-dag-correct-compute-orchestration.md) | DAG-Correct Compute Orchestration | Delivered |
| [15](slices/15-tier3-execution-gating.md) | Tier-3 Execution Gating and Retry Policy | Delivered |
| [16](slices/16-execution-state-persistence.md) | Execution State Persistence & Checkpoint Recovery | Delivered |
| [17](slices/17-multi-slice-orchestration-loop.md) | Multi-Slice Orchestration Loop | Delivered |
| [18](slices/18-orchestration-hardening-and-determinism.md) | Orchestration Hardening and Determinism | Delivered |
| [19](slices/19-execution-telemetry-and-trace-export.md) | Execution Telemetry and Trace Export | Delivered |
| [20](slices/20-tiered-model-and-api-key-routing.md) | Tiered Model and API Key Routing | Delivered |
| [21](slices/21-framework-boundary-reconciliation.md) | Framework Boundary Reconciliation | Delivered |
| [22](slices/22-system-pack-activation-gate.md) | System Pack Approval / Activation Gate | Delivered |
| [23](slices/23-evidence-harvest-and-teardown.md) | Evidence Harvest and Teardown | Delivered |
| [24](slices/24-system-led-evidence-commit-and-teardown-confirmation.md) | System-Led Evidence Commit and Teardown Confirmation | Delivered |
| [25](slices/25-b2b-workstream-boundary-and-task-graph.md) | B2B Workstream Boundary and Global Task Graph | Planned |
| [26](slices/26-tenant-site-actor-memory-contracts.md) | Tenant/Site/Actor Memory Contracts | Delivered |
| [27](slices/27-institutional-vector-memory-layer.md) | Institutional Vector Memory Layer | Delivered |
| 28 | Semantic Thread Routing and Context Forking | Moved to Lumina Biz (WS1) |
| 29 | Decision Precedent, Confidence, and Escalation | Moved to Lumina Biz (WS1) |
| [30](slices/30-erpnext-adapter-foundation-and-fixtures.md) | Canonical Business-System Contracts and Capability Taxonomy | Delivered |
| [31](slices/31-business-ops-pack-bootstrap.md) | Connector Registry and Capability Routing | Planned |
| [32](slices/32-auto-repair-mvp-and-single-box-deployment.md) | Business Ops Pack Bootstrap | Planned |
| [33](slices/33-erpnext-reference-connector-and-fixtures.md) | ERPNext Reference Connector and Deterministic Fixtures | Planned |
| [34](slices/34-secondary-provider-connector-and-conformance-harness.md) | Secondary Provider Connector and Conformance Harness | Planned |
| [35](slices/35-auto-repair-mvp-over-connector-abstractions.md) | Auto Repair MVP Over Connector Abstractions | Planned |
| [36](slices/36-single-box-deployment-and-operational-hardening.md) | Single-Box Deployment and Operational Hardening | Planned |

---

## Alignment Note

Slice 1 preserved the initial follow-up roadmap as the planning record at that
time. This index is the discoverability surface for the implementation
sequence that followed. Use the restoration sequence above to prioritize new
work and Slice 1 for the framework-boundary invariants it established.

---

## Roadmap Posture

The repository is being finalised into the reusable base framework. The final
base framework ships exactly two model packs:

- **System Model Pack** — sole governance/authority/ingress layer
- **Template Model Pack** — reusable approved framework template shapes

The education, agriculture, assistant, coding-agent, and business-ops packs
were learning and experimental verticals. They are archived under the
`archive/learning-verticals-2026-12` tag and removed during WS1. Lumina Dev
owns software-development orchestration, and Lumina Biz owns business packs.

See [`docs/7-concepts/framework-boundary.md`](../7-concepts/framework-boundary.md)
for the authoritative framework boundary contract.

---

## Convention

Each slice document uses the following structure:

```markdown
## Purpose
## Scope
## Out of Scope
## Required Changes
## New/Changed Contracts
## Files Likely Touched
## Acceptance Criteria
## Tests
## Ledger/Governance Impact
## Follow-Up Slices
```
