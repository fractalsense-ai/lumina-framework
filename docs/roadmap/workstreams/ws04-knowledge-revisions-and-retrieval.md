---
title: "WS4. Knowledge revisions and retrieval"
version: 0.1.0
last_updated: 2026-12-29
---

# WS4. Knowledge revisions and retrieval

Roadmap part: [Platform runtime](../README.md#platform-runtime). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Not started. The direction is recorded. |
| Phases | 3 |
| Depends on | WS2 |
| First deliverable | Inventory `MANIFEST.yaml` consumers and identify Git revision inputs. |
| Done when | Repository revisions drive scoped refresh, integrity responsibilities are preserved, and FTS5 is adopted or rejected based on evaluation. |

## Scope

WS4 covers repository revisions and the knowledge service: a service that
indexes and retrieves pack knowledge libraries, a storage abstraction that
scales beyond flat files, and a Knowledge MCP interface for authorized
model-driven retrieval alongside direct PPA access. Knowledge libraries keep
their pack and module boundaries.

- **Revisions:** Git becomes the revision source for repository-managed
  knowledge and configuration. Inventory every `MANIFEST.yaml` consumer before
  retiring document hashes, and keep execution and audit-chain evidence
  separate from source revision tracking.
- **Scoped refresh:** activate pack and module libraries lazily and invalidate
  only the affected index scopes.
- **Exact-term retrieval:** evaluate SQLite FTS5 for scoped lexical retrieval.
- **Semantic retrieval:** keep the current NumPy vector store until benchmarks
  show a gap; see vector storage adapters in
  [deferred work](../README.md#deferred-work).
- **Semantic memory:** curated, validated knowledge shared across tasks. Nothing
  moves into it automatically from logs or observations; see the
  [memory tiers](ws06-governed-task-loop-and-ppa.md#task-workspace-and-memory).

## Open decisions

- Whether Git revisions replace `docs/MANIFEST.yaml`.
