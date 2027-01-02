---
title: "WS15. Documentation reconciliation"
version: 0.1.0
last_updated: 2027-01-02
---

# WS15. Documentation reconciliation

Roadmap part: [Scope](../README.md#scope). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Planned. The audit below is complete; no document has been changed or removed yet. |
| Phases | 1–7 (front door and removals now; rewrites land with their workstreams) |
| Depends on | WS0 |
| First deliverable | Authority scaffolding: the `status` and `owner` frontmatter rule, `docs/history/`, the documentation drift check with its baseline, and the on-demand documentation inventory. |
| Done when | The [drift baseline](#drift-checks-and-baseline) is empty: no broken links, every document declares `status` and `owner`, and retired terms appear only in `docs/history/`; the front door (README, CONTRIBUTING, GOVERNANCE, SECURITY, CHANGELOG, issue templates) describes the current Framework; every Rewrite and Consolidate below has closed with its workstream. |

Much of the documentation predates the current architecture: it was written
while Lumina was a learning project, before the Framework scope, package
model, harness composition and resolution order were decided. This
workstream reconciles every project-maintained document with the roadmap as
amended by #113–#118. It replaces the Documentation section of the
[restoration scope audit](../restoration-scope-audit.md); the audit's slice
table still applies.

The inventory was taken on the `docs/harness-and-inference` branch (#117,
which includes #113–#116) plus the #118 governance files.

## Findings


| Finding | Evidence |
|---|---|
| 182 tracked md/txt files; about 110 are active guidance, 37 are roadmap slices, 15 are workstreams. | `git ls-files` inventory |
| **135 broken links in 38 files.** Most point at `specs/*.md` and `standards/*-v1.md`, which no longer exist. Thirteen docs in `docs/5-standards` and `docs/7-concepts` describe themselves as "renderings" of those missing files. | repo-wide link check |
| The root README describes the retired architecture: "neuro-symbolic", D.S.A. orchestrator, SLM pre-interpreter and task-weight classifier in the PPA diagram, SLM command translator, three command tiers, `model-packs`, an algebra chat example, a `lumina-os/` tree, a broken `specs/` link, and "Last updated 2026-04-16". Its screenshots show the retired `TURN` stage. | `README.md` |
| The docs index quick start points readers at D.S.A., the fixed-tier RBAC spec, the YAML converter, and missing schemas. | `docs/README.md` |
| **Some "docs" are runtime inputs.** `docs/5-standards/global-system-prompt.md` is loaded by `runtime_loader.py` and `persona_builder.py`; pack `turn-interpretation-spec-v1.md`, `command-interpreter-spec-v1.md` and `domain-persona-v1.md` are declared in `pack.json`, `runtime-config.json`, `domain-physics.json` and asserted by tests. They can only be removed or moved together with code (WS6, WS12, WS14). | `src/lumina/core/runtime_loader.py:113`, `model-packs/system/cfg/runtime-config.json:4-9`, `tests/test_domain_pack_structure.py:27` |
| **Nine overlapping sources of truth** (see [duplicated sources of truth](#duplicated-sources-of-truth)). The worst are roles and authority (seven documents) and the request pipeline (six). | [Duplicated sources of truth](#duplicated-sources-of-truth) |
| No documentation exists yet for decisions made in #116–#117 (package kinds, capability contracts, node-owned connections, harness composition, inference resources, resolution order). They live only in the roadmap. That is correct until they are built; see the authority rules. | roadmap |
| The existing restoration audit already classifies every `docs/` file except the workstreams, using Keep, Update, Rewrite and Retire. It predates #116–#117 and has no Consolidate or Archive verdicts. This plan supersedes its Documentation section rather than adding a second table. | `restoration-scope-audit.md:418` |
| Issue templates are unmodified GitHub defaults (asking for iOS and smartphone details). | `.github/ISSUE_TEMPLATE/` |
| `CHANGELOG.md` headlines the signal decomposition and affect monitoring phases, both removed, and points at a specification track (`standards/lumina-core-v1.md`) that no longer exists. | `CHANGELOG.md:1-14` |

---

## Status categories

Each document gets one status. This separates historical research from
current implementation, intended architecture and deferred work.

| Status | Meaning | May guide development? |
|---|---|---|
| `current` | Describes what the code does now, and that behavior is not being retired. | Yes |
| `intended` | Describes the target architecture. Only the roadmap and workstreams hold this status. | Yes (canonical) |
| `transitional` | Describes code that exists but is scheduled to be replaced; it carries a banner linking the roadmap section that replaces it. | Only to understand existing code |
| `deferred` | Accepted direction that is explicitly not scheduled. Lives in roadmap deferred sections. | No, until scheduled |
| `historical` | Research or retired design kept for its reasoning. Lives under `docs/history/` with a banner. | Never |

---

## Classification

Verdicts: **Keep** (accurate), **Update** (targeted edits), **Rewrite**
(describes a retiring design; rewrite when its workstream lands),
**Consolidate** (merge into the named canonical doc, leave nothing
behind), **Archive** (move to `docs/history/` with a banner; it records
reasoning worth keeping), **Remove** (no lasting value; Git history and
the `archive/learning-verticals-2026-12` tag preserve it).

"When" is **Now** (a doc-only PR, no code coupling), or the owning
workstream (change it in the same PR as the code, because it describes
current behavior until then).

### Root, GitHub and repository files

| Document | Verdict | Status | Owner | When | Justification |
|---|---|---|---|---|---|
| `README.md` | Rewrite | current | WS15 | Now | Retired architecture throughout (see [findings](#findings)). See the [README outline](#root-readme-outline). |
| `CONTRIBUTING.md` | Rewrite | current | WS15 | Now | Model-pack and domain-pack workflow, mandatory trace proof, wrong script path (`reference-implementations\` instead of `scripts\`). It should point at the PR template and review guide instead of restating them. |
| `GOVERNANCE.md` | Rewrite (split) | current | WS15 / WS13 | Now | It mixes project governance with the product's authority model. Keep project governance: maintainers, how decisions are recorded in the roadmap, review. Drop the "fractal authority" product model; WS13 owns authority and roles. |
| `SECURITY.md` | Update | current | WS3 | Now | Good structure, stale vocabulary: D.S.A. orchestrator, domain pack, `orchestrator-system-prompt-v1.md`. The threat model should add lease bypass, capability escalation, inference-grant escalation and connection administration. |
| `CODE_OF_CONDUCT.md` | Keep | current | — | — | Project-neutral. |
| `CHANGELOG.md` | Rewrite (reset) | current | WS15 | Now | Reset to a single "Unreleased — Framework restoration" section. The signal-era entries describe removed features and a missing specification track; Git history keeps them. |
| `.github/copilot-instructions.md` | Update | current | WS15 | PR 2 | Rewritten in #118. Once the [inventory](#documentation-inventory) exists, tell agents to query it before loading whole documents. |
| `.github/pull_request_template.md` | Keep | current | WS0 | — | Rewritten in #118. |
| `.github/instructions/architecture-review.instructions.md` | Update | current | WS15 | Now | Added in #118. Add the rule that `docs/history/` never justifies a design. |
| `.github/ISSUE_TEMPLATE/bug_report.md` | Rewrite | current | WS15 | Now | Generic defaults. Ask for the affected component, steps, System Log excerpt and workstream. |
| `.github/ISSUE_TEMPLATE/feature_request.md` | Rewrite | current | WS15 | Now | Ask for the roadmap section or workstream and whether it belongs in the Framework or a package (the WHM/cPanel test). Add an "architecture decision" template for open decisions. |
| `examples/README.md` | Consolidate | current | WS5 | Now | Accurate but duplicates `docs/6-examples`. Keep one examples location. |
| `src/web/README.md` | Update | current | WS9 | Now | "Project Lumina" naming; otherwise practical setup. |
| `data/staging/README.md` | Update | transitional | WS14 | WS14 | In-memory staging is replaced by the operation catalog. |
| `tests/artifacts/full-suite-*.txt` | Remove | historical | WS7 | Now | Stale test run captures; CI is the record. |
| `screenshots/*` | Remove (from README) | historical | WS9 | Now | They show the retired pipeline. Add new ones after WS9. |

### Packs

| Document | Verdict | Status | Owner | When | Justification |
|---|---|---|---|---|---|
| `model-packs/README.md` | Rewrite | transitional | WS11 | WS11 | Model-pack authoring guide. It becomes the package authoring guide when paths change. Until then add a banner linking the [package model](../README.md#package-model). |
| `model-packs/system/README.md` | Update | current | WS13 | Now | "System Domain Pack — Project Lumina"; role-based default routing goes with WS13. |
| `model-packs/template/README.md` | Rewrite | transitional | WS8, WS11 | Now (YAML step) / WS11 | Step 3 still tells authors to edit `domain-physics.yaml`, which contradicts WS8. Fix that now, then rewrite it as the package template in WS11. |
| `model-packs/template/CHANGELOG.md` | Keep | current | WS11 | — | Pack-owned. |
| `model-packs/system/docs/**` (6 files) | Update | current | WS11 | WS11 | Pack docs mirror the man-page layout; they move with the pack restructuring. |
| `model-packs/system/domain-lib/README.md` | Update | current | WS11 | WS11 | — |
| `*/domain-lib/reference/turn-interpretation-spec-v1.md` (2) | Remove | transitional | WS12 | WS12 (with code) | Runtime prompt for the retired turn interpreter. Loaded by config and asserted by tests. |
| `system/domain-lib/reference/command-interpreter-spec-v1.md` | Remove | transitional | WS14 | WS14 (with code) | Runtime prompt for the SLM admin parser, replaced by the typed operation catalog. |
| `*/prompts/domain-persona-v1.md` (2) | Rewrite | transitional | WS6 | WS6 (with code) | Assistant guidance for the governed task loop. |

### Documentation sections 1–8

Changes from the existing audit verdicts are marked **Δ**. Every other row keeps its audit verdict, now with a status and timing.

**1-commands**

| Document | Verdict | Status | Owner | When | Justification |
|---|---|---|---|---|---|
| `README.md` | Update | current | WS14 | WS14 | Index. |
| `daemon-tasks.md` | Update | transitional | WS6 | WS6 | Jobs run as governed tasks. |
| `installation-and-packaging.md` | Rewrite | transitional | WS11, WS12 | Now (banner) / WS11 | 20 SLM references. It becomes the administrator install guide. |
| `integrity-check.md` | Remove | historical | WS4 | Now | Git replaced MANIFEST (#112). |
| `manifest-regenerate.md` | Remove | historical | WS4 | Now | Same. |
| `list-commands.md`, `list-domains.md`, `list-modules.md` | Rewrite | transitional | WS14 | WS14 | Become catalog discovery operations. |
| `ppa-orchestrator-demo.md` | Keep | current | WS6 | — | — |
| `system-log-validator.md` | Keep | current | WS5 | — | — |
| `verify-repo-integrity.md` | Keep | current | WS4 | — | — |
| `yaml-to-json-converter.md` | Remove | transitional | WS8 | WS8 (with converter) | — |

**2-syscalls**

| Document | Verdict | Status | Owner | When | Justification |
|---|---|---|---|---|---|
| `README.md` | Update | current | WS6 | WS6 | Index. |
| `api-routes-reference.md` | Rewrite **Δ** (generate) | transitional | WS6, WS14 | WS14 | A hand-maintained route list drifts. Generate it from the OpenAPI schema and the operation catalog. |
| `lumina-api-server.md` | Rewrite | transitional | WS6, WS14 | WS6 | Chat turn pipeline. |

**3-functions and 4-formats**

| Document | Verdict | Status | Owner | When | Justification |
|---|---|---|---|---|---|
| `3-functions/README.md` | Keep | current | — | Now (links) | Two broken links. |
| `3-functions/auth.md` | Keep | current | WS3 | — | — |
| `3-functions/domain-state-lib.md` | Update | current | WS1 | Now | 15 learning-vertical examples. |
| `3-functions/permissions.md` | Update | transitional | WS13 | WS13 | Capability scope. |
| `3-functions/persistence-adapter.md` | Keep | current | WS6 | — | — |
| `4-formats/README.md` | Update **Δ** | current | WS8 | Now | Six broken links to moved schemas. |
| `4-formats/artifact-manifest-format.md` | Remove | historical | WS4 | Now | Git replaced MANIFEST. |
| `4-formats/entity-profile-format.md` | Keep **Δ** | current | WS8 | — | Updated in #106. |
| `4-formats/tool-adapter-versioning.md` | Update | current | WS8 | WS8 | Tool adapters are JSON. |

**5-standards**

| Document | Verdict | Status | Owner | When | Justification |
|---|---|---|---|---|---|
| `README.md` | Rewrite **Δ** | current | WS0 | Now | 12 broken links. The index renders a `specs/` and `standards/*.md` set that no longer exists. |
| `adapter-naming-convention.md` | Update | current | WS12 | WS12 | Drop interpreter adapter names. |
| `document-versioning-policy.md` | Update | current | WS0 | Now | YAML examples; add the `status` and `owner` frontmatter from the [authority rules](#authority-and-ownership-rules). |
| `domain-library-lifecycle.md` | Update | current | WS11 | WS11 | Four broken links. |
| `global-system-prompt.md` | Rewrite **Δ** (move) | transitional | WS6 | WS6 (with code) | A runtime prompt stored in `docs/`; the loader reads it. It moves into the System pack when WS6 rewrites it. |
| `lumina-core.md` | Consolidate **Δ** | current | WS0 | Now | Nine broken links; it renders the missing `standards/lumina-core-v1.md`. Its conformance rules fold into the framework boundary and the package schema. |
| `manifest-regen-policy.md` | Remove | historical | WS4 | Now | Git replaced MANIFEST. |
| `orchestrator-system-prompt.md` | Rewrite **Δ** | transitional | WS6 | WS6 | The "D.S.A. orchestrator" prompt. Nothing loads it by path; check before removal. |
| `rbac-spec.md` | Consolidate **Δ** into WS13 | transitional | WS13 | Now (banner) / WS13 | Fixed tiers. It is one of seven role documents (see [duplicated sources of truth](#duplicated-sources-of-truth)). |
| `system-log.md` | Update **Δ** | current | WS5 | Now | 11 broken links to `standards/system-log-v1.md` and ledger schemas. |

**6-examples**

| Document | Verdict | Status | Owner | When | Justification |
|---|---|---|---|---|---|
| `README.md` | Consolidate **Δ** with `examples/README.md` | current | WS5 | Now | Two examples locations. |

**7-concepts**

| Document | Verdict | Status | Owner | When | Justification |
|---|---|---|---|---|---|
| `README.md` | Rewrite **Δ** | current | WS0 | Now | The current index teaches D.S.A., turn data and SLM concepts first. |
| `ai-governance-principles.md` | Consolidate **Δ** | current | WS0 | Now | Into a single architecture principles page (see [duplicated sources of truth](#duplicated-sources-of-truth)). |
| `principles.md` | Consolidate **Δ** | current | WS0 | Now | Same. |
| `framework-boundary.md` | Keep (canonical) **Δ**: Update | current | WS1 | Now | The roadmap already calls it the authoritative boundary contract. It stays canonical; CONTRIBUTING, model-packs/README and the README link to it instead of restating it. |
| `lumina-framework-ontology.md` | Consolidate **Δ** into roadmap Terminology | current | WS0 | Now | A second vocabulary (model pack ×22). One glossary. |
| `dsa-framework.md` | Archive **Δ** | historical | WS0 | Now | The D.S.A. label is retired. Its parts map to package contracts and physics (Domain), systems of record and profiles (State), and the authenticated principal (Actor). |
| `dsa-actor-model.md` | Archive **Δ** | historical | WS0 | Now | Same. |
| `hmvc-heritage.md` | Keep | current | WS2 | — | Records the HMVC design lineage named in the architectural clarification. |
| `api-server-architecture.md` | Rewrite | transitional | WS6 | WS6 | Chat turn path. |
| `authoring-a-domain-pack.md` | Consolidate **Δ** | transitional | WS11 | WS11 | One package authoring guide, together with `domain-pack-anatomy`, `scoped-pack-layout` and `model-packs/README`. |
| `domain-pack-anatomy.md` | Consolidate **Δ** | transitional | WS11 | WS11 | Same. |
| `scoped-pack-layout.md` | Consolidate **Δ** | transitional | WS11 | WS11 | Same. |
| `group-libraries-and-tools.md` | Rewrite | transitional | WS11, WS5 | WS11 | Groups move to packages and MCP servers. |
| `domain-adapter-pattern.md` | Rewrite | transitional | WS11, WS12 | WS12 | Pre-interpreter adapters. |
| `domain-profile-spec.md` | Update | current | WS1 | Now | 21 vertical examples; four broken links. |
| `domain-evidence-extension.md` | Update | current | WS1 | Now | Vertical examples; seven broken links. |
| `domain-role-hierarchy.md` | Consolidate **Δ** into WS13 | transitional | WS13 | WS13 | Roles (see [duplicated sources of truth](#duplicated-sources-of-truth)). |
| `parallel-authority-tracks.md` | Consolidate **Δ** into WS13 | transitional | WS13 | WS13 | Roles (see [duplicated sources of truth](#duplicated-sources-of-truth)). |
| `baseline-before-escalation.md` | Update | current | WS1 | Now | Vertical examples. |
| `cross-domain-synthesis.md` | Update | current | WS1, WS7 | Now | Vertical examples. |
| `business-system-capability-taxonomy.md` | Update **Δ** | current | WS5 | WS5 | #116 replaced "business system connector" with integration packages and capability contracts. |
| `command-execution-pipeline.md` | Remove | historical | WS14 | Now | Superseded by the operation catalog section. |
| `compressed-state-pattern.md` | Rewrite | transitional | WS6, WS12 | WS6 | Built around SLM compression. |
| `context-is-not-conversation.md` | Update | current | WS12 | Now | The direction is right; drop turn-interpreter references. |
| `edge-vectorization.md` | Update | current | WS4, WS12 | WS4 | Align with conditional MiniLM (WS2 resolution order). |
| `escalation-auto-freeze.md` | Keep | current | WS6 | — | — |
| `execution-route-compilation.md` | Keep | current | WS4 | — | — |
| `file-generation-staging.md` | Keep | current | WS14 | — | — |
| `graceful-degradation.md` | Rewrite | transitional | WS14, WS2 | WS14 | Clarification step of the resolution order. |
| `identity-and-scoped-memory.md` | Keep | current | WS5 | — | — |
| `ingestion-pipeline.md` | Rewrite | transitional | WS12, WS4 | WS4 | SLM interpretation stage. |
| `inspection-middleware.md` | Update | transitional | WS12 | WS12 | Drop the NLP stage; spaCy leaves the core. |
| `institutional-vector-memory.md` | Keep | current | WS5 | — | Check it states the never-chat rule. |
| `ledger-tier-separation.md` | Keep | current | WS5 | — | — |
| `memory-spec.md` | Update **Δ** | current | WS5 | Now | Four broken links. |
| `microservice-boundaries.md` | Rewrite | transitional | WS14 | WS14 | Command endpoints (`role_tier` ×40). |
| `multi-task-turn-interpretation.md` | Archive **Δ** | historical | WS6 | Now | Records why the governed task loop replaced turn interpretation. |
| `nlp-semantic-router.md` | Remove | historical | WS12 | Now | Superseded by the resolution order. |
| `novel-synthesis-framework.md` | Rewrite **Δ** | transitional | WS6 | WS6 | 25 SLM references; four broken links. |
| `physics-sandbox.md` | Keep | current | WS14 | — | — |
| `prompt-packet-assembly.md` | Rewrite | transitional | WS6 | WS6 | Turn-based assembly with SLM stages. |
| `rag-contracts.md` | Update **Δ** | current | WS4 | Now | Four broken links. |
| `resource-monitor-daemon.md` | Keep | current | WS11 | — | Candidate base for host discovery (#117). |
| `slm-compute-distribution.md` | Archive **Δ** | historical | WS12 | Now | SLM ×56. Records the reasoning behind the retired pre-pass. |
| `state-change-commit-policy.md` | Keep | current | WS5 | — | — |
| `system-log-micro-router.md` | Update | current | WS12 | WS12 | SLM worker examples. |
| `telemetry-and-blackbox.md` | Keep | current | WS5 | — | The snapshot decision is open. |
| `telemetry-masking.md` | Keep | current | WS5 | — | — |
| `zero-trust-architecture.md` | Update | current | WS12, WS3 | Now | Pre-interpreter references; four broken links. |

**8-admin**

| Document | Verdict | Status | Owner | When | Justification |
|---|---|---|---|---|---|
| `README.md` | Rewrite **Δ** | current | WS13 | Now | Becomes the administrator guide index. |
| `admin-command-schemas.md` | Rewrite | transitional | WS14 | WS14 | Catalog descriptor reference; generate it from the catalog. |
| `air-gapped-admin-architecture.md` | Rewrite | transitional | WS13 | WS13 | Delegated subtree administration. |
| `audit-and-rollback.md` | Update **Δ** | current | WS5 | Now | Four broken links. |
| `audit-log-spec.md` | Update | current | WS1, WS14 | WS14 | Catalog audit fields. |
| `daemon-batch-processing.md` | Update | transitional | WS6 | WS6 | Service actor and lease. |
| `domain-authority-roles.md` | Consolidate **Δ** into WS13 | transitional | WS13 | Now (banner) / WS13 | Fixed tiers. |
| `escalation-pin-unlock.md` | Update | current | WS1 | Now | Vertical examples. |
| `evaluation-harness.md` | Update | current | WS7 | WS7 | Vertical and turn-interpreter references. |
| `governance-dashboard.md` | Rewrite | transitional | WS9, WS14 | WS9 | Chat command entry points. |
| `llm-assisted-governance-adapters.md` | Remove | historical | WS12, WS14 | Now | SLM governance adapters. |
| `logic-scraping.md` | Update | current | WS1 | Now | Vertical examples. |
| `rbac-administration.md` | Consolidate **Δ** into WS13 | transitional | WS13, WS14 | WS13 | Tier administration. |
| `reports-spec.md` | Update **Δ** | current | WS5 | Now | Scope check: keep the System Log and escalation reports; progress and business reports belong to packages. |
| `secrets-and-runtime-config.md` | Update | current | WS8, WS12 | Now | SLM section; inference resources (#117). |
| `system-domain-operations.md` | Rewrite | transitional | WS14 | WS14 | Catalog entries. |

**Roadmap**

| Document | Verdict | Status | Owner | When | Justification |
|---|---|---|---|---|---|
| `roadmap/README.md` | Keep (canonical) | intended | WS0 | — | Source of truth. |
| `roadmap/workstreams/ws00`–`ws15` (16) | Keep (canonical) | intended | each WS | — | Reconciled in #113–#117; WS15 added here. |
| `roadmap/restoration-scope-audit.md` | Update | intended | WS0 | This PR | Its Documentation section is replaced by a link to this workstream. |
| `roadmap/slice-history.md` and slices (37) | Per the audit slice table | historical / current | WS0 | — | Already classified. The slices with a History verdict move under `docs/history/`. |

### Totals

Excluding the canonical roadmap, its workstreams and the slices.

| Verdict | Count |
|---|---|
| Keep | 23 |
| Update | 40 |
| Rewrite | 34 |
| Consolidate | 14 |
| Archive | 4 |
| Remove | 13 |
| Total | 128 |

About a quarter of the changes (Remove, Archive and the Now updates) need no code. Almost every Rewrite waits for its workstream.

---

## Duplicated sources of truth

| Topic | Documents today | Canonical | Action |
|---|---|---|---|
| Framework boundary | roadmap Scope, `framework-boundary(7)`, CONTRIBUTING "Architectural Boundaries", `model-packs/README`, copilot-instructions §1 | `framework-boundary(7)`, which the roadmap Scope links | The others link to it in one sentence. |
| Vocabulary | roadmap Terminology, `lumina-framework-ontology(7)`, README | roadmap Terminology | Consolidate the ontology; one glossary. |
| Principles | `principles(7)`, `ai-governance-principles(7)`, README "three properties", SECURITY philosophy, GOVERNANCE, copilot-instructions | one `architecture-principles` page derived from the roadmap Overview | Consolidate; the others link. |
| Authority and roles | GOVERNANCE (fractal), `rbac-spec(5)`, `domain-role-hierarchy(7)`, `parallel-authority-tracks(7)`, `domain-authority-roles(8)`, `rbac-administration(8)`, WS13 | WS13 (intended); an admin role guide after WS13 ships | Banner now; consolidate with WS13. |
| Request pipeline | README PPA diagram, `prompt-packet-assembly(7)`, `api-server-architecture(7)`, `lumina-api-server(2)`, `dsa-framework(7)`, roadmap Platform runtime, WS2 resolution order, WS6 | roadmap Platform runtime plus WS2 and WS6 | README shows a five-step summary and links. |
| Commands and operations | README slash commands, `command-execution-pipeline(7)`, `admin-command-schemas(8)`, `system-domain-operations(8)`, `microservice-boundaries(7)`, `1-commands/list-*`, WS14 | WS14, then a generated catalog reference | Remove the superseded doc; generate the reference. |
| Pack authoring | `model-packs/README`, `template/README`, `authoring-a-domain-pack(7)`, `domain-pack-anatomy(7)`, `scoped-pack-layout(7)`, roadmap package model, WS11 | roadmap package model (intended); one package authoring guide after WS11 | Consolidate in WS11. |
| Examples | `examples/README`, `docs/6-examples/README` | one location | Consolidate. |
| Standards renderings | 13 docs rendering missing `specs/` and `standards/*-v1.md` | the JSON schemas in `standards/` | Docs describe and link schemas; they never restate fields. |

---

## Authority and ownership rules

1. **The roadmap is the only place for intended architecture and
   decisions.** Decided and open decisions live in the roadmap README.
   Workstreams own detail. No other document records a design decision.
2. **Schemas are canonical for formats.** `standards/*.json` defines
   shapes; docs explain and link, never copy field lists.
3. **Code is canonical for current behavior.** API routes and the operation
   catalog reference are generated, not hand-written.
4. **Link, don't restate.** A term is defined once (roadmap Terminology).
   Other docs use it and link it.
5. **Every document declares `status` and `owner`** in frontmatter, next
   to `version` and `last_updated`. The owner is a workstream. A PR that
   changes the owner's behavior updates the owner's docs (the #118 PR
   template already asks).
6. **Current-behavior docs change with code.** Until a workstream lands,
   its transitional docs carry a banner: "Transitional: describes existing
   code scheduled for replacement. Intended design: <roadmap link>."
   Intended designs are not written into guides before they are built.
7. **History never guides.** `docs/history/` carries a banner. The review
   guide and Copilot instructions say historical docs never justify a
   design.
8. **Drift is checked automatically**, against a baseline that only
   shrinks. See [drift checks and baseline](#drift-checks-and-baseline).
9. **A workstream is not complete until its documentation is reconciled.**
   Its "done when" evidence includes:
   - every document it owns has left `transitional` status (rewritten,
     consolidated, archived, or removed as classified here) and lost its
     banner;
   - no drift-baseline entries remain for the documents it owns;
   - the inventory query for the workstream
     (`--owner WSn --status transitional`) returns nothing.

### Drift checks and baseline

One test in `tests/` runs three checks over every project-maintained
document:

- relative links and anchors resolve;
- frontmatter declares `version`, `last_updated`, `status`, and `owner`;
- retired terms do not appear outside `docs/history/`: SLM pre-interpreter,
  turn interpreter, D.S.A., model pack, domain pack, role tiers,
  neuro-symbolic, MANIFEST, and YAML configuration.

Turning these on strictly would fail every unrelated PR: 135 broken links
exist today, and no document declares `status` or `owner` yet. So the test
runs against a committed baseline:

- **Baseline file.** `tests/fixtures/docs-drift-baseline.json` lists each
  existing violation as file, check, and target (the link target, missing
  field, or term). Entries are keyed without line numbers, so unrelated
  edits do not churn the baseline.
- **No new violations.** The test fails on any violation not in the
  baseline.
- **Only shrinks.** The test also fails when a baseline entry no longer
  occurs, so the PR that fixes a violation removes its entry. The baseline
  gains entries only in the PR that introduces the check; adding one later
  is a review finding that needs a stated reason.
- **Reaches zero.** Each workstream clears the entries for the documents it
  owns before it completes (rule 9). WS15 is done when the baseline is
  empty; the test then runs without one.

### Documentation inventory

Agents and contributors should be able to find the right document without
loading whole files. `scripts/docs_inventory.py` builds a machine-readable
inventory **on demand** from frontmatter and links:

| Field | Source |
|---|---|
| `path`, `title` | File path; frontmatter `title` or the first heading. |
| `version`, `last_updated`, `status`, `owner` | Frontmatter. |
| `depends_on` | Frontmatter, where a document declares it (optional). |
| `links`, `schemas` | Derived: outbound document links and `standards/*.json` references. |
| `linked_by` | Derived: reverse links, so a reader can see what depends on a document. |
| `violations` | Derived: the document's current drift-check findings. |

- It prints JSON to stdout (or `--output <path>`) and filters by
  `--status`, `--owner`, and `--path`. For example,
  `--owner WS13 --status transitional` lists what WS13 must still
  reconcile.
- The output shape is published as a JSON Schema in `standards/`, like
  other Framework records.
- **Never committed.** There is no stored inventory, no hashes, and no
  regeneration step, so it cannot go stale the way `docs/MANIFEST.yaml`
  did. Frontmatter and Git remain the record; the inventory is a view.
- The drift-check test and the inventory use the same parser, so they
  cannot disagree.

---

## Documentation structure

An audience-based hierarchy. The man-page sections (1–8) are reference
material; they hide who each page is for and mix reference with concepts
and guides.

```
README.md                     What Lumina is, philosophy, audience, status, start
CONTRIBUTING.md               How to contribute; links to PR template and review guide
GOVERNANCE.md                 Project governance only
SECURITY.md, CODE_OF_CONDUCT.md, CHANGELOG.md
docs/
  README.md                   Map by audience
  overview/                   Concepts for everyone: architecture principles,
                              framework boundary, how requests flow, glossary (links)
  roadmap/                    CANONICAL intended architecture: README, workstreams,
                              audit, reconciliation, slice history
  admin/                      Administrators: install, hierarchy and roles,
                              packages, connections, inference resources,
                              secrets and config, audit and rollback
  developers/                 Package authors: package model, capability
                              contracts, MCP servers, UI views, pack tests
  reference/                  Generated or schema-linked: API, operation catalog,
                              CLI (from 1-commands), formats, standards, System Log
  history/                    Archived research and retired designs (banner)
examples/                     The one examples location
```

- **Contributors:** CONTRIBUTING, the PR template, the review guide, and
  `docs/roadmap/`.
- **Administrators:** `docs/admin/`; today that is `8-admin` and
  `1-commands/installation`.
- **Developers:** `docs/developers/`; today that is the pack authoring docs
  and `3-functions`.
- **Users:** there is no end-user content yet. The UI needs its own help,
  owned by WS9 and the App Packs.

Files move only when they are next touched (Update or Rewrite), so the
restructure does not become one bulk PR. Moves are direct, with no redirect
stubs, in line with the never-live rule.

---

## Root README outline

1. **Lumina Framework**, in one sentence: a domain-independent, governed
   operational framework; organizations compose their hierarchy, software,
   packages, capabilities and policies, and that configured environment is
   also a governed AI harness when AI is enabled.
2. **Status (honest):** pre-release, under restoration, never deployed.
   What works today; what is being rebuilt (link to the roadmap). Lumina Biz
   waits on the restoration.
3. **Why:** configuration is the harness; AI is optional; the model is never
   the authority; integrate, don't replace.
4. **How it works:** the WHM/cPanel analogy (control plane versus packages),
   the five package kinds, and the five-step request pipeline, each linking to
   the roadmap.
5. **Who it is for:** administrators, package developers, contributors.
6. **Practical applications:** a c-store division running PDI and 7shifts, a
   maple production unit, a software team, a personal workspace, each
   composed from packages. Lumina Biz is the first consumer. The earlier
   learning verticals are history.
7. **Quick start:** install, run without AI, optionally enable inference.
   Use a neutral example instead of the algebra chat.
8. **Repository layout:** correct paths; no `specs/`; no `lumina-os/`.
9. **Documentation map** by audience, plus links to contributing and
   security.
10. **License and disclaimer:** keep the disclaimer; replace "Domain
    Authority" with administrators at each hierarchy node.

Drop: the TCP/IP tagline, "neuro-symbolic", the D.S.A. section, the PPA
ASCII stack, slash-command tiers, the SLM command translator and the
screenshots.

---

## Sequencing

| # | PR | Depends on | Code? |
|---|---|---|---|
| 1 | This workstream and its roadmap entry; the audit's Documentation section becomes a link here. | #117 | No |
| 2 | Authority scaffolding: `status` and `owner` frontmatter rule in the versioning policy, `docs/history/` with banner, the drift-check test and its baseline, the inventory script and its output schema, the Copilot instructions pointer, the docs map. | 1 | Script and test |
| 3 | Front door: README rewrite, CONTRIBUTING, GOVERNANCE split, SECURITY, issue templates, CHANGELOG. | 1 | No |
| 4 | Remove and archive: the 13 Remove docs without code coupling and the 4 Archive docs; transitional banners on Rewrite docs. | 2 | No |
| 5 | Broken links and standards renderings: `5-standards` index and `lumina-core`, system-log, formats, concepts. | 2 | No |
| 6 | Consolidate principles, ontology and examples. | 2 | No |
| 7+ | Each remaining Rewrite and Consolidate lands with its workstream (WS6, WS11, WS12, WS13, WS14), including the runtime-coupled prompts. | workstreams | Yes |

---

## Decisions

| # | Decision | Outcome |
|---|---|---|
| D1 | Documentation structure | Audience-based (overview, admin, developers, reference, history), moved incrementally as each file is next touched. |
| D2 | Historical material | `docs/history/`, with a banner, for documents whose reasoning is worth keeping; everything else relies on Git history and the archive tag. |
| D3 | The D.S.A. label | Retired. Domain, State and Actor map to package contracts and physics, systems of record, and the authenticated principal. |
| D4 | Where this plan lives | This workstream (WS15), in its own PR after #117. |
| D5 | CHANGELOG | Reset to a single restoration section; Git history keeps the earlier entries. |
| D6 | API and operation references | Generated from the OpenAPI schema and the operation catalog (WS14), not hand-written. |
| D7 | Workstream completion | A workstream is complete only when the documents it owns are reconciled and have no baseline entries (rule 9). |
| D8 | Enforcement | Baseline-aware: no new violations, the baseline only shrinks, and WS15 ends at zero. |
| D9 | Documentation inventory | Generated on demand from frontmatter and links; never committed. |
