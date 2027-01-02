---
title: "WS6. Governed task loop and PPA"
version: 0.2.0
last_updated: 2027-01-02
---

# WS6. Governed task loop and PPA

Roadmap part: [Platform runtime](../README.md#platform-runtime). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Not started. The direction is recorded. |
| Phases | 5–6 |
| Depends on | WS2, WS3 |
| First deliverable | Implement the [first task-loop milestone](#first-task-loop-milestone). |
| Done when | Deterministic workflows avoid inference, the model proposes each step and Lumina verifies it, required evidence gates completion, and interrupted tasks resume from the task workspace. |

## Governed task loop

The task contract is fixed; the plan is not. The pack and page context define
the goal, the rules, and what counts as done. The model decides the steps one
at a time, so it can request tools that were not anticipated when the task
started.

```text
Person opens the chat assistant on a page
  → Lumina opens a task: durable ID, task contract, page context, tool lease
  → loop:
      PPA compiles a small context for this step:
        objective, rules, page context, compact index of results so far
      The model proposes one action:
        a tool call, a question for the person, or "done"
      Lumina checks it:
        tool lease (authorization) → argument schema → preconditions and invariants
        → approval gate for anything that writes data
      Lumina runs the tool and stores the full result in the task workspace
      → the model receives only a summary and a result ID
  → The model reports "done"
  → Lumina evaluates completion criteria and required evidence
      pass → complete | fail → corrective feedback or escalation
```

Loop rules:

- **Budgets:** each task has limits on steps, tool calls, and time, and repeated
  identical calls are detected. Exceeding a limit escalates instead of looping.
- **Lease widening:** if the model needs a tool outside the current lease,
  Lumina checks the actor's permissions. It adds the tool only if the actor
  already holds that permission; otherwise it asks the person or escalates.
- **Writes:** read-only steps run under the lease. Steps that change data in a
  system of record require approval as the pack declares.
- **Completion:** the model can report that it is done, but Lumina decides
  whether the completion criteria are met.
- **Model plans:** a plan the model writes is stored as a revisable
  observation, never as a contract.
- **Inference:** a step that needs the model declares an inference profile,
  and Lumina resolves it through the node's bindings
  ([inference resources](../README.md#inference-resources)). Deterministic
  workflows never call a model. When no inference is bound, the task runs
  its deterministic path and forms, and steps that need reasoning go to a
  person instead.

## Task workspace and memory

Each active task has a workspace outside the context window. Lumina captures
permitted, validated tool results automatically, with explicit retention, and
returns a compact descriptor (`result_id`, tool, status, summary, record count,
schema reference). Later tools can take a typed `result_id` reference; Lumina
resolves the data without passing it through the model. A result ID is not a
capability: every dereference rechecks the current actor, scope, and the
receiving tool's schema. Tool results are immutable and keep their provenance.
Observations are model-written, revisable hypotheses that cite evidence.

| Tier | Holds | Mechanism |
|---|---|---|
| Working memory | The context for the current step. | PPA, compiled per step; stale raw results are dropped. |
| Task memory | Results and observations for an active task. | Task workspace; becomes inactive, not deleted, when the task ends. |
| Episodic memory | Completed tasks, failures, corrections, and outcomes. | System Log and execution history for audit, replay, and evaluation. It records decisions and evidence references, not datasets or conversation. |
| Semantic memory | Curated, validated knowledge shared across tasks. | Knowledge service and Knowledge MCP (WS4). Nothing moves here automatically from logs or observations. |

Turn task graph IDs are integers scoped to one turn and are not durable keys;
the workspace uses a runtime-issued task ID that survives restarts and model
swaps.

### Retention

| Record | Default | When it starts |
|---|---|---|
| Task workspace (task memory) | 30 days | When the task ends and the workspace becomes inactive. |
| Episodic records (System Log and execution history) | 1 year | When the record is written. |

These are defaults; a deployment can configure them. Purging removes the
results a workspace holds, never the decisions and evidence references the
System Log already recorded about them. Purging episodic records must keep the
System Log hash chain verifiable.

### First task-loop milestone

One verified, read-only MCP tool produces a permitted result. A second tool
consumes it through a typed `result_id` reference. After a restart or model
swap, the task continues with the same evidence without re-running the first
call. A different or revoked actor cannot read or reuse the result.
Deterministic acceptance is unchanged. Start with bounded `result_list` and
`result_read` workspace tools; defer generic result queries and editable
observations.

## Open decisions

None. Retention periods are decided; see [retention](#retention).
