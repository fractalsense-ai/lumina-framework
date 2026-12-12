"""Retrieve glossary grounding from the active physics, not global routing.

The legacy index fallback is kept for direct callers without a physics object.
"""

from __future__ import annotations

import logging
from typing import Any

log = logging.getLogger("lumina.knowledge-retriever")


def _get_knowledge_index() -> Any:
    """Return the global KnowledgeIndex, or None."""
    # Lazy import to avoid circular dependency at module load time.
    from lumina.core import nlp as _nlp  # noqa: PLC0415
    return _nlp._knowledge_index


def retrieve_grounding(
    task_spec: dict[str, Any],
    evidence: dict[str, Any],
    domain_id: str,
    module_key: str | None = None,
    *,
    physics: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Gather exact-scope glossary references; prefer the active physics.

    The legacy hash_verified field is retained for contract compatibility;
    this routine does not independently verify document hashes.
    """
    if physics is not None:
        from lumina.core.knowledge_index import KnowledgeIndex
        ki = KnowledgeIndex()
        ki.build({module_key or domain_id: {"domain": physics}})
    else:
        ki = _get_knowledge_index()
    if ki is None:
        return []

    refs: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    # Exact scope, never a substring match or a global term's winning domain.
    # The caller passes the active module physics when available.
    scope = module_key or domain_id
    terms = list(task_spec.get("skills_required", []))
    if task_spec.get("task_id"):
        terms.append(task_spec["task_id"])
    for term in terms:
        if not isinstance(term, str):
            continue
        key = term.lower().strip()
        node_id = f"glossary:{scope}:{key}"
        node = ki.get_node(node_id)
        if node is None:
            # Aliases refer to real canonical nodes, never fabricated IDs.
            matches = [candidate for candidate in ki.glossary_nodes(scope)
                       if key in {str(a).lower().strip() for a in candidate.detail.get("aliases", [])}]
            if len(matches) == 1:
                node = matches[0]
        if node is None:
            continue
        for candidate in [node, *ki.get_related(node.node_id, depth=1)]:
            if candidate.domain_id != scope or candidate.kind != "glossary_term" or candidate.node_id in seen_ids:
                continue
            seen_ids.add(candidate.node_id)
            refs.append({"artifact_id": candidate.node_id,
                         "artifact_version": str(physics.get("version", "index")) if physics is not None else "index",
                         "hash_verified": False})

    if refs:
        log.debug("Grounding: %d references for domain=%s", len(refs), domain_id)

    return refs
