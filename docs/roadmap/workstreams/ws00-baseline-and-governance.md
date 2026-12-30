---
title: "WS0. Baseline and governance"
version: 0.1.0
last_updated: 2026-12-29
---

# WS0. Baseline and governance

Roadmap part: [Scope](../README.md#scope). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Partly done. The baseline is pinned at `b14805e`; the baseline test and demo results are not yet recorded. |
| Phases | 1 |
| Depends on | — |
| First deliverable | Merge this roadmap update and record the baseline test and demo results. |
| Done when | Restoration work has a pinned baseline, reconciled branch source, and repeatable validation commands. |

## Baseline and evidence

The starting point is Framework `origin/main` at `b14805e`. That revision
includes the [Slice 31 connector routing core](https://github.com/fractalsense-ai/lumina-framework/pull/93);
deterministic connector resolution is not execution authority or evidence of
MCP interoperability.

The three candidate patches are available for review. Their starting file
fingerprints match `b14805e` or the expected output of an earlier patch, not
the local Slice 51 feature tip as a set. That establishes compatibility with
this baseline, not the exact source commit. None was applied or runtime-tested.
These patch labels do not refer to numbered slices 01–03 in the [slice history](../slice-history.md).

| Candidate | Verified so far | Review before integration |
|---|---|---|
| 01. Scoped glossary routing | Integrated in WS2. See [WS2 scope decisions](ws02-scoped-routing-and-hmvc.md#ws2-scope-decisions). | Reviewed: routing is limited to the actor's accessible domains and never runs for unauthenticated callers; no consumer outside the index reads the removed invariant, standing-order, module, or artifact nodes. |
| 02. HMVC foundations | Passes a standalone `git apply --check` on the Framework baseline. | Confirm the module glossary reader is only called after authorization; pack-layout validation is not authorization. |
| 03. Selective activation | Not standalone: expected starting fingerprints match outputs from both 01 and 02. The full stack was not applied. | Verify authorization before activation on each entry path and reject malformed request bodies instead of passing an empty body to handlers. |
