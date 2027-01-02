---
title: "WS4. Knowledge revisions and retrieval"
version: 0.3.0
last_updated: 2027-01-02
---

# WS4. Knowledge revisions and retrieval

Roadmap part: [Platform runtime](../README.md#platform-runtime). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Phase 1 done: Git replaced `docs/MANIFEST.yaml` and its tooling were removed. Scoped refresh and FTS5 evaluation remain. |
| Phases | 3 |
| Depends on | WS2 |
| First deliverable | Done: [`MANIFEST.yaml` replacement](#manifestyaml-replacement). Next: Git-revision-driven scoped refresh. |
| Done when | `MANIFEST.yaml` and its tooling are gone, repository revisions drive scoped refresh, integrity responsibilities are preserved, and FTS5 is adopted or rejected based on evaluation. |

## Scope

WS4 covers repository revisions and the knowledge service: a service that
indexes and retrieves pack knowledge libraries, a storage abstraction that
scales beyond flat files, and a Knowledge MCP interface for authorized
model-driven retrieval alongside direct PPA access. Knowledge libraries keep
their pack and module boundaries.

- **Revisions:** Git is the revision source for repository-managed knowledge
  and configuration. It replaces `docs/MANIFEST.yaml`; see
  [the replacement](#manifestyaml-replacement). Execution and audit-chain
  evidence stay in the System Log, separate from source revision tracking.
- **Scoped refresh:** activate pack and module libraries lazily and invalidate
  only the affected index scopes.
- **Exact-term retrieval:** evaluate SQLite FTS5 for scoped lexical retrieval.
- **Semantic retrieval:** keep the current NumPy vector store until benchmarks
  show a gap; see vector storage adapters in
  [deferred work](../README.md#deferred-work).
- **Embeddings:** default to in-process MiniLM (sentence-transformers) so
  retrieval needs no external service. Today the default is Ollama
  (`LUMINA_EMBEDDING_PROVIDER` in `api/config.py`). An external embedding
  endpoint stays optional, bound through `inference.embed@1`
  ([inference resources](../README.md#inference-resources)).
- **Retrieval on demand:** knowledge retrieval runs when a task-loop step or
  PPA asks for knowledge, not on every chat turn. It is independent of
  routing ([resolution order](ws02-scoped-routing-and-hmvc.md#resolution-order)),
  reuses a request's query embedding when the model matches, and returns an
  empty, recorded result when the embedding service is unavailable.
- **Semantic memory:** curated, validated knowledge shared across tasks. Nothing
  moves into it automatically from logs or observations; see the
  [memory tiers](ws06-governed-task-loop-and-ppa.md#task-workspace-and-memory).

## MANIFEST.yaml replacement

`docs/MANIFEST.yaml` hand-tracks a SHA-256 hash, version, and status for each
document, schema, and pack configuration file, and every edit needs a regen
step. Git already records every file's content hash and history, so the
manifest duplicates it. With [no live deployments](../README.md#no-live-deployments),
the manifest and its tooling are deleted outright, without a migration.

What replaces each responsibility:

| Responsibility | Replacement |
|---|---|
| Content integrity of tracked files | Git object hashes, plus branch protection and required reviews on `main`. |
| Revision of a document or configuration | The Git commit. Runtime revision inputs (scoped refresh) use `git rev-parse` and `git diff --name-only` against the last indexed commit. |
| Document version and date | Document frontmatter (`version`, `last_updated`), already enforced by `tests/test_schema_versioning.py`. |
| "Every artifact is registered" checks | Not needed: Git tracks every committed file. |
| Audit of who changed what | Git history for source; the System Log for runtime actions. |

Consumers removed in the replacement change (doc references were also removed from the API route, RBAC, authority-track, commit-policy, evidence-extension, adapter-versioning, domain-library, and system-operations docs):

| Consumer | Where |
|---|---|
| Manifest file | `docs/MANIFEST.yaml` |
| Integrity tool | `model-packs/system/controllers/manifest_integrity.py`, its shim `src/lumina/systools/manifest_integrity.py`, and its `controllers` entry in `model-packs/system/pack.json` |
| CLI entry points | `lumina-integrity-check` and `lumina-manifest-regen` in `pyproject.toml` and `src/lumina/cli/cli.py` |
| Admin API | `GET /api/manifest/check` and `POST /api/manifest/regen` in `src/lumina/api/routes/admin.py`, their response models in `src/lumina/api/models.py`, the `manifest_regen` entry in `src/lumina/system_log/audit_scanner.py`, and `docs/api-specs/gateway-openapi.json` |
| Scripts | `scripts/integrity-check.*`, `scripts/manifest-regenerate.*`, and the manifest step in `scripts/run-full-verification.*` |
| Tests | `tests/test_manifest_integrity.py`, `TestManifestIntegrity` in `tests/test_system_log_integrity.py`, and `TestManifestCoverage` in `tests/test_schema_versioning.py` |
| Documentation | `docs/1-commands/integrity-check.md`, `docs/1-commands/manifest-regenerate.md`, `docs/4-formats/artifact-manifest-format.md`, `docs/5-standards/manifest-regen-policy.md`, and the manifest references in `CONTRIBUTING.md`, `README.md`, `docs/README.md`, the versioning policy, the API server, RBAC, and zero-trust docs |

The `get_domain_module_manifest` admin operation and pack `pack.json`
manifests are unrelated and stay. Historical slice documents keep their
references to the manifest as a record of how they were delivered.

## Open decisions

None. Git replaces `docs/MANIFEST.yaml`.
