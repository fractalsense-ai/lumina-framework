---
version: 1.0.0
last_updated: 2026-12-29
---

# Slice History

**Status:** Historical record
**Last updated:** 2026-12-29

Before the restoration, the Framework was planned and delivered one slice at a
time. Each slice has its own document under [`slices/`](slices/). This page
keeps the slice index that used to live in the [roadmap](README.md).

The slices are a historical record. They do not set priorities or establish
readiness; the [roadmap](README.md) and its workstreams do. "Recorded status"
is the status the slice index last showed. "Disposition" comes from the
[restoration scope audit](restoration-scope-audit.md#roadmap-slices).

| Slice | Title | Recorded status | Disposition |
|-------|-------|-----------------|-------------|
| [01](slices/01-framework-boundary.md) | Framework Boundary and Final Shape Documentation | Active | History |
| [02](slices/02-system-update-vocabulary.md) | System Update Vocabulary | Active | History |
| [03](slices/03-request-intake-and-classification.md) | Request Intake and Classification | Active | History |
| [04](slices/04-system-pack-authority-gate.md) | System Pack Authority Gate | Active | History |
| [05](slices/05-system-pack-sole-coding-agent-ingress.md) | System Pack as Sole Coding Agent Ingress | Active | History |
| [06](slices/06-coding-agent-model-pack-architecture-v2.md) | Coding Agent Model Pack Architecture V2 | Active | History |
| [07](slices/07-coding-agent-pack-skeleton.md) | Coding Agent Pack Skeleton | Delivered | Delivered record |
| [08](slices/08-job-intake-micro-context.md) | Job Intake and Micro-Context Injector | Delivered | Delivered record |
| [09](slices/09-context-staging-and-job-interpretation.md) | Context Staging and Job Interpretation | Delivered | History; superseded by the governed task loop (WS6) |
| [10](slices/10-tool-call-policy-enforcement.md) | Tool-Call Policy Enforcement & Real Test Runner | Delivered | Delivered record |
| [11](slices/11-three-tier-execution-interface.md) | Three-tier Execution Interface | Delivered | Delivered record |
| [12](slices/12-tier-2-decomposer.md) | Tier-2 Decomposer & DAG Planner | Delivered | Delivered record |
| [13](slices/13-tier-1-architect.md) | Tier-1 Architect & SLM Routing | Delivered | Delivered record |
| [14](slices/14-dag-correct-compute-orchestration.md) | DAG-Correct Compute Orchestration | Delivered | Delivered record |
| [15](slices/15-tier3-execution-gating.md) | Tier-3 Execution Gating and Retry Policy | Delivered | Delivered record |
| [16](slices/16-execution-state-persistence.md) | Execution State Persistence & Checkpoint Recovery | Delivered | Delivered record |
| [17](slices/17-multi-slice-orchestration-loop.md) | Multi-Slice Orchestration Loop | Delivered | Delivered record |
| [18](slices/18-orchestration-hardening-and-determinism.md) | Orchestration Hardening and Determinism | Delivered | Delivered record |
| [19](slices/19-execution-telemetry-and-trace-export.md) | Execution Telemetry and Trace Export | Delivered | Delivered record |
| [20](slices/20-tiered-model-and-api-key-routing.md) | Tiered Model and API Key Routing | Delivered | Delivered record |
| [21](slices/21-framework-boundary-reconciliation.md) | Framework Boundary Reconciliation | Delivered | Delivered record |
| [22](slices/22-system-pack-activation-gate.md) | System Pack Approval / Activation Gate | Delivered | Delivered record |
| [23](slices/23-evidence-harvest-and-teardown.md) | Evidence Harvest and Teardown | Delivered | Delivered record |
| [24](slices/24-system-led-evidence-commit-and-teardown-confirmation.md) | System-Led Evidence Commit and Teardown Confirmation | Delivered | Delivered record |
| [25](slices/25-b2b-workstream-boundary-and-task-graph.md) | B2B Workstream Boundary and Global Task Graph | Planned | History; superseded by WS6 and WS13 |
| [26](slices/26-tenant-site-actor-memory-contracts.md) | Tenant/Site/Actor Memory Contracts | Delivered | Delivered record; WS13 extends it |
| [27](slices/27-institutional-vector-memory-layer.md) | Institutional Vector Memory Layer | Delivered | Delivered record |
| 28 | Semantic Thread Routing and Context Forking | Moved to Lumina Biz (WS1) | Lumina Biz |
| 29 | Decision Precedent, Confidence, and Escalation | Moved to Lumina Biz (WS1) | Lumina Biz |
| [30](slices/30-erpnext-adapter-foundation-and-fixtures.md) | Canonical Business-System Contracts and Capability Taxonomy | Delivered | Delivered record; reviewed in WS5 |
| [31](slices/31-business-ops-pack-bootstrap.md) | Connector Registry and Capability Routing | Planned | Routing core exists; reconcile under WS5 |
| [32](slices/32-auto-repair-mvp-and-single-box-deployment.md) | Business Ops Pack Bootstrap | Planned | Lumina Biz |
| [33](slices/33-erpnext-reference-connector-and-fixtures.md) | ERPNext Reference Connector and Deterministic Fixtures | Planned | Lumina Biz MCP server |
| [34](slices/34-secondary-provider-connector-and-conformance-harness.md) | Secondary Provider Connector and Conformance Harness | Planned | Split: harness to WS10, connector to Lumina Biz |
| [35](slices/35-auto-repair-mvp-over-connector-abstractions.md) | Auto Repair MVP Over Connector Abstractions | Planned | Lumina Biz |
| [36](slices/36-single-box-deployment-and-operational-hardening.md) | Single-Box Deployment and Operational Hardening | Planned | A deployment shape in WS13 |

Slice 1 preserved the initial follow-up roadmap as the planning record at that
time, and this index followed the implementation sequence after it. Slice 1
still records the framework-boundary invariants it established; the current
boundary contract is [framework-boundary](../7-concepts/framework-boundary.md).

## Slice document convention

Each slice document used the following structure:

```markdown
## Purpose
## Scope
## Out of Scope
## Required Changes
## New/Changed Contracts
## Files Likely Touched
## Acceptance Criteria
## Tests
## Ledger/Governance Impact
## Follow-Up Slices
```
