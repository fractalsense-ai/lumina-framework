---
version: 1.0.0
last_updated: 2026-03-20
---

# Lumina Framework — Documentation Index

**Version:** 1.0.0  
**Status:** Active  
**Last updated:** 2026-03-12  

---

Documentation is organized using the UNIX man-page section convention.

Lumina is a neuro-symbolic systems framework: the runtime engine lives in
`src/lumina/`, while authored modeled systems live in `model-packs/`.
See [lumina-framework-ontology(7)](7-concepts/lumina-framework-ontology.md)
for the engine/model-pack/module vocabulary.

The framework repository keeps only the `system` and `template` packs.
Business and other vertical packs belong to consuming projects such as
Lumina Biz; the retired learning packs are preserved in the
[`archive/learning-verticals-2026-12` tag](https://github.com/fractalsense-ai/lumina-framework/tree/archive/learning-verticals-2026-12).
See [framework-boundary(7)](7-concepts/framework-boundary.md) for the
ownership rules.

| Section | Name | Contents |
|---------|------|----------|
| [1](1-commands/) | Commands | CLI tools and utilities |
| [2](2-syscalls/) | System Calls | API endpoints and server interface |
| [3](3-functions/) | Functions | Library interfaces (auth, permissions, persistence) |
| [4](4-formats/) | Formats | File formats, schemas, and data structures |
| [5](5-standards/) | Standards | Core standards and protocol specifications |
| [6](6-examples/) | Examples | Worked examples, traces, and tutorials |
| [7](7-concepts/) | Concepts | Architecture, principles, and design frameworks |
| [8](8-admin/) | Administration | Governance, audit, RBAC, and operational policy |
| [Roadmap](roadmap/) | Roadmap | PR-per-slice implementation roadmap and slice planning documents |

---

## Quick Start

1. **Concepts** — Read [principles](7-concepts/principles.md) and the [D.S.A. framework](7-concepts/dsa-framework.md) underlying PPA
2. **Standards** — Review [lumina-core](5-standards/lumina-core.md) and [RBAC](5-standards/rbac-spec.md)
3. **Formats** — Understand [domain-physics schema](../standards/domain-physics-schema-v1.json) and [prompt-contract schema](../standards/prompt-contract-schema-v1.json)
4. **Commands** — Start with [installation and packaging](1-commands/installation-and-packaging.md), then use the [YAML converter](1-commands/yaml-to-json-converter.md) and [System Log validator](1-commands/system-log-validator.md)
5. **API** — Browse the [API server reference](2-syscalls/lumina-api-server.md)
6. **Examples** — Study the [System Log examples](../examples/README.md)
7. **Admin** — Configure [runtime secrets](8-admin/secrets-and-runtime-config.md), [RBAC roles](8-admin/rbac-administration.md), and the [audit log](8-admin/audit-log-spec.md)

---

Pack-specific contracts and physics stay with their owning pack. Tools and
supporting operational documentation are exposed through category-scoped MCP
servers rather than copied into each pack.

---

## Versioning

All artifacts in this repository are versioned with semver headers, status fields, and
SHA-256 integrity records. See [document-versioning-policy(5)](5-standards/document-versioning-policy.md)
for the full rules.

The machine-readable artifact index is at [MANIFEST.yaml](MANIFEST.yaml). AI agents and
automated tooling should read the manifest first to discover current artifact versions,
verify integrity, and follow `superseded_by` pointers before reading any artifact.
