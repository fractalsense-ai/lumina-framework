---
title: "WS12. Input hygiene and interpreter retirement"
version: 0.2.0
last_updated: 2027-01-02
---

# WS12. Input hygiene and interpreter retirement

Roadmap part: [Platform runtime](../README.md#platform-runtime). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Not started. The direction is recorded. |
| Phases | 5–6 |
| Depends on | WS6, WS8, WS14 |
| First deliverable | Implement the core hygiene baseline at ingress and on MCP tool results. |
| Done when | Core hygiene is in place, and pack rules can only tighten it. The turn interpreter, the turn task graph, per-pack NLP pre-interpreters, and the SLM normalizer are removed only after the [retirement prerequisites](#retirements) are met. |

## Input hygiene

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

## Retirements

| Component | Replacement | Prerequisite before removal |
|---|---|---|
| Turn interpreter (`interpret_turn_input`, turn-interpretation spec) | The model infers intent from page context and the request inside the task loop. | The task loop provides the evidence that interpreted turns currently feed to invariants and the System Log. |
| Turn task graph | An execution trace that records the steps actually taken, and the task workspace for blocked or waiting tasks. | Durable task status (open, waiting on a person, escalated, completed) replaces blocked-task carry-forward. |
| Per-pack NLP pre-interpreters (`controllers/nlp_pre_interpreter.py`) and their hooks | Core input hygiene plus optional pack JSON rules. | Core hygiene runs at ingress and on tool results. |
| SLM normalizer (`api/pipeline/slm_normalizer.py`) | MCP `inputSchema` and `outputSchema` validation, structured tool errors (`isError: true`), and typed commands and forms. | System admin operations move to the WS14 typed operation catalog, because the normalizer still maps their parameters and role aliases. |
| SLM admin-command parser (`slm_parse_admin_command`) and the command-interpreter spec | WS14 catalog operations called from forms, or proposed by the assistant as task-loop steps and validated against the operation's input schema. | Every operation in `admin-operations.yaml` exists in the catalog, and the web client no longer sends free-text admin commands. |

Scoped routing (WS2) stays; it selects which pack and module context to load,
not what the model does. It resolves scope deterministically first and uses
MiniLM only as a fallback ([resolution order](ws02-scoped-routing-and-hmvc.md#resolution-order));
spaCy leaves the core request path. No generative model
pre-processes input, and installing an inference runtime does not add one.
