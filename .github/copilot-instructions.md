# Lumina Framework: Architecture and Coding Guidelines

The roadmap (`docs/roadmap/README.md` and `docs/roadmap/workstreams/`) is the
source of truth. When these guidelines and the roadmap disagree, follow the
roadmap and flag the difference. For pull request reviews, follow
`.github/instructions/architecture-review.instructions.md`.

## 1. What the Framework is
- **A governed, domain-independent platform.** Organizations configure their
  hierarchy, software, packages, capabilities, policies, and governance in it.
  Think WHM/cPanel: the Framework is the control plane (runtime, provisioning,
  administration, package contract); packages are the data plane.
- **No vertical assumptions in the core.** C-stores, agriculture, education,
  and software teams all compose their environment from packages. Domain
  vocabulary, rules, and workflows live in packages, never in `src/`.
- **Integration over replacement.** External systems (Toast, 7shifts, PDI,
  ERPNext, Odoo) stay the systems of record for their data. ERPNext/Frappe is
  optional, never mandatory.
- **Never live.** Replace formats directly. Do not add migrations, legacy
  readers, compatibility shims, or deprecation windows until the first pilot.
- **Ignore legacy research tracks.** Do not carry research concepts into
  production code.

## 2. Configuration is the AI harness; AI is optional
- The configured environment (hierarchy, activated packages, capability
  contracts and bindings, roles, entitlements, policies, inference
  resources) defines what each actor and the assistant can see and do. Do not
  build a separate AI configuration or define business functions twice for AI.
- One capability definition serves forms, automation, and the assistant.
- Every deployment must work without generative AI or an inference service.
  App Packs mark AI features as optional capabilities.
- The model is never the source of permissions or boundaries. Inference
  access grants nothing else (no records, tools, MCP servers, or admin ops).

## 3. Request pipeline
1. **Authenticate** the actor and issue a scoped, short-lived tool lease.
   Unauthorized tools are absent from generated context and rejected at
   execution.
2. **Input hygiene** (deterministic).
3. **Scoped routing**, considering only what the lease allows, in order:
   structured context (page, workflow, event, API metadata) → glossary and
   keyword match → MiniLM similarity (only if still unresolved) →
   clarification. Context is a routing hint, never authorization.
4. **Governed task loop:** the model proposes one step at a time; Prompt
   Packet Assembly gives each step only the knowledge and authorized
   capabilities it needs; Lumina checks authority, schema, and contract
   before executing.
5. **Record** decisions and state changes in the System Log.

Rules:
- No generative model pre-processes input. Do not reintroduce the SLM
  pre-pass, turn interpreters, turn task graphs, or per-pack NLP
  pre-interpreters.
- spaCy is not part of the core path. Packs may use it in their own tools.
- Knowledge retrieval is separate from routing and runs only when a step
  needs it. Established workflows, forms, and typed operations call no models.

## 4. Memory and data
- **State** (transactional data) lives in the owning system of record.
- **Institutional memory** (vector store) holds procedures, SOPs, playbooks.
- Never write transactional state to the vector store.
- Never query a system of record for procedures.
- Never write raw chat, conversation threads, or dialog to institutional
  memory.

## 5. Packages
- One package contract with `kind`: `system`, `template`, `app`,
  `integration`, `service`. Manifests are `pack.json`, validated by
  `standards/pack-manifest-schema-v1.json`.
- Packages contain contracts, physics (invariants, standing orders), glossary,
  and documents. Tools live in MCP servers so backends can be swapped behind
  the same call.
- Capabilities are pack-declared, versioned contracts (for example
  `inventory.read@1`) with input/output schemas.
- Operational roles come only from App Packs. Admin roles are granted at
  hierarchy nodes and apply to that subtree.
- Each pack owns its tests in `model-packs/<pack>/tests`. Root `tests/` covers
  framework behavior with neutral fixtures.

## 6. Tools and connections
- No tool duplication across packs; cross-domain work calls the owning
  domain's API or capability.
- Connection records belong to hierarchy nodes and change only through
  governed admin operations. The router only reads them. Health reporting is
  separate from configuration.

## 7. Conventions
- Configuration is JSON validated by JSON Schema. Do not add new YAML config.
- Docs need `version` and `last_updated` frontmatter; JSON schemas need
  top-level `schema_version` and `last_updated`. Bump both when editing.
- Git is the revision record; there is no `docs/MANIFEST.yaml`.
