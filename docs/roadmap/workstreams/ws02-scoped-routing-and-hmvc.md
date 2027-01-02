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
| spaCy and MiniLM | Routing is deterministic first; MiniLM is a conditional fallback, and spaCy leaves the Framework core. See [resolution order](#resolution-order). No generative model pre-processes input. |

## Resolution order

A trace of the current code (2027-01-02) found:

- spaCy has one live use: the description-similarity pass in
  `classify_domain` (`core/nlp.py`), which runs only for chat without an
  explicit domain after glossary and keyword matching fail. It re-parses every
  candidate description per request. `split_sentences` and `tokenize` have no
  callers; no entity extraction or parsing is used.
- Glossary routing is lexical (the KnowledgeIndex), not MiniLM.
- MiniLM is used only for document retrieval, and `pre_enrich_rag`
  (`api/processing.py`) embeds the query on every chat turn, including
  deterministic mode, whether or not the step needs knowledge.

Routing resolves a request's pack and module in this order. Each step runs
only when the previous one leaves no candidate or a tie:

1. **Structured context.** The page, selected record, and active workflow
   from the UI; the originating workflow, scheduled operation, event, or API
   request for non-human callers. Form submissions and typed operations carry
   their target and need no language processing.
2. **Glossary and keyword matching** over the pack and module glossaries.
3. **MiniLM similarity** against precomputed embeddings of pack, module, and
   capability descriptions.
4. **Clarification.** With AI enabled, the reasoning model chooses from the
   remaining candidates as a proposal that Lumina verifies. Without AI, the UI
   asks the user to choose.

Rules:

- **Authorization comes first.** Every step considers only packs, modules,
  and capabilities the actor's lease already allows. Context is a routing
  hint; no step establishes authorization.
- **Routing and retrieval are separate.** Routing chooses scope. Knowledge
  retrieval ([WS4](ws04-knowledge-revisions-and-retrieval.md#scope)) runs only
  when a task-loop step asks for knowledge. Neither invokes the other.
- **No models on deterministic paths.** Established workflows, form
  submissions, and typed operations resolved in step 1 or 2 invoke neither
  embedding nor generative models.
- **Reuse within a request.** When routing and retrieval both embed the same
  request text with the same embedding model, the vector is computed once.
- **Deterministic degradation.** If the embedding service is unavailable,
  step 3 is skipped, the outcome is recorded, and resolution continues to
  step 4. It never broadens candidates or falls back to a global default.
- **Each decision is recorded** with the step that resolved it and its
  confidence, so the share resolved without models is measurable.
- **spaCy leaves the core.** MiniLM replaces its similarity pass; the change
  lands only after routing accuracy and regression tests show no loss. App
  Packs may still use spaCy or other NLP libraries in their own tools where
  their domain needs it.
