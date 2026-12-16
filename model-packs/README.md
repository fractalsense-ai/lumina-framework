# Model-Packs — Lumina Framework

Model-packs are authored system models loaded by the Lumina Framework. They are the "mods" layer: the same engine underneath, a different modeled system on top. This directory contains only the framework packs: `system` (governance and ingress) and `template` (scaffold for new verticals). Vertical packs live in their own repositories (for example, business operations in `lumina-biz`).

---

## Framework Packs

These packs are required framework infrastructure. The boundary is defined in
[`docs/7-concepts/framework-boundary.md`](../docs/7-concepts/framework-boundary.md)
and enforced by `tests/test_framework_boundary.py`.

| Pack | Directory | Role |
|------|-----------|------|
| System Model Pack | `model-packs/system/` | Sole governance, authority, and ingress layer — all requests route through it |
| Template Model Pack | `model-packs/template/` | Canonical scaffold for authoring a new vertical pack |

### Retired reference packs

The education, agriculture, assistant, coding-agent, and business-ops packs
were R&D reference domains. They were removed from the framework during the
WS1 boundary restoration and are preserved at the git tag
`archive/learning-verticals-2026-12`. Business operations continues in
`lumina-biz`. Framework code must not import or reference vertical packs;
packs own their own tests.

---

Each model-pack owns its own:
- principles
- rules and invariants
- state model and domain-lib estimators
- domain physics and standing-order vocabulary

Root documentation defines universal engine behavior only.

---

## What Is a Model-Pack?

A model-pack is the authored bundle for a modeled system. It supplies the **D (Domain)** pillar of the D.S.A. Framework while also carrying the pack-owned state conventions, adapters, prompts, docs, and optional UI. It defines:

- **Invariants** — conditions that must always hold (critical or warning severity)
- **Standing Orders** — bounded automated responses the orchestrator may take
- **Escalation Triggers** — when to pass control to the Meta Authority
- **Artifacts** — milestones that can be earned in this domain
- **Subsystem Configuration** — domain-specific domain-lib parameters and drift thresholds

In the object-oriented framing, the Lumina system contract is the class,
each loaded model-pack is an object instance of that contract, and modules
are the methods or workflows that object exposes. The router selects the
right object and method; deterministic code handles dispatch and guards;
neural execution happens inside the selected module context.

See [`../docs/7-concepts/lumina-framework-ontology.md`](../docs/7-concepts/lumina-framework-ontology.md) for the engine/model-pack/module vocabulary and [`../docs/7-concepts/domain-profile-spec.md`](../docs/7-concepts/domain-profile-spec.md) for the full authoring specification.

---

## Directory Structure

```
model-packs/
├── README.md                   ← this file
├── system/
│   ├── pack.json
│   ├── cfg/
│   │   ├── runtime-config.json  ← defaults, tool policies, deterministic templates
│   │   ├── domain-registry.json ← registered packs (system-only by default)
│   │   ├── system-physics.yaml  (source — human-authored)
│   │   └── system-physics.json  (derived — machine-authoritative)
│   ├── controllers/            ← runtime adapter, NLP pre-interpreter, tool adapters
│   ├── domain-lib/
│   │   ├── reference/          ← interpretation schemas and command specs
│   │   └── sensors/            ← hardware sensor probe modules
│   ├── prompts/
│   │   └── domain-persona-v1.md
│   └── modules/
│       └── system-core/
│           └── domain-physics.json
└── template/
    ├── pack.json
    ├── cfg/                    ← runtime-config, ui-config, domain-profile-extension
    ├── controllers/            ← runtime adapter + NLP pre-interpreter scaffolds
    ├── domain-lib/reference/   ← turn-interpretation spec scaffold
    ├── domain-physics.json     ← pack navigation vocabulary
    ├── profiles/entity.yaml    ← transitional profile template; WS8 moves profiles to JSON
    ├── prompts/domain-persona-v1.md
    └── modules/
        └── example-module/     ← worked example module
            ├── domain-physics.json  (module contract and glossary)
            ├── module-config.json  (schema-validated module settings)
            └── tool-adapters/
                └── example-tool-adapter-v1.yaml
```

### Three-layer distinction

Model-packs use three distinct component types. They are different in how the core engine interacts with them:

| Layer | Location | Called by | Purpose |
|---|---|---|---|
| **Tool adapters** | `modules/<module>/tool-adapters/` | Core engine (via `tool_call_policies`) | Active verifiers — deterministically check LLM proposals on specific actions |
| **Domain library** | `domain-lib/` specs + `controllers/` implementations | Runtime adapter (`runtime_adapters.py`) | Passive state estimators (e.g. progress, drift, fatigue) — never called directly by the engine |
| **Runtime adapter** | `controllers/runtime_adapters.py` | Core engine (`interpret_turn_input`) | Pack-owned deterministic processing and interpretation hooks |

See [`docs/7-concepts/domain-adapter-pattern.md`](../docs/7-concepts/domain-adapter-pattern.md) for the full authoring guide including the engine contract field reference and the `problem_solved` / `problem_status` pattern.

---

## How to Author a Model-Pack

### 1. Create the directory

```bash
mkdir -p model-packs/{org}/{subject-level}
```

### 2. Configure the pack and module

Start from `template/pack.json` and `template/domain-physics.json`, then
configure the module using `template/modules/example-module/module-config.json`
and its `domain-physics.json`. Validate the pack manifest against
[`../standards/pack-manifest-schema-v1.json`](../standards/pack-manifest-schema-v1.json),
pack physics against
[`../standards/pack-physics-schema-v1.json`](../standards/pack-physics-schema-v1.json),
and module configuration against
[`../standards/module-config-schema-v1.json`](../standards/module-config-schema-v1.json).

### 3. Validate the pack layout

```bash
PYTHONPATH=src python -c "from pathlib import Path; from lumina.core.pack_layout import validate_pack_layout; validate_pack_layout(Path.cwd(), '{pack}')"
```

Runtime configuration, UI configuration and user profiles are still YAML in
existing packs; WS8 migrates those files and their consumers to schema-validated
JSON. Do not add new YAML module sidecars.

### 4. Write the entity profile template

Use `template/profiles/entity.yaml` as a base. The template defines the initial state for new entities.

### 5. Write tool adapters (if needed)

For each external tool, write a tool adapter YAML conforming to [`../standards/tool-adapter-schema-v1.json`](../standards/tool-adapter-schema-v1.json). Tool adapters are **active verifiers** called by the orchestrator on specific resolved actions. They do not compute gate signals — that is the runtime adapter's job.

### 6. Write a CHANGELOG.md

Document every version with semver, date, and changes.

### 7. Commit the hash to the System Logs

```bash
python ../reference-implementations/system-log-validator.py \
  --commit model-packs/{org}/{subject-level}/domain-physics.json \
  --actor-id <pseudonymous-id> \
  --ledger path/to/ledger.jsonl
```

Every material module policy change requires:
- semantic version update,
- YAML -> JSON regeneration,
- System Log commitment of the updated module `domain-physics.json` hash before activation.

### 8. Implement your runtime adapter

Create `controllers/runtime_adapters.py` with an `interpret_turn_input` function. This is the synthesis layer where:
- **Phase A** — an optional NLP pre-interpreter extracts deterministic signals from raw input before the LLM prompt is assembled
- **Phase B** — at the end of the function, engine contract fields (`problem_solved`, `problem_status`) are computed from domain-owned evidence

See [`docs/7-concepts/domain-adapter-pattern.md`](../docs/7-concepts/domain-adapter-pattern.md) for the step-by-step template, engine contract field catalogue, and worked examples for both single-step and multi-step task domains.

### 9. (Optional) Declare domain API routes

If your domain needs HTTP endpoints beyond the core routes (telemetry submission, dashboard
data, domain-specific queries), declare them in `cfg/runtime-config.json` under
`adapters.api_routes` and implement handlers in `controllers/api_handlers.py`:

```json
{
  "adapters": {
    "api_routes": {
      "my_custom_endpoint": {
        "path": "/api/dashboard/example/my-metric",
        "method": "GET",
        "module_path": "model-packs/example/controllers/api_handlers.py",
        "callable": "dashboard_my_metric",
        "roles": ["root", "admin"]
      }
    }
  }
}
```

Handlers receive injected dependencies (`persistence`, `user_data`, `body`) and return
plain dicts. Return `{"__status": 403, "detail": "..."}` for error responses. The core
server wraps every handler with JWT + RBAC middleware automatically.

See [`docs/7-concepts/api-server-architecture.md`](../docs/7-concepts/api-server-architecture.md) §G for the full handler contract.

---

## Model-Pack Lifecycle

```
Draft → Validated → Committed (System Log) → Active
                                         ↓
                                    New Version (Major/Minor/Patch)
                                         ↓
                                    Validated → Committed → Active
```

A model-pack must be in the `Active` state (System Log commitment present) before use in a production session.

---

## Domain-Lib vs Tool-Adapters

Each model-pack may contain two distinct component types. Understanding the distinction is essential for correct authoring.

### Domain-Lib (Passive Specifications)

The `domain-lib/` folder holds **passive reference documents** — specifications, estimation models, threshold tables, and subsystem profiles that the orchestrator and LLM *read* but never *execute*.

Domain-lib is organised into subcategories:

| Subcategory | Path | Contains |
|-------------|------|----------|
| **Reference specs** | `domain-lib/reference/` | Interpretation schemas, field extraction rules, command disambiguation specs — the "Tech Manuals" that physics files reference |
| **Sensors** | `domain-lib/sensors/` | Sensor normalisation and telemetry modules (where applicable) |
| **Root** | `domain-lib/` | Group Library Python modules, README |

Examples of reference specs:
- A turn interpretation spec defining the JSON output schema for field extraction
- A command interpreter spec defining disambiguation rules and parameter schemas
- A drift monitor specification that defines zone boundaries and thresholds

Domain-lib files have **no callable entry point** (reference specs) or are **pure-function modules** (sensors, group libraries). They are consumed by the LLM as context, by the runtime adapter as configuration lookup, or by the SLM for structured extraction. They describe *what* the domain measures, not *how* to compute it.

`prompts/` contains only persona directives (`domain-persona-v1.md`) — the CI's voice and identity. It must not contain interpretation schemas or reference material.

Optional narrative-framing content (themes, branding) is a separate layer for interaction framing. It is not the source of normative thresholds or standing-order policy.

### Tool-Adapters (Active Deterministic Tools)

The `tool-adapters/` folder holds **active tools** — deterministic functions that accept structured input and produce structured output. Each tool has a YAML adapter specification conforming to [`../standards/tool-adapter-schema-v1.json`](../standards/tool-adapter-schema-v1.json), plus a backing implementation (typically in `reference-implementations/tool-adapters.py`).

Examples:
- A parts-lookup tool that checks a part number against the supplier catalogue
- A substitution checker that plugs a value into an equation and returns pass/fail
- A unit-conversion calculator that converts between measurement systems

Tool-adapters are **called by the orchestrator** (or by the turn interpreter on behalf of the orchestrator). They provide ground-truth signals that the LLM cannot fabricate. The LLM should validate its reasoning against tool-adapter output, not the other way around.

Domain-lib runtime components consume structured tool outputs and produce machine-readable state summaries. The orchestrator then enforces module invariants, standing orders, and escalation triggers defined in module `domain-physics.json`.

Tool adapters should be explicitly linked from module `domain-physics` using `tool_adapters` IDs so tooling and governance can verify that only authorized tools are used for that module's physics.
Repository integrity checks enforce this linkage: a declared `tool_adapters` ID must resolve to a concrete adapter contract file in the module.

### When to use which

| Question | Domain-Lib | Tool-Adapter |
|----------|-----------|--------------|
| Does it have a callable function? | No | Yes |
| Does it produce deterministic output? | N/A | Yes |
| Is it a specification or reference? | Yes | No |
| Does the orchestrator invoke it? | No (reads only) | Yes |
| Does it conform to tool-adapter-schema? | No | Yes |

---

## Execution Flow Contract

The authoritative execution flow is:

1. Module `domain-physics.json` is loaded as machine-authoritative policy truth.
2. Its hash is verified against the committed System Log `CommitmentRecord`.
3. Authorized tool-adapters produce structured signals/evidence.
4. Domain-lib runtime components transform those signals into machine-readable state summaries.
5. Orchestrator evaluates module invariants and resolves standing-order/escalation outcomes.
6. System Log records are appended for accountability.

Narrative framing may shape interaction, but it does not define normative thresholds, standing-order policy, or escalation policy.

---

## Conformance

All model-packs in this directory must conform to:
- [`../standards/lumina-core-v1.md`](../standards/lumina-core-v1.md) — Section 1
- [`../standards/domain-physics-schema-v1.json`](../standards/domain-physics-schema-v1.json) — JSON Schema

Validate `cfg/runtime-config.json` against the
[runtime configuration schema](../standards/runtime-config-schema-v1.json).
For `domain-physics.yaml` source, prefer explicit nested mappings and plain
string lists: the minimal `reference-implementations/yaml-loader.py` parser
cannot reliably parse inline list mappings mixed with nested keys.

Packs that fail validation are not usable.

---

## Available Domains

| Domain | Pack | Status |
|--------|------|--------|
| System | `system/modules/system-core` | Active |
| Template | `template/modules/example-module` | Scaffold |

---

## Required Domain Layout

Each top-level domain folder should include a `README.md` that defines or links:
- Domain principles
- Domain rules/invariants authority
- Domain state model (schemas + estimators/sensors)
- Domain physics and standing-order vocabulary
