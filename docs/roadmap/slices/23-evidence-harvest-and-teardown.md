---
title: "Slice 23 — Evidence Harvest & Teardown"
slice: 23
status: delivered
version: 0.1.0
last_updated: 2026-07-01
---

> **Historical slice record:** This document records earlier planning or implementation and does not override the current [Framework Restoration roadmap](../README.md#framework-restoration-current-priority). References to retired pack paths are historical; archived source is preserved in `archive/learning-verticals-2026-12`. Software-development orchestration belongs to Lumina Dev, and vertical packs belong to consuming projects.

This slice implements minimal evidence harvesting and teardown coordination
for the Coding Agent. It intentionally avoids self-activation and delegates
real persistence and resource removal to the System Pack.

Goals:
- Add a serialization-friendly `EvidencePacket` contract.
- Add a conservative `TeardownCoordinator` stub for simulated cleanup.
- Wire a minimal harvest trigger in the orchestration loop to expose
  `evidence_commit` and `teardown_result` in the orchestration envelope.
