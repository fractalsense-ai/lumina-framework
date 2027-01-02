## Summary

<!-- What this PR changes and why, in a few sentences. Link issues with "Fixes #123". -->

## Roadmap alignment

<!-- The roadmap (docs/roadmap/README.md and docs/roadmap/workstreams/) describes the intended architecture. -->

- **Workstream(s):** <!-- e.g. WS2, WS14 -->
- **Roadmap section or decision implemented:** <!-- e.g. "ws02 Resolution order", "Decided: configuration is JSON" -->
- **Restoration audit rows affected:** <!-- rows in docs/roadmap/restoration-scope-audit.md, or "none" -->
- **Open decisions touched:** <!-- items from the roadmap's "Open decisions", or "none". Do not resolve them in code; flag them here. -->

## Type of change

- [ ] Framework core (`src/lumina/`)
- [ ] Package (`model-packs/`); kind: <!-- system / template / app / integration / service -->
- [ ] Schema or standard (`standards/`)
- [ ] Web client or admin UI (`src/web/`)
- [ ] Documentation or roadmap (`docs/`)
- [ ] CI, tooling, or repository configuration

## Architecture checklist

<!-- Check each item that holds. Mark items that do not apply "N/A" and explain any unchecked item. -->
<!-- Review criteria: .github/instructions/architecture-review.instructions.md -->

- [ ] **Scope:** the change stays within the workstream(s) above and adds no unrelated behavior.
- [ ] **Domain independence:** no vertical vocabulary, rules, or workflows in the Framework core; domain behavior lives in packages.
- [ ] **Control plane / data plane:** the Framework provisions, administers, and governs; business functionality lives in packages or systems of record.
- [ ] **Authority:** authorization comes from the actor's lease, roles, and entitlements at the hierarchy node; never from page context, routing, or model output.
- [ ] **No duplicated primitives:** reuses existing Framework mechanisms (lease, catalog, package contract, capability contracts, System Log, schema validation) instead of a parallel version.
- [ ] **One definition:** no capability or business function is defined separately for AI use.
- [ ] **AI optional:** required functions work without generative AI or an inference service; no model is invoked on deterministic paths.
- [ ] **No retired components:** does not reintroduce or extend the SLM pre-pass, turn interpreters, turn task graphs, per-pack NLP pre-interpreters, spaCy in the core path, or `docs/MANIFEST.yaml`.
- [ ] **Data rules:** no transactional state or raw chat written to institutional memory; no secrets in code or config.
- [ ] **Configuration:** new configuration is JSON validated by a JSON Schema; no new YAML; no migrations or compatibility shims.
- [ ] **Recording:** every new decision or state change is recorded in the System Log.
- [ ] **Versioning:** edited docs bump `version` and `last_updated`; edited JSON schemas bump `schema_version` and `last_updated`.
- [ ] **Tests:** framework tests in `tests/` use neutral fixtures; pack tests live in `model-packs/<pack>/tests`.

## New dependencies

<!-- List each new runtime or dev dependency, why existing code or the standard library is not enough, and whether it is optional. Write "none" if there are none. -->

## Implementation gaps

<!-- Existing code this PR touches that still reflects an earlier architecture (see the restoration audit). State whether this PR reduces, leaves, or extends each gap. A PR must not extend one. Write "none" if there are none. -->

## Validation

<!-- List each command you ran and its result. Say what you did not run and why. -->

| Command | Result |
|---|---|
| `python -m pytest tests -q` | |
| `python -m pytest model-packs/<pack>/tests -q` | |
| `npm run test:unit` (in `src/web`) | |
| `python -m pytest tests/test_schema_versioning.py -q` (docs and schemas) | |

<!-- If this PR adds or changes a decision path, attach a sample System Log record it produces. -->

## Follow-ups

<!-- Work deliberately left for later PRs, with the owning workstream. -->
