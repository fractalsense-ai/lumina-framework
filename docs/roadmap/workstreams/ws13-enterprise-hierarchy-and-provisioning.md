---
title: "WS13. Enterprise hierarchy and provisioning"
version: 0.5.0
last_updated: 2027-01-02
---

# WS13. Enterprise hierarchy and provisioning

Roadmap part: [Administration](../README.md#administration). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Not started. The direction is recorded. |
| Phases | 2–4 |
| Depends on | WS3, WS8 |
| First deliverable | Extend the Slice 26 organization/site model into a unit hierarchy with subtree-scoped administrator roles, using a neutral fixture enterprise. |
| Done when | An enterprise administrator can provision a new site from a deployment template by supplying only site-specific values. Delegated administrators manage only their subtree. Policies set higher in the hierarchy cannot be weakened lower down, and every effective setting shows where it came from. The fixed role ladders (`VALID_ROLES` in `auth/auth.py` and `standards/framework-tier-defaults.yaml`) are gone, along with their consumers: `core/domain_roles.py`, the `/api/domain-roles/*` endpoints in `services/domain/roles_routes.py` (re-exported by `api/routes/domain_roles.py` and mounted in `api/server.py` and `services/domain/app.py`), the `audit_scanner.py` entry for that file, and `tests/test_domain_roles.py`. Role grants at hierarchy nodes replace those endpoints. `core/yaml_loader.py` and PyYAML are gone too. |

## Reference shape

Illustrative example (neutral, not a real customer): an enterprise group owns
convenience stores, a warehouse and distribution operation, hotels, and several
casinos, one of them the flagship. Each line of business operates differently
and has its own operations head (store ops, hotel ops, casino ops). A central
IT group serves the whole enterprise. Casino IT separately administers gaming
equipment and answers to its own regulatory boundary.

Requirements drawn from that shape:

- **Hierarchy, not a flat tenant list:** enterprise → business unit (brand or
  line of business; units may nest) → site. This extends the Slice 26
  `organization_id`/`site_id` model rather than replacing it.
- **Delegated administration:** administrator roles are granted at a node and
  apply only to that node's subtree. Central IT administers the enterprise
  node; casino IT administers the casino unit, including its own technical
  policy. Operations heads govern operational policy for their unit and do not
  automatically get IT rights.
- **Easy provisioning:** central IT creates a site from a deployment template
  and supplies only site-specific values. Templates hold credential
  references, never secrets.
- **Different App Packs per unit:** each unit enables the App Packs it needs;
  units share the Framework, not their domain configuration. Which packs a
  unit may enable is an [open decision](#open-decisions) (entitlements).

## Role model

Decided. The structure follows a hosting control panel: a server owner, resellers,
account owners, and the users inside each account.

| Level | Lumina | Roles come from |
|---|---|---|
| Server owner | Platform operator: installs the Framework and manages the App Pack catalog. | Framework |
| Reseller | Enterprise administrator (central IT): provisions units and sites from templates and delegates administrators. | Framework |
| Account owner | Unit or site administrator. | Framework, granted at a node |
| Users in an account | Staff doing the unit's work. | The App Pack |

- **Tenancy:** an installation can host one enterprise or several. The platform
  operator sits above enterprises; for a single-enterprise installation it is
  often the same people as central IT.
- **Administrative roles** are a small Framework-owned set. Each grant is a
  role at a hierarchy node and applies only to that node's subtree.
- **Operational roles** are declared by App Packs. The Framework ships no
  operational roles and no generic tier ladder.
- **IT administration and operations authority are separate** at every node.
  An IT administrator does not gain operational authority, and an operations
  head does not gain IT rights, unless both are granted.
- **Replaces:** the global IRC-style ladder (`root` … `guest` in
  `auth/auth.py`), the generic domain tiers in
  `standards/framework-tier-defaults.yaml` (deleted, not converted, together
  with `core/domain_roles.py` and the `/api/domain-roles/*` endpoints that read
  it), and the free-text `site_roles` in Slice 26 memberships. Enforcement is [WS3](ws03-actor-authority-and-tool-token.md).

## Service instances and connections

Decided in the [package model](../README.md#package-model):

- A service instance (a running ERPNext, Odoo, or database) and the
  connections to it belong to one hierarchy node: the node whose work uses
  it. The enterprise node owns enterprise-wide connections; a c-store unit
  owns its PDI and 7shifts connections; a maple-production unit owns its
  production-equipment connection. Connection records are control-plane
  resources; the [WS5 router](ws05-governed-mcp-capabilities.md#connection-records-and-routing)
  only reads them. Managing the instance is IT
  authority at that node; it does not grant access to the instance's data.
- Inference deployments are service instances and inference endpoints are
  connections, owned, shared, and revoked the same way
  ([inference resources](../README.md#inference-resources)).
- A node may bind capabilities to a connection owned by an ancestor only when
  the owner explicitly shares it down the subtree. Example: central IT shares
  its ERPNext with the c-store unit, while the casino unit binds its own
  instance. Sharing is a per-connection setting, off by default. Siblings
  never see each other's connections.
- Revoking an entitlement deactivates the dependent activations and bindings
  first. Decommissioning a managed instance requires a retention decision,
  and a backup first when the installer supports one; an external instance is
  only disconnected.

## Hub and spoke

The hub is the enterprise-level administration console (comparable to a
hosting control panel's server-wide view): hierarchy, templates, App Pack
availability, enterprise policy, and fleet health. Spokes are unit- and
site-level consoles (comparable to a per-account panel) that show only the
administrator's subtree. Both are generated from the WS9 metadata layer.

First implementation: one deployment, logically partitioned by the hierarchy.
Keep identifiers and policy resolution independent of the process so a spoke
can later run as a separate installation that reports to the hub. A regulated
environment, such as gaming equipment, may require that.

## Configuration cascade versus user profile

These are separate mechanisms and must not be merged:

| Mechanism | Holds | Rules |
|---|---|---|
| Configuration cascade | Policy and settings: System → enterprise → business unit(s) → site → App Pack/module → role. | A lower level can tighten but never weaken a higher level's policy, matching the hygiene and physics rule. Each effective value records which level set it, so administrators can see why it applies. |
| User profile | Preferences, accessibility, and competency or learning state. | Personal settings only. Never used for authorization; cannot loosen anything the cascade sets. |

## Administration as governed work

- Admin actions are entries in the
  [typed operation catalog](ws14-typed-operation-catalog.md#typed-operation-catalog), rendered as forms
  and also callable by the assistant through the same validation.
- Scheduled and maintenance jobs (`daemon/scheduler.py`) run as governed
  tasks under a service actor with a lease, not as unrestricted background
  code.
- Every administrative write is checked against the actor's subtree and
  recorded in the audit log.

## Enterprise deferred work

| Item | Direction |
|---|---|
| Multi-installation fleet | Separate spoke installations that register with the hub, report health, and receive signed configuration. Start after WS13 works in a single deployment. |
| Lifecycle management | Staged rollout of App Pack and configuration versions by site, drift detection against the template, and rollback. Prefer Git-backed, signed configuration history. |
| Service lifecycle runner | Runs a service package's installer in isolation, outside the Framework process, with least privilege and secrets resolved only by the runner. It also collects host facts on local or authorized remote targets for the compatibility assessment. Starts after WS13 and WS14. See the [package model](../README.md#package-model). |
| Data synchronization | Keep synchronization in connectors and MCP services, with the system of record winning. Add reusable sync helpers only once two consumers need them. |
| Learning engine | Built as an App Pack. The Framework supplies page context, competency fields in the user profile, and sandbox practice environments. Demographic data is opt-in through the consent mechanism. |
| Developer experience | Pack scaffolding, local sandbox runs, and a published "time to first working integration" metric, measured in WS7. |
| Reference applications | Lumina Guild (an established virtual economy) is the primary WS7 reference scenario. Lumina Biz follows. A trading application (paper trading only) and a home application are later reference apps and are not Framework dependencies. |

## Open decisions

- Which spokes, if any, must be separate installations from the start (for
  example, a gaming-equipment environment).
- Whether business units nest without limit or to a fixed depth.
- **App Pack entitlements.** Which App Packs each node may install and
  activate, and how that passes down the hierarchy. This is the hosting-panel
  "package": the platform operator defines what an enterprise may use, and
  each administrator can hand down only what they were given, narrowed but
  never widened. Example: an enterprise whose units are a casino, a c-store
  operation, and a maple-production company allows a POS pack and a
  maple-production pack; the c-store unit is entitled only to the POS pack.
  To decide: whether entitlements are part of the tighten-only configuration
  cascade or a separate grant, whether they carry limits (sites, users,
  capabilities), and how [WS11](ws11-app-pack-packaging.md#open-decisions)
  activation checks them.
