---
applyTo: "**"
---

# Architectural review

Use this guide when reviewing pull requests in this repository.

## Sources of truth

- The roadmap describes the **intended** architecture:
  [`docs/roadmap/README.md`](../../docs/roadmap/README.md), especially
  *Scope*, *Platform runtime*, *Administration*, *App Pack contract*, and the
  *Decided* list under *Open decisions*.
- Each workstream in [`docs/roadmap/workstreams/`](../../docs/roadmap/workstreams/)
  owns its area's requirements and scope decisions. Identify the workstream(s)
  a change falls under and read them before judging it.
- [`docs/roadmap/restoration-scope-audit.md`](../../docs/roadmap/restoration-scope-audit.md)
  records, per file, whether existing code is kept, changed, or retired, and
  by which workstream.
- Existing code may reflect an **earlier** architecture. Do not treat
  existing code as precedent for new code.

## Classify every finding

| Class | Meaning | How to report |
|---|---|---|
| **Architectural violation** | The PR introduces or extends behavior that contradicts a decided item in the roadmap or a workstream. | Blocking. Cite the decision (file and section). |
| **Extends a gap** | The PR adds new callers, fields, or features to code the audit marks Change or Retire, in the direction the roadmap is moving away from. | Blocking. Treat as a violation. |
| **Implementation gap** | Pre-existing code that does not yet match the roadmap, which the PR touches but does not make worse. | Non-blocking note. Name the owning workstream and audit row. Do not ask the PR to fix it unless it is in the PR's stated scope. |
| **Open decision** | The roadmap lists the question as open, or says nothing. | Non-blocking question. Do not decide it in review. |
| **Defect** | A bug, missing test, or broken validation unrelated to architecture. | Normal review comment. |

If the roadmap and a workstream disagree, report the conflict rather than
picking one.

## What to look for

| Check | Look for | Owner |
|---|---|---|
| Duplicated Framework primitives | A new lease, permission check, operation registry, schema validator, package loader, log, or router built beside an existing one. | WS3, WS5, WS8, WS14 |
| Control plane / data plane boundary | Business features (dashboards, BI, vertical workflows) in the Framework; Framework code performing an installer's procedure or configuring an installed application; the router creating, changing, sharing, or revoking connections. | README Scope, WS5, WS13 |
| Business logic in the core | Vertical terms, rules, fixtures, or enums in `src/` or `standards/` (for example a closed list of business domains). | WS1, WS11 |
| Unauthorized scope expansion | Changes outside the PR's stated workstream; new endpoints, roles, or capabilities not in the roadmap. | The PR's workstream |
| Authority from the wrong source | Access decided by page context, routing results, resolved providers, inference access, or model output instead of the lease, roles, and entitlements at the hierarchy node. Admin grants that escape their subtree. | WS3, WS13 |
| Unnecessary model invocations | Embedding or generative calls on every request; models on established workflows, forms, or typed operations; retrieval coupled to routing; a model deciding whether requirements or invariants are met. | WS2, WS4, WS6 |
| AI made mandatory | A required function that fails without an inference service; capabilities defined separately for AI use. | README Overview, WS5, WS11 |
| Retired components | The SLM pre-pass, turn interpreter, turn task graph, per-pack NLP pre-interpreters, spaCy in the core path, `docs/MANIFEST.yaml`, or `admin-operations.yaml` reintroduced or given new callers. | WS4, WS12, WS14 |
| Divergence from decisions | Implementation that differs from a decided item or a workstream scope decision without updating the roadmap in the same PR. | All |
| Unjustified dependencies | A new dependency without a stated reason, where the standard library or an existing dependency would do, or a heavy dependency made mandatory. | WS0 |
| Configuration format | New YAML configuration, configuration without a JSON Schema, migrations, legacy readers, or compatibility shims. | WS8, README "No live deployments" |
| Data rules | Transactional state or raw chat written to institutional memory; procedures fetched from a system of record; secrets in code or config instead of secret references. | WS4, WS6 |
| Recording | A new decision or state change without a System Log record. | WS6 |
| Fail-open behavior | Errors swallowed in a way that widens candidates, skips an authorization check, or falls back to a broader default. | WS2, WS3 |
| Tests | Vertical fixtures in root `tests/`; pack tests outside `model-packs/<pack>/tests`; weakened assertions or a lowered coverage threshold. | WS1, WS7 |
| Versioning | Edited docs without `version` and `last_updated` bumps; edited JSON schemas without `schema_version` and `last_updated` bumps. | WS4 |

Keep findings specific: quote the code, name the decision it conflicts with,
and state the class.
