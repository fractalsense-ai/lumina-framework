---
version: 2.5.0
last_updated: 2027-01-02
---

# Lumina Framework Roadmap

**Version:** 2.5.0
**Status:** Active
**Last updated:** 2027-01-02

---

## Overview

Lumina Framework is a domain-independent, local-first **governed intelligence
platform**. This roadmap covers only what the Framework itself must provide:

- the runtime that App Packs run on;
- the consoles that provision and administer a deployment;
- the App Pack contract that applications install against.

Business features belong to App Packs and to applications built on the
Framework, such as Lumina Biz (its form is an
[open decision](#open-decisions)).

The Framework is configuration-driven. Developers and administrators work
through published contracts and generated interfaces, much like Frappe; custom
code is the exception, not the default.

**The configured environment is the AI harness.** The hierarchy, activated
packages, capability contracts and bindings, roles, entitlements, policies,
and available inference resources together define what each actor can see
and do. When AI is enabled, the assistant works inside that same
configuration, resolved for the authenticated actor at request time. There is
no separate AI configuration to build or keep in sync, and the model is never
the source of permissions or boundaries. A package defines a capability once;
people (through forms), automation (through the scheduler), and the assistant
all use that one definition.

**AI is optional.** Every deployment must run without generative AI or an
external inference service. Forms, deterministic workflows, administration,
and retrieval work without one. Inference adds reasoning where an
administrator enables it; it is never a dependency of the Framework or of an
App Pack's required functions. The aim is to make AI infrastructure
accessible without making it mandatory.

The roadmap has five parts:

| Part | Question it answers | Workstreams |
|---|---|---|
| [Scope](#scope) | What does the Framework own, and where does it stop? | WS0, WS1 |
| [Platform runtime](#platform-runtime) | How is a request authorized, routed, given context, and executed under governance? | WS2–WS6, WS8, WS12 |
| [Administration](#administration) | How does central IT provision an enterprise, and how do units and sites run themselves? | WS9, WS10, WS13, WS14 |
| [App Pack contract](#app-pack-contract) | How is an application packaged, installed, verified, and activated? | WS11 |
| [Lumina Biz release gate](#lumina-biz-release-gate) | What evidence shows the Framework is ready for its first application? | WS7 |

Each workstream has its own document under [`workstreams/`](workstreams/),
with its first deliverable, exit criteria, scope decisions, and progress.
Earlier slice-by-slice planning is kept in the [slice history](slice-history.md).
It is a historical record and does not set priorities.

---

## Framework restoration: current priority

Restore and validate the Framework before resuming Lumina Biz application
work. Lumina Biz consumes the Framework; it does not add vertical logic to the
core.

### Current status

- **WS1 (done).** The archive tag `archive/learning-verticals-2026-12`
  preserves the learning verticals. Boundary and escalation work landed through
  [#100](https://github.com/fractalsense-ai/lumina-framework/pull/100). The
  learning-vertical and signals removal from
  [#101](https://github.com/fractalsense-ai/lumina-framework/pull/101) reached
  `main` through [#102](https://github.com/fractalsense-ai/lumina-framework/pull/102)
  because #101 merged into its stacked base after #100 had already merged.
- **WS2 (done).** Scoped glossary routing, JSON pack and module contracts, and
  selective activation landed through
  [#103](https://github.com/fractalsense-ai/lumina-framework/pull/103) and
  [#104](https://github.com/fractalsense-ai/lumina-framework/pull/104).
- **WS8 (in progress).** Runtime configuration and the domain registry moved to
  schema-validated JSON in
  [#105](https://github.com/fractalsense-ai/lumina-framework/pull/105), pack UI
  sidecars and runtime profiles in
  [#106](https://github.com/fractalsense-ai/lumina-framework/pull/106), and
  tool-adapter declarations in
  [#107](https://github.com/fractalsense-ai/lumina-framework/pull/107). Because
  there are [no live deployments](#no-live-deployments), none of these keeps a
  YAML fallback or migration path. A first cleanup PR deleted the duplicate
  `system-physics.yaml` and three unused YAML files. The remaining work removes YAML outright;
  the [YAML removal inventory](workstreams/ws08-configuration-contracts.md#yaml-removal-inventory)
  lists what is left.

Four December 2026 reviews shaped this roadmap:

| Review | Outcome | Where it lives |
|---|---|---|
| Architecture | A UI-first, governed task loop in which the model proposes each step and Lumina verifies it; App Pack packaging; core input hygiene. The turn interpreter, the turn task graph, and per-pack NLP pre-interpreters are retired. | [Platform runtime](#platform-runtime), WS6, WS11, WS12 |
| Enterprise | Multi-business tenancy: an enterprise → business unit → site hierarchy, delegated subtree administration, deployment templates, and a configuration cascade kept separate from the user profile. Lumina Guild became the primary cross-domain reference scenario. | [Administration](#administration), WS9, WS13 |
| System pack | The admin command path was built for chat. A typed operation catalog shared by forms, the assistant, and the scheduler replaces it. | WS14 |
| Scope | The Framework stops at the platform runtime, provisioning, and system administration. Business-specific roadmap items move to Lumina Biz or App Packs. | [Scope](#scope) |

The [restoration scope audit](restoration-scope-audit.md) records what each
workstream keeps, changes, and retires across the codebase.
[WS15](workstreams/ws15-documentation-reconciliation.md) does the same for
the documentation: it classifies every document and sets the authority rules
that keep documentation from drifting away from this roadmap.

### Workstream index

Each workstream starts from the current Framework `main`, lands in small
reviewable PRs, and records the commands and results that satisfy its exit
evidence. A workstream is not complete until the documents it owns are
reconciled ([WS15 rule 9](workstreams/ws15-documentation-reconciliation.md#authority-and-ownership-rules)).
A workstream may run in parallel with others once its dependencies are
satisfied. Phases refer to the [delivery phases](#delivery-phases).

| Workstream | Part | Status | Phases | Depends on |
|---|---|---|---|---|
| [WS0. Baseline and governance](workstreams/ws00-baseline-and-governance.md) | Scope | Partly done | 1 | — |
| [WS1. Framework boundary cleanup](workstreams/ws01-framework-boundary-cleanup.md) | Scope | Done; follow-up open | 1–2 | WS0 |
| [WS2. Scoped routing and HMVC](workstreams/ws02-scoped-routing-and-hmvc.md) | Platform runtime | Done | 2 | WS1 |
| [WS3. Actor authority and Tool Token](workstreams/ws03-actor-authority-and-tool-token.md) | Platform runtime | Not started | 2, 4–6 | WS1 |
| [WS4. Knowledge revisions and retrieval](workstreams/ws04-knowledge-revisions-and-retrieval.md) | Platform runtime | Started: MANIFEST.yaml replaced by Git | 3 | WS2 |
| [WS5. Governed MCP capabilities](workstreams/ws05-governed-mcp-capabilities.md) | Platform runtime | Not started | 4 | WS2, WS3 |
| [WS6. Governed task loop and PPA](workstreams/ws06-governed-task-loop-and-ppa.md) | Platform runtime | Not started | 5–6 | WS2, WS3 |
| [WS7. Cross-domain validation and benchmarks](workstreams/ws07-cross-domain-validation-and-benchmarks.md) | Release gate | Not started | 7 | WS4, WS5, WS6, WS13 |
| [WS8. Configuration contracts](workstreams/ws08-configuration-contracts.md) | Platform runtime | In progress | 2–3 | WS2 |
| [WS9. Metadata layer and admin UI](workstreams/ws09-metadata-layer-and-admin-ui.md) | Administration | Not started | 2–6 | WS8, WS3, WS13, WS14 |
| [WS10. Pack and MCP builders](workstreams/ws10-pack-and-mcp-builders.md) | Administration | Not started | 4–6 | WS9, WS5 |
| [WS11. App Pack packaging](workstreams/ws11-app-pack-packaging.md) | App Pack contract | Not started | 2–4 | WS8, WS5 |
| [WS12. Input hygiene and interpreter retirement](workstreams/ws12-input-hygiene-and-interpreter-retirement.md) | Platform runtime | Not started | 5–6 | WS6, WS8, WS14 |
| [WS13. Enterprise hierarchy and provisioning](workstreams/ws13-enterprise-hierarchy-and-provisioning.md) | Administration | Not started | 2–4 | WS3, WS8 |
| [WS14. Typed operation catalog](workstreams/ws14-typed-operation-catalog.md) | Administration | Not started | 2–6 | WS3, WS8, WS13 |
| [WS15. Documentation reconciliation](workstreams/ws15-documentation-reconciliation.md) | Scope | Planned; audit done | 1–7 | WS0 |

WS8 follows the completed WS2 and comes before the other workstreams build on
configuration, so later work uses the published contracts.

---

## Scope

### What the Framework owns

The Framework relates to Lumina applications the way a hosting control-panel
stack relates to the websites it hosts. WHM and cPanel, with the web server
underneath, provide the runtime, the administration, and the install
mechanism; they do not build the sites.

| Hosting analogy | Lumina Framework | Workstreams |
|---|---|---|
| Web server, language runtime, and database | Governed runtime: actor authority and tool leases, scoped routing, the knowledge service, the MCP gateway, the governed task loop and PPA, input hygiene, and the System Log. | WS2–WS6, WS8, WS12 |
| WHM (server administration) | Enterprise console: provisioning, deployment templates, the enterprise → business unit → site hierarchy, delegated administrators, and the configuration cascade. | WS13, WS9 |
| cPanel (account administration) | Unit and site consoles generated from metadata: users, roles, installed App Packs, and configuration within the limits the enterprise allows. | WS9, WS13 |
| WHM API | Typed operation catalog shared by forms, the assistant, and the scheduler. | WS14 |
| One-click installer catalog | Package catalog of approved, pinned [packages](#package-model): App Packs, integration packages that connect existing systems, and service packages that install self-hosted software such as ERPNext through governed lifecycle operations. Plus builders for packs and MCP servers. | WS11, WS5, WS13, WS14, WS10 |
| Hosted applications | **Not the Framework.** Lumina Biz, business App Packs, BI, forecasting, scheduling, and reference scenarios such as Lumina Guild. Systems of record such as ERPNext, Odoo, or 7shifts are hosted software too: the Framework can install them (service packages) and connect them (integration packages), but does not build them. | — |

The Framework ships exactly two packs:

- the **System pack**, which holds governance, authority, and the
  administration operations;
- the **Template pack**, which holds approved shapes for new packs.

The [framework boundary](../7-concepts/framework-boundary.md) is the
authoritative boundary contract.

### Out of Framework scope

These items were on earlier versions of this roadmap. They are not Framework
work.

| Item | Owner |
|---|---|
| Business slices: the auto repair MVP (32, 35), the ERPNext reference connector (33), and the secondary provider connector (from 34) | Lumina Biz, as business App Packs and MCP servers. |
| Sensor and telemetry ingest | An App Pack with its own MCP server. The Framework supplies what it builds on: schema validation, invariant evaluation, and the System Log. |
| Learning engine | An App Pack. The Framework supplies page context, profile fields, and sandbox environments; see [WS13 deferred work](workstreams/ws13-enterprise-hierarchy-and-provisioning.md#enterprise-deferred-work). |
| Reflection: model benchmarking, regression test generation, and promoting repeated tool sequences into deterministic operators | Lumina Biz or a later App Pack, using the execution history the Framework already records. |
| Trading and home applications | Later reference applications. They are not Framework dependencies. |
| Software-development orchestration | Lumina Dev. |
| Education, agriculture, assistant, coding-agent, and business-ops packs | Archived under `archive/learning-verticals-2026-12` and removed in WS1. |

The generic parts of the other business-era slices stay, following the
[restoration scope audit](restoration-scope-audit.md):

- Slice 25's global task graph is superseded by the governed task loop (WS6)
  and the hierarchy (WS13).
- Slice 30's canonical contracts and Slice 31's connector routing core are
  reconciled with MCP capabilities in WS5.
- Slice 34's conformance harness moves to WS10.
- Slice 36's single-box deployment becomes one deployment shape in WS13.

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

### Terminology

| Term | Meaning |
|---|---|
| Lumina Framework | A domain-independent, local-first **governed intelligence platform** (in full, a governed intelligence infrastructure platform). Deterministic code outside the model enforces authorization, invariants, hygiene, and tool execution (control plane); the model reasons over the context it is given (data plane). The intelligence is a property of the assembled system, not of the model alone. This replaces the "neuro-symbolic" label. |
| Domain | The real-world environment Lumina operates in, such as a business, home, or farm. |
| Module | A bounded context inside a pack, activated only when needed. |
| Package | The unit Lumina installs from a pinned Git revision. One contract with a `kind`: `system`, `template`, `app`, `integration`, or `service`. See the [package model](#package-model). |
| App Pack | A package of kind `app`: a portable, installable bundle of contracts, schemas, UI views, and capability references for a user-facing domain. It replaces the term "model pack"; physical paths change in WS11. |
| System Pack | Lumina's internal governance pack (`model-packs/system/`), kind `system`. |
| Integration package | A package of kind `integration`: connects Lumina to one external system (ERPNext, Odoo, 7shifts, a game API) through an MCP server and provides capabilities. It replaces the Slice 30 "business system connector". |
| Service package | A package of kind `service`: the installer for self-hosted software. It declares the resources it needs (install location, port, database, storage), the releases it offers, and its health checks. Optional; hosted SaaS systems have none. |
| Capability contract | A versioned, namespaced operation contract such as `inventory.read@1` with input and output JSON Schemas. App Packs depend on capability contracts, not on providers. |
| Inference resources | The inference runtime (software that serves models), model artifact (weights and their metadata), inference deployment (a runtime serving models on allocated resources), and inference endpoint (the registered interface consumers call). Each has its own lifecycle. See [inference resources](#inference-resources). |
| Lumina Biz | Business App Packs, BI, forecasting, scheduling, dashboards, and integrations such as ERPNext, built on the Framework. Planned as a separate application; whether it stays one is an [open decision](#open-decisions). |

---

## Platform runtime

The model provides the reasoning. Lumina holds state, tools, knowledge,
governance, and the record of past work. Models are stateless and replaceable;
tasks are stateful, so a task survives the conversation and the model that
started it.

A request passes through the runtime in this order:

1. Authenticate the actor against the system of record and issue a scoped tool
   lease (WS3).
2. Apply core input hygiene (WS12).
3. Route to the right pack and module without loading unrelated knowledge or
   capabilities (WS2).
4. Run the governed task loop. The model proposes one step at a time; Prompt
   Packet Assembly gives each step only the knowledge (WS4) and authorized
   capabilities (WS5) it needs; Lumina checks authority, schema, and contract
   rules before executing the step (WS6).
5. Record decisions and state changes in the System Log.

Steps 1–3 and Lumina's checks in step 4 are deterministic. Routing resolves
scope from structured context first (page, workflow, event, or API metadata),
then glossary and keyword matching, and uses MiniLM similarity only when those
are insufficient ([resolution order](workstreams/ws02-scoped-routing-and-hmvc.md#resolution-order)).
Knowledge retrieval is separate and runs only when a step needs it. No
generative model pre-processes input (the earlier SLM pre-pass is retired in
WS12), and spaCy is not part of the core request path. When a step needs inference, it
declares an inference profile, and the router resolves it to an endpoint the
node has bound ([inference resources](#inference-resources)).

This pipeline executes the harness; it does not define it. What an actor and
the assistant may see and do comes from the configured environment (see the
[overview](#overview)), resolved here for the authenticated actor, scope, and
runtime availability at request time. The pipeline holds no capabilities,
permissions, or policies of its own, so a configuration change takes effect on
the next request without any separate AI configuration.

| Workstream | What it delivers |
|---|---|
| [WS2](workstreams/ws02-scoped-routing-and-hmvc.md) | Scoped glossary routing, HMVC pack and module contracts, and selective activation. |
| [WS3](workstreams/ws03-actor-authority-and-tool-token.md) | Actor authentication and short-lived, scoped tool leases. |
| [WS4](workstreams/ws04-knowledge-revisions-and-retrieval.md) | The knowledge service, Git-based revisions, and scoped index refresh. |
| [WS5](workstreams/ws05-governed-mcp-capabilities.md) | The MCP gateway, sandbox-first tool verification, and backend substitution without core changes. |
| [WS6](workstreams/ws06-governed-task-loop-and-ppa.md) | The governed task loop, Prompt Packet Assembly, and the task workspace. |
| [WS8](workstreams/ws08-configuration-contracts.md) | JSON configuration validated by published JSON Schemas, and removal of YAML. |
| [WS12](workstreams/ws12-input-hygiene-and-interpreter-retirement.md) | Core input hygiene, and retirement of the turn interpreter, the turn task graph, and per-pack NLP pre-interpreters. |

### Interaction model

The UI is the primary interface. Most work happens through generated forms and
lists, which send typed data that Lumina validates against the metadata schema
without calling a model. When a person needs help, they open the chat
assistant from the page they are on. The prompt then includes page context:
the active page, selected record, filters, and the actor's role. Page context
is a routing hint, not an authority claim; Lumina resolves authority on the
server. Chat-only interaction remains supported but is no longer the design
center.

### Operational contract model

Every operation uses one model for what it requires. Packs declare the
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

---

## Administration

The target adopter is a multi-business enterprise, not only a single shop.
Central IT must be able to provision a deployment without a struggle, while
each business unit and site runs its own operations.

| Console | Used by | What it does |
|---|---|---|
| Enterprise console | Central IT | Provisions business units and sites from deployment templates, delegates administrators, and sets enterprise limits that cascade down. |
| Unit and site consoles | Unit and site administrators | Manage users and roles, install and activate App Packs from the catalog, and adjust configuration within inherited limits. |
| Operation catalog | Forms, the assistant, and the scheduler | Exposes every administrative action as a typed operation with a schema, an authority rule, and staging. |

Administration follows three rules:

- An administrator acts only within their own subtree of the hierarchy.
- The configuration cascade only tightens what a parent allows, and it stays
  separate from the user profile.
- Administrative actions go through the operation catalog, not through
  natural-language commands parsed from chat.

| Workstream | What it delivers |
|---|---|
| [WS13](workstreams/ws13-enterprise-hierarchy-and-provisioning.md) | The hierarchy, delegated administration, deployment templates, the configuration cascade, and hub-and-spoke consoles. |
| [WS9](workstreams/ws09-metadata-layer-and-admin-ui.md) | A DocType-style metadata layer over JSON Schema, and admin views generated from it. |
| [WS14](workstreams/ws14-typed-operation-catalog.md) | The typed operation catalog that replaces the chat-built admin command path. |
| [WS10](workstreams/ws10-pack-and-mcp-builders.md) | Deterministic builders for packs and MCP server registrations, with validation and test invocation. AI may suggest values; it does not control the build. |

---

## App Pack contract

An App Pack is the unit an application installs. It uses the Agent Plugins
layout (`plugin.json`, `mcp.json`, `skills/`) as its portable outer layer.
Lumina-specific contracts live in the `ai.example/` namespace directory, which
other clients ignore. The full layout is in
[WS11](workstreams/ws11-app-pack-packaging.md#app-pack-layout).

The contract has four rules:

- Packs hold contracts, physics, UI metadata, knowledge, and fixtures. Tools
  live in MCP servers that packs reference by capability, so a backend can be
  swapped behind the same call.
- Installing, discovering, verifying, activating, and invoking are separate
  steps with separate checks. Installation is not activation.
- Every tool is verified against its fixtures in a sandbox before activation
  ([WS5](workstreams/ws05-governed-mcp-capabilities.md)).
- Lumina's mandatory checks never depend on portable hooks.

### Package model

Decided. App Packs are one kind of package. All packages share one contract
(the WS11 manifest) with a `kind` field; there is one package manager, not one
per kind.

| Kind | Purpose | Example |
|---|---|---|
| `system` | Framework governance. Ships with the Framework; cannot be replaced or installed by others. | System pack |
| `template` | Approved shapes for new packages. Ships with the Framework. | Template pack |
| `app` | Domain functionality. Requires capabilities. | Inventory, guild management |
| `integration` | Connects one external system through an MCP server. Provides capabilities. | ERPNext, Odoo, 7shifts |
| `service` | Lifecycle operations for self-hosted software. Optional. | Self-hosted ERPNext, PostgreSQL |

ERPNext therefore ships as an integration package and, for organizations that
self-host it, an optional service package. A hosted product such as 7shifts
has only an integration package.

The objects are separate and each has its own authority:

| Object | Meaning | Changed by |
|---|---|---|
| Package | A definition at a pinned Git revision | Publisher |
| Catalog entry | A package version approved for this installation | Platform operator |
| Entitlement | A node may use a package ([open decision](#open-decisions)) | Administrator at or above the node, narrowing only |
| Activation | A package is active at a node | Node administrator, if entitled |
| Service instance | A running system, either managed by a service package or external | IT administrator at the owning node |
| Connection | An endpoint plus a secret reference to one service instance | IT administrator at the owning node |
| Capability binding | Which connection serves a capability at a node | Node administrator |
| Execution | A capability call | Actor holding a lease and an operational role |

- Each step is a separate grant. Entitlement does not activate, activation
  does not bind, binding does not grant execution, and IT authority over a
  service instance does not grant access to its data.
- App Packs depend on capability contracts, not on providers, so swapping
  ERPNext for Odoo changes only a binding. Providers are not assumed
  interchangeable because operation names match: a provider must pass the
  capability contract's conformance suite ([WS10](workstreams/ws10-pack-and-mcp-builders.md)).
  A pack may still depend on a specific provider when it has to.
- A node may bind to a connection its ancestor owns only when the owner
  explicitly shares it down the subtree (for example, central IT's shared
  ERPNext). Sharing is a per-connection setting, off by default. Sibling
  nodes never see each other's connections.
- Installation has three owners, as in a hosting control panel:
  - **Lumina authorizes and initiates it.** An administrator selects the
    release and provisions the resources the service package asks for:
    install location, port, a new or existing database, and storage. Lumina
    then runs the package's health checks.
  - **The installer owns the procedure.** It runs in an isolated runner
    outside the Framework process.
  - **The node's users own the application afterwards.** Setup and
    configuration inside ERPNext belong to its users; Lumina does not manage
    them.

  Each Lumina step is a [WS14](workstreams/ws14-typed-operation-catalog.md)
  typed operation: the model may propose one, Lumina validates it, and an
  administrator approves it. The model never composes installation commands.
  Upgrade, backup, and uninstall are offered only when the installer declares
  them.
- Trust: community sources are allowed for every kind once a package passes
  verification. Service packages must also be signed by a publisher the
  platform operator has approved, because installers run with host privileges
  that sandbox fixtures cannot fully check. App and integration packages need
  an approved source and a pinned commit. Git integrity alone does not
  establish publisher trust.

| Scenario | Path |
|---|---|
| Existing ERPNext | Register an external service instance, add a connection, bind capabilities. No service package. |
| New ERPNext for a small business | Service package installs a managed instance; then the same steps as above. Installing and binding are separate approvals. |
| Several ERPNext instances | Each owning node has its own instance and connection; bindings resolve per node. |
| SaaS with no installer | Integration package only. |
| Replace a provider | Change the binding; App Packs and core are unchanged. |

| Workstream | What it delivers |
|---|---|
| [WS11](workstreams/ws11-app-pack-packaging.md) | The App Pack layout, the shared package manifest and its `kind` field, conversion of the `system` and `template` packs, and the install and activation steps. |
| [WS5](workstreams/ws05-governed-mcp-capabilities.md) | Capability contracts, integration packages, node-scoped connections, and capability bindings. |
| [WS13](workstreams/ws13-enterprise-hierarchy-and-provisioning.md) | Entitlements, service instance ownership, and sharing connections down the subtree. |
| [WS14](workstreams/ws14-typed-operation-catalog.md) | Service lifecycle operations as typed operations. |

### Inference resources

Decided. Inference is provisioned and consumed through the package model, not
through a separate AI subsystem or installer.

| Concept | Package-model object | Notes |
|---|---|---|
| Inference runtime (for example vLLM, llama.cpp, Ollama) | `service` package | Examples, not Framework dependencies. Installed like any self-hosted software. |
| Model artifact | Model artifact record | Weights, version, format, quantization, licence, declared capabilities, and a content hash. Acquired and verified separately from the runtime. Not a package kind. |
| Inference deployment | Service instance | A runtime serving one or more model artifacts on allocated resources, owned by a node. |
| Inference endpoint | Connection | Managed deployments, existing self-hosted servers, and commercial providers all register the same way. Lumina need not manage the host. |
| Inference as a capability | Capability contract | For example `inference.generate@1` and `inference.embed@1`. |
| Which endpoint serves a step | Capability binding per inference profile | Resolved by the router ([WS5](workstreams/ws05-governed-mcp-capabilities.md#inference-capabilities)). |

- **Separate lifecycles.** A model can change without reinstalling the
  runtime, the runtime can change without changing the endpoint consumers
  use, and an endpoint can be registered without Lumina managing its host.
  Changing a provider or model changes only bindings; App Packs, capability
  contracts, integrations, and governance configuration stay as they are.
- **Inference profiles.** A step declares the profile it needs, such as
  `light`, `standard`, or `heavy`, and a minimum context length. A node
  administrator binds each profile to an endpoint, so tasks that need little
  reasoning go to smaller local models. The router resolves the binding
  deterministically; no model chooses a model. Profile selection is not a
  preprocessing stage and does not change routing.
- **AI-optional packs.** App Packs list inference capabilities as optional
  unless a function cannot exist without them. A pack such as a
  convenience-store bundle installs and runs its required functions with no
  inference binding; its AI-enhanced functions turn on when a binding is
  added, without reinstalling anything.
- **Inference access is its own grant.** Permission to call an inference
  endpoint grants no access to records, MCP servers, capability contracts,
  App Pack functions, tool execution, or administrative operations.
- **Embeddings run in process by default.** MiniLM runs through
  sentence-transformers, so retrieval needs no external service. An external
  embedding endpoint is optional, bound through `inference.embed@1`.
- **AI-assisted development is governed.** Packs, MCP servers, schemas, and
  tests drafted with AI are proposals. They go through the same verification,
  signing, approval, and installation path as any package; the model never
  grants itself capabilities, permissions, or deployment authority.

**Host discovery and compatibility assessment** are reusable for every
service package, not only inference:

- Discovery collects host facts deterministically: operating system, kernel,
  and architecture; CPU and instruction sets; total, available, and
  allocated memory; GPU, VRAM, drivers, and acceleration backends; storage
  capacity and media; container runtime; installed dependencies; existing
  services and allocations; and current utilization. It runs on the local
  host or an authorized remote target through the service lifecycle runner
  ([deferred work](#deferred-work)).
- Service packages declare hardware requirements with their other
  installation requirements. Model artifacts declare parameter count, format,
  quantization, context length, and memory needs, including runtime and KV
  cache overhead and CPU/GPU offloading support.
- A deterministic assessment compares the requirements with the discovered
  facts, existing allocations, expected concurrency, required headroom, and
  policy, and explains its result as one of: **Recommended**,
  **Compatible**, **Potentially unstable**, **Not advisable**, or
  **Incompatible**. Unknown or unverified facts are shown as unknown, never as
  a recommendation. A model never decides whether mandatory requirements are
  met.
- Guided deployment: select a target, run discovery, review the assessed
  runtime and model options, choose one, review its requirements and limits,
  approve, monitor progress, verify health and a test inference, and register
  the endpoint. Each Lumina step is a WS14 typed operation. The installer
  prepares the environment, acquires and verifies the model, and configures
  and starts the service, with version pinning, secret references, failure
  recovery, and rollback where it declares them.

| Workstream | What it delivers |
|---|---|
| [WS4](workstreams/ws04-knowledge-revisions-and-retrieval.md) | In-process MiniLM embeddings as the default. |
| [WS5](workstreams/ws05-governed-mcp-capabilities.md#inference-capabilities) | Inference capability contracts, profile bindings, and provider adapters behind them. |
| [WS6](workstreams/ws06-governed-task-loop-and-ppa.md) | Per-step inference profiles and the no-inference path. |
| [WS11](workstreams/ws11-app-pack-packaging.md#package-kinds-and-manifest-fields) | Hardware requirements in the manifest and the model artifact record. |
| [WS13](workstreams/ws13-enterprise-hierarchy-and-provisioning.md#service-instances-and-connections) | Inference deployments and endpoints owned and shared like other service instances and connections. |

---

## Lumina Biz release gate

Lumina Biz application work stays paused until the restoration exit criteria
are demonstrated on a pinned Framework revision.
[WS7](workstreams/ws07-cross-domain-validation-and-benchmarks.md) runs three
reference scenarios through the same core:

- Lumina Guild, a real, established virtual economy covering inventory,
  procurement, production planning, and market intelligence;
- a structurally different Lumina Biz scenario;
- the enterprise provisioning scenario from WS13.

Scenario packs and integrations live in their application repositories or in
external fixtures, not in Framework `model-packs/`.

Publish repeatable evidence, including:

- packet token counts as unrelated knowledge grows;
- reasoning call counts;
- capability discovery and module activation costs;
- model memory;
- index refresh scope;
- deterministic workflow latency.

Set measurable budgets against the baseline rather than assuming improvement.
Missing evidence or a failed gate keeps the handoff closed.

Terms in the restoration brief are not automatically new contracts. In
particular, its Domain–State–Action terminology differs from the current
[Domain–State–Actor contract](../7-concepts/dsa-framework.md). Resolve that
terminology during baseline reconciliation; do not silently rename the
existing contract. Capability registry, invariant-state, and multi-operation
schemas likewise require review before implementation.

---

## Delivery phases

| Phase | Work | Evidence required to exit |
|---|---|---|
| 1. Establish the baseline | Review the three candidate diffs against Framework main, inventory existing runtime and test coverage, and reconcile overlapping slice status. | Pin the baseline commit and test results. For each patch, record what already exists and what needs integration or replacement. |
| 2. Restore scoped packs and routing | Integrate only the missing behavior from the earlier patches: scoped glossary routing, declarative HMVC pack/module contracts, and selective activation. Authenticate the actor and mint a Tool Token before routing; routing uses structured context and glossary matching first, with MiniLM as a conditional fallback. | Route to the right pack and module without loading unrelated knowledge, modules, or capabilities. Ambiguity must not broaden access; selection never grants authority. |
| 3. Separate knowledge versioning from runtime evidence | Use Git as the revision source for repository-managed knowledge and configuration. Activate pack/module libraries lazily and invalidate only affected index scopes. Retire redundant document-version tracking only after its consumers are accounted for. | A knowledge change refreshes affected scopes without a full rebuild. Source revisions remain distinct from execution evidence; this roadmap change does not remove current integrity checks. |
| 4. Standardize governed capabilities | Use MCP as the preferred external interface. Packs declare capability references rather than duplicate native tools; cross-domain calls use the owning domain's API. External systems remain authoritative for their data, with Frappe/ERPNext optional. | Swap a compatible MCP backend without modifying core orchestration. Denied capabilities are absent from generated context and rejected at execution; connector discovery alone never authorizes invocation. |
| 5. Restore invariant-driven PPA | Use standing orders, current state, and invariant requirements to resolve what an operation still needs. Execute established workflows deterministically. Build a just-in-time Prompt Packet Assembly (PPA) payload for each inference step, using page context, relevant knowledge, and capabilities authorized by the Tool Token. | An established workflow makes zero reasoning-model calls. Each inference step excludes unrelated context and unauthorized tools. Missing required evidence prevents progression. |
| 6. Complete bounded execution and governance | Run the [governed task loop](workstreams/ws06-governed-task-loop-and-ppa.md#governed-task-loop): the model proposes one step at a time, and Lumina checks authorization, schema, and contract rules before executing it. Results persist in a task workspace outside the model. Keep transactional state in the owning system of record and SOPs/playbooks in institutional memory; never store raw chat there. | Resume an interrupted task after a restart or model swap without re-running completed steps. Verify that unauthorized reads, actions, and transitions are denied, that completion is checked deterministically, and that trace integrity holds independently of model assertions. |
| 7. Validate across domains | Run the [release gate](#lumina-biz-release-gate) scenarios through the same core. Prefer local execution where practical and authorize any external inference. | Each scenario passes without domain-specific core edits. Record commands, outcomes, performance baselines, and time to first working integration before approving the Lumina Biz handoff. |

---

## Infrastructure adoption review

Use maintained, specialized infrastructure where it removes duplicated
mechanics without moving Lumina's operational rules into a dependency. This is
a staged evaluation, not a commitment to add every technology. Keep the
default deployment suitable for a business-owned workstation; add services
only when a demonstrated requirement justifies their operational cost.

| Responsibility | Existing or standard option | Direction and adoption trigger |
|---|---|---|
| Repository-managed document revisions | Git | Adopted: Git replaces `docs/MANIFEST.yaml` and its hash regeneration as the revision source ([WS4](workstreams/ws04-knowledge-revisions-and-retrieval.md#manifestyaml-replacement)). Execution and audit-chain evidence stay in the System Log, separate from source revision tracking. |
| External capability interface | MCP | Prefer MCP for tools and supporting information scoped by business category. Packs retain contracts and operational rules, and reference capabilities rather than duplicating tool implementations. Prove backend substitution without core changes. |
| Structural validation | JSON Schema (`jsonschema`); Pydantic for API models | JSON Schema is the contract format for configuration and records, validated with the maintained `jsonschema` library instead of hand-written checks. Pack and module configuration moves from YAML to schema-validated JSON ([WS8](workstreams/ws08-configuration-contracts.md)). Pydantic stays for API request and response models. Lumina owns domain validity and progression rules. |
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
| Inference serving | Deployment-selected runtime (for example vLLM, llama.cpp, Ollama) or provider | Keep runtime selection outside the core: runtimes are service packages and endpoints are connections ([inference resources](#inference-resources)). Lumina owns profile bindings and invocation policy, not a mandatory inference server. |

---

## Deferred work

These Framework items are recorded so they are not lost. Each starts only
after the first task-loop milestone works. Business and application items are
listed under [out of Framework scope](#out-of-framework-scope) instead.

| Item | Direction |
|---|---|
| Manifest-driven MCP generation (WS10) | One generic, data-driven MCP server runtime with backend adapters, such as Frappe/ERPNext REST. Introspect backend metadata, compile it to JSON Schema tool manifests that default to read-only or draft-only, verify them in the sandbox, and register them through the connector router. Generate reviewable manifests, not per-backend server code. |
| Vector storage adapters (WS4) | Keep scoped `.npz` plus `metadata.json` storage behind a clean interface. Evaluate `sqlite-vec` or LanceDB only when measurements show a scope has outgrown it. |
| Architecture vocabulary | Standardize architecture docs on design by contract, control plane and data plane, bounded contexts, and observation space (PPA) and action space (MCP). |
| Enterprise fleet and lifecycle | Multi-installation spokes, staged rollout, drift detection, and rollback. See [WS13 deferred work](workstreams/ws13-enterprise-hierarchy-and-provisioning.md#enterprise-deferred-work). |
| Service lifecycle runner | The isolated runner that executes a service package's installer, and its upgrade, backup, or uninstall steps where the installer declares them, plus publisher signing, package catalogs from official, community, and private Git sources, and host discovery for the [compatibility assessment](#inference-resources). Starts after WS13 and WS14. See the [package model](#package-model). |
| Inference gateway | An optional Lumina-managed inference endpoint that consumers call instead of coupling to an engine: internal workflows first, then external applications such as business software and internal tools. Exposure is configurable: internal only, private network, authenticated external access, or a mix. A deployment with only internal workflows needs no external-facing gateway. Each consumer has its own credential, quotas, and audit trail, and inference access grants no data, tool, or administrative access. Starts after WS5 bindings and WS13. |

---

## Open decisions

| Decision | Workstream |
|---|---|
| Which spokes, if any, must be separate installations from the start. | [WS13](workstreams/ws13-enterprise-hierarchy-and-provisioning.md#open-decisions) |
| Whether business units nest without limit or to a fixed depth. | [WS13](workstreams/ws13-enterprise-hierarchy-and-provisioning.md#open-decisions) |
| Whether the bounded black-box snapshot remains once OpenTelemetry covers diagnostics. | — |
| Which App Packs each hierarchy node is entitled to, and how entitlements pass down. Like hosting-panel packages, a parent grants a set of App Packs (and limits) that a child can use or narrow but never widen; for example, an enterprise allows a POS pack and a maple-production pack, and the c-store unit sees only the POS pack. | [WS13](workstreams/ws13-enterprise-hierarchy-and-provisioning.md#open-decisions), [WS11](workstreams/ws11-app-pack-packaging.md#open-decisions) |
| Whether Lumina Biz stays a separate application now that App Packs are the extension mechanism. Options: a repository of business App Packs and deployment templates, separate repositories per pack family, or a product name for a curated bundle of packs. | [Release gate](#lumina-biz-release-gate) |

Decided:

- The Framework stops at the platform runtime, provisioning, and system
  administration ([scope](#scope)).
- The App Pack namespace directory is `ai.example/`
  ([WS11](workstreams/ws11-app-pack-packaging.md#app-pack-layout)).
- Lumina Guild is the primary cross-domain reference scenario
  ([release gate](#lumina-biz-release-gate)).
- Git replaces `docs/MANIFEST.yaml` as the revision source
  ([WS4](workstreams/ws04-knowledge-revisions-and-retrieval.md#manifestyaml-replacement)).
- YAML stays an accepted upload type, ingested as plain text and never parsed
  as configuration
  ([WS8](workstreams/ws08-configuration-contracts.md#yaml-removal-inventory)).
- Default retention: task workspaces 30 days after the task ends; episodic
  records 1 year
  ([WS6](workstreams/ws06-governed-task-loop-and-ppa.md#retention)).
- Role model: Framework-owned administrative roles granted at hierarchy nodes,
  operational roles declared by App Packs, IT and operations authority kept
  separate, and one installation can host one or several enterprises
  ([WS13](workstreams/ws13-enterprise-hierarchy-and-provisioning.md#role-model)).
- The fixed tier ladder in `standards/framework-tier-defaults.yaml` is not
  converted; WS13 deletes it when roles granted at hierarchy nodes replace it
  ([WS13](workstreams/ws13-enterprise-hierarchy-and-provisioning.md#role-model)).
- The SLM admin-command parser and its validation stop reading
  `admin-operations.yaml` in WS8; no deployment runs an SLM, the file is not
  converted, and WS14's catalog replaces it
  ([WS8](workstreams/ws08-configuration-contracts.md#yaml-removal-inventory)).
- Package model: one package contract with kinds `system`, `template`,
  `app`, `integration`, and `service`; pack-declared, versioned capability
  contracts; connections shared down the subtree only explicitly (off by
  default); community sources allowed after verification, with signed
  service packages; and installation of self-hosted software that Lumina
  authorizes and initiates, the installer performs in an isolated runner,
  and the users configure afterwards, deferred until after WS13 and WS14
  ([package model](#package-model)).
- Harness and inference: the configured environment is the AI harness, with
  no separate AI configuration; AI is optional; inference runtimes, model
  artifacts, deployments, and endpoints map onto the package model and
  resolve through inference-profile bindings; routing is deterministic first,
  with MiniLM as a conditional fallback and retrieval decoupled from routing
  and run on demand; spaCy leaves the Framework core (packs may still use
  it); and no generative pre-processing returns
  ([inference resources](#inference-resources)).
- Documentation: this roadmap is the only place for intended architecture
  and decisions; other documents link to it rather than restate it. Docs are
  organized by audience (overview, admin, developers, reference, history) and
  moved as each is next touched. Historical material lives in `docs/history/`
  and never guides development. The D.S.A. label is retired. The CHANGELOG is
  reset to a single restoration section, and API and operation references
  are generated. A workstream is complete only when the documents it owns
  are reconciled. Drift checks run against a baseline of existing
  violations that only shrinks, and a documentation inventory is generated
  on demand from frontmatter, never committed
  ([WS15](workstreams/ws15-documentation-reconciliation.md#decisions)).
