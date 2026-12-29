---
title: "WS1. Framework boundary cleanup"
version: 0.1.0
last_updated: 2026-12-29
---

# WS1. Framework boundary cleanup

Roadmap part: [Scope](../README.md#scope). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Done through #100 and #102. The [pack-owned tests follow-up](#ws1-follow-up-pack-owned-tests) is open. |
| Phases | 1–2 |
| Depends on | WS0 |
| First deliverable | Establish a pack-declared NLP context hook, then add a boundary test that fails when `src/` references a vertical pack path or vertical-specific vocabulary, with an allowlist of current violations. |
| Done when | `model-packs/` contains only `system` and `template`; `src/` loads no vertical pack by path; actor roles, escalation targets, and subject fields come from pack physics rather than core constants; core tests use neutral fixtures. |

## WS1 scope decisions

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
[operational contract model](../README.md#operational-contract-model)). Domain-role resolution
remains pack-owned; the framework must not assume student/teacher defaults.

## WS1 escalation slice (done on `feat/ws1-framework-boundary`)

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

## WS1 follow-up: pack-owned tests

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
