---
version: 1.10.0
last_updated: 2026-12-12
---

# Lumina Framework Roadmap

**Version:** 1.8.0
**Status:** Active
**Last updated:** 2026-12-12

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
schema-validated JSON for pack UI sidecars and runtime profiles. There is no
YAML fallback or migration path because no live deployment holds YAML data.
Tool-adapter declarations are now JSON validated against
`tool-adapter-schema-v1.json`; discovery reads only JSON and repository
verification rejects YAML adapters. Remaining application YAML: System pack
`admin-operations.yaml` (admin command definitions read by the SLM command
path), `domain-role-defaults.yaml`, `system-physics.yaml`, and
`standards/framework-tier-defaults.yaml`. Converting `admin-operations.yaml`
into typed command schemas is the prerequisite for retiring the SLM
normalizer. The integrity manifest stays in place pending WS4.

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
| Observability | OpenTelemetry | Evaluate during performance benchmarking for standard traces and metrics. It complements, and does not replace, Lumina's structured execution evidence and integrity checks. |
| Mathematical computation | SymPy, NumPy, SciPy as appropriate | Use established libraries for supported calculations when needed. Lumina retains the domain-specific constraints, inputs, and validation of results. |
| Inference serving | Deployment-selected provider (for example, vLLM) | Keep serving/runtime selection outside the core. Lumina owns model selection and invocation policy, not a mandatory inference server. |

### Restoration sequence

| Phase | Work | Evidence required to exit |
|---|---|---|
| 1. Establish the baseline | Review the three candidate diffs against Framework main, inventory existing runtime and test coverage, and reconcile overlapping slice status. | Pin the baseline commit and test results. For each patch, record what already exists and what needs integration or replacement. |
| 2. Restore scoped packs and routing | Integrate only the missing behavior from the earlier patches: scoped glossary routing, declarative HMVC pack/module contracts, and selective activation. Authenticate the actor and mint a Tool Token before spaCy triage and MiniLM glossary routing. | Route to the right pack and module without loading unrelated knowledge, modules, or capabilities. Ambiguity must not broaden access; selection never grants authority. |
| 3. Separate knowledge versioning from runtime evidence | Use Git as the revision source for repository-managed knowledge and configuration. Activate pack/module libraries lazily and invalidate only affected index scopes. Retire redundant document-version tracking only after its consumers are accounted for. | A knowledge change refreshes affected scopes without a full rebuild. Source revisions remain distinct from execution evidence; this roadmap change does not remove current integrity checks. |
| 4. Standardize governed capabilities | Use MCP as the preferred external interface. Packs declare capability references rather than duplicate native tools; cross-domain calls use the owning domain's API. External systems remain authoritative for their data, with Frappe/ERPNext optional. | Swap a compatible MCP backend without modifying core orchestration. Denied capabilities are absent from generated context and rejected at execution; connector discovery alone never authorizes invocation. |
| 5. Restore invariant-driven PPA | Use standing orders, current state, and invariant requirements to resolve what an operation still needs. Execute established workflows deterministically. Build a just-in-time Prompt Packet Assembly (PPA) payload only when inference is needed, with relevant knowledge and Tool Token-authorized capabilities. | An established workflow makes zero reasoning-model calls. An inference-required turn excludes unrelated context and unauthorized tools. Missing required evidence prevents progression. |
| 6. Complete bounded execution and governance | Resolve dependencies across operations in a turn, validate intermediate results, and persist resumable state and structured execution evidence outside models. Keep transactional state in the owning system of record and SOPs/playbooks in institutional memory; never store raw chat there. | Resume an interrupted workflow without model memory. Verify dependency order, denial of unauthorized reads/actions/transitions, and trace integrity independently of model assertions. |
| 7. Validate across domains | Run representative education (algebra assessment), food service (forecasting and production planning), and automotive (estimates and repair workflow) scenarios through the same core. Prefer local execution where practical and authorize any external inference. | All three scenarios pass without domain-specific core edits. Record commands, outcomes, and performance baselines before approving the Lumina Biz handoff. |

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
| WS3. Actor authority and Tool Token | 2, 4–6 | WS1 | Define the Tool Token contract and a minimal fixture-backed issuance and validation path. | Authority constrains routing, retrieval, prompt context, and capability execution; current token handling has been reviewed against maintained standards. |
| WS4. Knowledge revisions and retrieval | 3 | WS2 | Inventory `MANIFEST.yaml` consumers and identify Git revision inputs. | Repository revisions drive scoped refresh, integrity responsibilities are preserved, and FTS5 is adopted or rejected based on evaluation. |
| WS5. Governed MCP capabilities | 4 | WS2, WS3 | Add capability references and one fixture-backed business-category MCP server. | One compatible backend can be swapped without core changes, and unauthorized capabilities are absent from context and rejected on execution. |
| WS6. Invariant-driven PPA and execution | 5–6 | WS2, WS3 | Trace existing PPA, standing-order, invariant, and multi-task paths against the restoration exit evidence. | Deterministic workflows avoid inference, required evidence gates progress, and interrupted work resumes from persisted state. |
| WS7. Cross-domain validation and benchmarks | 7 | WS4, WS5, WS6 | Define representative scenarios, metrics, and budgets. | Education, food service, and automotive scenarios pass on a pinned revision with published evidence for the Lumina Biz gate. Scenario packs are supplied as external fixtures or by consuming projects, not shipped in Framework `model-packs/`. |
| WS8. Configuration contracts | 2–3 | WS2 | Migrate runtime configuration and the domain registry to JSON Schema first; then publish UI, profile, and tool-adapter schemas and migrate existing user profiles. | All configuration a builder can edit is schema-validated JSON, existing profiles are migrated, profile reads and writes use JSON only, and the custom YAML configuration loader is retired. |
| WS9. Metadata layer and admin UI | 2–6 | WS8, WS3 | Define a DocType-style metadata layer over the configuration schemas and render one pack-manifest form and list view from it. | Administrators can view and edit pack configuration through generated forms and lists, with server-side schema validation and authorization on every write. |
| WS10. Pack and MCP builders | 4–6 | WS9, WS5 | Build a pack builder that creates a valid pack from the template through the admin UI. | A pack can be created and configured, and MCP servers registered, scoped, validated, and test-invoked, through deterministic builders; AI assistance only suggests. |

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
| Configuration contracts | Pack, module, runtime, domain registry, UI, and profile configuration use JSON validated by published JSON Schemas. Runtime profile reads and writes are JSON-only. Tool adapters are JSON validated against `tool-adapter-schema-v1.json`. System admin operations, role defaults, system physics, and framework tier defaults remain in later WS8 slices. | WS2 (pack manifest and module config), WS8 |
| Metadata-driven admin UI | A DocType-style metadata layer over JSON Schema defines forms, lists, field help, and layout. The admin frontend generates its views from that metadata instead of hand-built screens. | WS9 |
| Pack and MCP builders | Deterministic builders create and configure packs, and register MCP servers, tool schemas, backing services, and capability scopes, with validation and test invocation. AI may retrieve information and suggest values; it does not control the build. | WS10 |
| MCP capabilities | MCP is the standard interface for tool discovery and invocation, not the implementation. Lumina decides which capabilities an actor may use and which are relevant to a request; backends such as ERPNext, databases, and APIs sit behind MCP servers. | WS5 |
| Knowledge service | Knowledge libraries keep their pack and module boundaries. A knowledge service indexes and retrieves them, a storage abstraction scales from flat files, and a Knowledge MCP gives authorized models standard access. | WS4 |

These are direction decisions. Each workstream confirms its contracts against
the repository before implementation.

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
