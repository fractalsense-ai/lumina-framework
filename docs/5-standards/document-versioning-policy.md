---
version: 2.0.1
last_updated: 2026-12-30
---

# document-versioning-policy(5)

**Version:** 2.0.1  
**Status:** Active  
**Last updated:** 2026-12-30  

---

## NAME

`document-versioning-policy` — Version control standards for all Project Lumina artifacts

## SYNOPSIS

Every artifact managed by Project Lumina must carry a version header, a status field, and a
last-updated date. Git is the revision and integrity record for every tracked artifact.

## DESCRIPTION

This standard establishes the rules for versioning, status lifecycle, and revision integrity
across all artifact types in the Project Lumina repository: documentation (`docs/`),
specifications (`specs/`), standards (`standards/`), JSON schemas, tool adapter declarations,
and domain libraries.

The goal is navigability — an AI or human reader arriving at any artifact can know exactly what
version they are reading, whether it supersedes anything, and trace its history in Git.

---

## HEADER FORMAT

Every markdown artifact must include the following three-line block immediately after its
top-level heading, separated by a blank line before and after, followed by a horizontal rule:

```
**Version:** X.Y.Z  
**Status:** Active  
**Last updated:** YYYY-MM-DD  

---
```

Markdown artifacts also carry `version` and `last_updated` in YAML frontmatter;
`tests/test_schema_versioning.py` enforces it. JSON schema artifacts carry top-level
`schema_version` (SemVer) and `last_updated` (`YYYY-MM-DD`), also enforced by that test module;
`$id` identifies the schema. No Markdown-style header is added to JSON files.

---

## VERSIONING RULES

Versions follow [Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`.

### PATCH bump

Clarifications, typo corrections, rewording with no behavioral or structural change. The
artifact's meaning is identical to the previous version.

- Example: correcting a code sample, fixing a dead link, rephrasing a description.

### MINOR bump

Additive changes that are backward-compatible: new sections, new fields, new OPTIONS entries,
expanded EXAMPLES. Existing behavior or structure is fully preserved.

- Example: adding a new `--flag` to a command SYNOPSIS; adding a row to a reference table.

### MAJOR bump

Breaking changes, structural reorganization, removal of sections or fields, or a change in
normative behavior. Existing content that depends on the previous version must be re-read.

- Example: renaming a mandatory JSON field, removing an API endpoint, restructuring a schema.

When MAJOR is bumped, MINOR and PATCH reset to 0. When MINOR is bumped, PATCH resets to 0.

---

## STATUS VALUES

| Status | Meaning |
|--------|---------|
| `Draft` | Artifact is not yet authoritative; may change without notice. |
| `Active` | Artifact is the current authoritative version. |
| `Deprecated` | Artifact is superseded and will be removed at the next major version boundary. Still operable. |
| `Superseded` | Artifact has been replaced. Its header links to the replacement. |

While the Framework has [no live deployments](../roadmap/README.md#no-live-deployments), a
replaced artifact is deleted rather than kept as `Deprecated` or `Superseded`; Git history keeps
the previous version.

---

## CHANGE TRIGGER TABLE

The following table maps artifact type to the events that trigger each version bump level.

| Artifact Type | PATCH | MINOR | MAJOR |
|---|---|---|---|
| `doc` (docs/) | Wording, links | New sections, new examples | Section removal, structural rewrite |
| `spec` (specs/) | Clarification | New normative fields, extended behavior | Breaking behavioral change, removal |
| `standard` (standards/*.md) | Wording | New conformance requirement (additive) | Breaking conformance requirement |
| `schema` (*.json) | `description` wording | New optional field | New required field, field removal, type change |
| `tool-adapter` (YAML) | Metadata-only edits | New optional input/output field | Required field added/removed, type changed, `domain_id` changed |
| `domain-library` | Docstrings, comments | New method or output field (additive) | Method signature change, method removal, output field removed |

---

## REVISIONS AND INTEGRITY

Git is the revision source and integrity record for repository artifacts. Git object hashes
cover every committed file, and the commit history records who changed what and when. Branch
protection and required reviews on `main` guard what becomes authoritative. There is no
separate hash manifest to regenerate.

Runtime actions are a different record: the System Log hash chain records decisions and
evidence, separate from source revision tracking.

After any artifact is modified:

1. Bump the artifact's version header (PATCH/MINOR/MAJOR per rules above).
2. Update `last_updated` in the header and frontmatter to today's date.
3. Commit the change; the commit is its revision.

---

## IMPLEMENTATION VS. SPECIFICATION VERSIONING

Project Lumina maintains two independent version tracks:

| Track | Location | Current | What it tracks |
|-------|----------|---------|----------------|
| **Implementation** | `pyproject.toml` | 0.1.0 | The software — API server, orchestrator, persistence, tests |
| **Specification** | `standards/lumina-core-v1.md` | 1.1.0 | The formal spec — D.S.A. contracts, PPA protocol, System Log schema |

These tracks **intentionally diverge**. The specification leads: it defines the target behavior.
The implementation follows: it catches up to the spec incrementally. A spec version bump does
not require an implementation version bump, and vice versa.

The root [`CHANGELOG.md`](../../CHANGELOG.md) tracks the implementation version. Specification
changes are tracked in the spec document's own version header and in Git history.

---

## SEE ALSO

[tool-adapter-versioning(4)](../4-formats/tool-adapter-versioning.md),
[domain-library-lifecycle(5)](domain-library-lifecycle.md),
[verify-repo-integrity(1)](../1-commands/verify-repo-integrity.md)
