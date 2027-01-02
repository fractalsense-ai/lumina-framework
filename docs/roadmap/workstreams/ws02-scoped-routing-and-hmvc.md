---
title: "WS2. Scoped routing and HMVC"
version: 0.2.0
last_updated: 2027-01-02
---

# WS2. Scoped routing and HMVC

Roadmap part: [Platform runtime](../README.md#platform-runtime). See the [workstream index](../README.md#workstream-index) for status across workstreams.

| Field | Value |
|---|---|
| Status | Done through #103 and #104. |
| Phases | 2 |
| Depends on | WS1 |
| First deliverable | Integrate candidate patch 01 with discovery-index regressions checked. |
| Done when | Routing selects the correct pack and module without broad loading; patch 02 and 03 concerns are resolved before their behavior lands. |

## WS2 scope decisions

| Item | Decision |
|---|---|
| Candidate patch 01 | Integrated. The discovery index keeps glossary terms, aliases, and related-term edges with every candidate domain; invariants, standing orders, modules, and artifacts stay in their owning physics. Grounding uses exact scope, never substring or global matches. |
| Routing scope | Semantic routing only selects among domains the authenticated actor can already reach. Unauthenticated callers go to `unauthenticated_domain`. Chat previously imported a nonexistent `core_nlp` module, so semantic routing never ran; the fix activates it only within this scope. |
| Pack glossary source | `pack.json` may declare `routing.glossary_source`, a JSON physics file inside the pack. The `system` pack points to `modules/system-core/domain-physics.json`, so its glossary stays routable. Paths outside the pack are rejected. |
| Pack manifest format | `pack.yaml` becomes `pack.json`, validated against `standards/pack-manifest-schema-v1.json` with `jsonschema`, which becomes a runtime dependency. The custom YAML loader dropped every key after a folded block scalar, so `pack.yaml` routing and `default_module` declarations were unreliable. |
| HMVC and selective activation | WS2 integrates pack/module layout validation, selected-pack module glossary discovery, and lazy module/route activation. Pack and module contracts use JSON Schema; WS8 handles the remaining configuration formats. Module discovery does not grant authorization, and activation follows the existing access gate. |
| spaCy and MiniLM | Kept as the deterministic routing and retrieval layer: `core/nlp.py` (`classify_domain`, `search_domain`, spaCy tokenization) and the MiniLM vector stores. WS12 retires only the NLP pre-pass. No generative model pre-processes input. |
