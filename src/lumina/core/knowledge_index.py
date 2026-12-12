"""Lightweight glossary navigation index (not an operational knowledge store).

Terms and aliases retain all candidate domains. Physics invariants, standing
orders, artifacts and module internals stay in their owning scope.
"""

from __future__ import annotations

import json
import logging
import threading
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any

log = logging.getLogger("lumina.knowledge-index")


# ── Data structures ──────────────────────────────────────────

@dataclass
class ConceptNode:
    """A single concept in the knowledge graph."""

    node_id: str
    label: str
    kind: str  # "glossary_term" | "invariant" | "standing_order" | "artifact" | "module"
    domain_id: str
    detail: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> ConceptNode:
        return cls(
            node_id=d["node_id"],
            label=d["label"],
            kind=d["kind"],
            domain_id=d["domain_id"],
            detail=d.get("detail", {}),
        )


@dataclass
class ConceptEdge:
    """A directed edge in the concept graph."""

    source: str  # node_id
    target: str  # node_id
    relation: str  # "related_term" | "prerequisite" | "governs" | "belongs_to"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> ConceptEdge:
        return cls(source=d["source"], target=d["target"], relation=d["relation"])


# ── Knowledge Index ──────────────────────────────────────────

class KnowledgeIndex:
    """Glossary-only routing index with related-term edges.

    Thread-safe: all public methods acquire ``_lock``.
    """

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._glossary_table: dict[str, set[str]] = {}  # term → candidate domains
        self._nodes: dict[str, ConceptNode] = {}  # node_id → ConceptNode
        self._edges: list[ConceptEdge] = []
        self._built_at: float | None = None
        # Adjacency list for fast traversal: node_id → list[ConceptEdge]
        self._adj: dict[str, list[ConceptEdge]] = {}

    # ── Build ─────────────────────────────────────────────────

    def build(self, domain_contexts: dict[str, dict[str, Any]]) -> dict[str, Any]:
        """(Re-)build the index from all loaded domain contexts.

        Parameters
        ----------
        domain_contexts:
            ``{domain_id: runtime_context}`` — each runtime_context must
            contain a ``"domain"`` key with the domain-physics dict.

        Returns a summary dict with counts.
        """
        start = time.monotonic()

        glossary_table: dict[str, set[str]] = {}
        nodes: dict[str, ConceptNode] = {}
        edges: list[ConceptEdge] = []

        for domain_id, ctx in domain_contexts.items():
            physics = ctx.get("domain") or {}
            self._index_glossary(domain_id, physics, glossary_table, nodes, edges)

        # Build adjacency list
        adj: dict[str, list[ConceptEdge]] = {}
        for edge in edges:
            adj.setdefault(edge.source, []).append(edge)

        with self._lock:
            self._glossary_table = glossary_table
            self._nodes = nodes
            self._edges = edges
            self._adj = adj
            self._built_at = time.time()

        elapsed = time.monotonic() - start
        summary = {
            "glossary_terms": len(glossary_table),
            "concept_nodes": len(nodes),
            "concept_count": len(nodes),
            "concept_edges": len(edges),
            "domains_indexed": len(domain_contexts),
            "elapsed_seconds": round(elapsed, 4),
        }
        log.info("KnowledgeIndex built: %s", summary)
        return summary

    # ── Indexers (private, called during build) ───────────────

    @staticmethod
    def _index_glossary(
        domain_id: str,
        physics: dict[str, Any],
        glossary_table: dict[str, set[str]],
        nodes: dict[str, ConceptNode],
        edges: list[ConceptEdge],
    ) -> None:
        glossary = physics.get("glossary") or []
        for entry in glossary:
            term = str(entry.get("term", "")).strip()
            if not term:
                continue

            node_id = f"glossary:{domain_id}:{term.lower()}"
            nodes[node_id] = ConceptNode(
                node_id=node_id,
                label=term,
                kind="glossary_term",
                domain_id=domain_id,
                detail={
                    "definition": entry.get("definition", ""),
                    "aliases": entry.get("aliases") or [],
                },
            )

            # Register the term and all aliases in the routing table
            glossary_table.setdefault(term.lower(), set()).add(domain_id)
            for alias in entry.get("aliases") or []:
                alias_lower = str(alias).lower().strip()
                if alias_lower:
                    glossary_table.setdefault(alias_lower, set()).add(domain_id)

            # related_terms edges
            for related in entry.get("related_terms") or []:
                related_lower = str(related).lower().strip()
                target_id = f"glossary:{domain_id}:{related_lower}"
                edges.append(ConceptEdge(
                    source=node_id,
                    target=target_id,
                    relation="related_term",
                ))

    # ── Query ─────────────────────────────────────────────────

    def lookup_candidates(self, term: str) -> tuple[str, ...]:
        """Return all matching domains, without choosing between meanings."""
        with self._lock:
            return tuple(sorted(self._glossary_table.get(term.lower().strip(), ())))

    def lookup_term(self, term: str) -> str | None:
        """Compatibility lookup: only resolve a unique candidate."""
        hits = self.lookup_candidates(term)
        return hits[0] if len(hits) == 1 else None

    def lookup_terms(self, terms: list[str]) -> dict[str, str]:
        """Compatibility lookup for unambiguous terms only."""
        with self._lock:
            return {term: hit for term in terms if (hit := self.lookup_term(term)) is not None}

    def glossary_nodes(self, domain_id: str) -> list[ConceptNode]:
        """Canonical glossary entries belonging to one exact scope."""
        with self._lock:
            return [n for n in self._nodes.values() if n.domain_id == domain_id]

    def get_node(self, node_id: str) -> ConceptNode | None:
        with self._lock:
            return self._nodes.get(node_id)

    def get_related(self, node_id: str, depth: int = 1) -> list[ConceptNode]:
        """Return nodes reachable from *node_id* within *depth* hops."""
        with self._lock:
            visited: set[str] = set()
            frontier = {node_id}
            for _ in range(depth):
                next_frontier: set[str] = set()
                for nid in frontier:
                    for edge in self._adj.get(nid, []):
                        if edge.target not in visited and edge.target != node_id:
                            next_frontier.add(edge.target)
                visited |= next_frontier
                frontier = next_frontier
            return [self._nodes[nid] for nid in sorted(visited) if nid in self._nodes]

    @property
    def glossary_table(self) -> dict[str, tuple[str, ...]]:
        """Read-only copy of the glossary routing table."""
        with self._lock:
            return {term: tuple(sorted(domains)) for term, domains in self._glossary_table.items()}

    @property
    def stats(self) -> dict[str, Any]:
        with self._lock:
            return {
                "glossary_terms": len(self._glossary_table),
                "concept_nodes": len(self._nodes),
                "concept_edges": len(self._edges),
                "built_at": self._built_at,
            }

    # ── Persistence ───────────────────────────────────────────

    def save(self, directory: Path) -> None:
        """Persist the index to *directory* as JSON files."""
        directory.mkdir(parents=True, exist_ok=True)
        with self._lock:
            (directory / "glossary_table.json").write_text(
                json.dumps(self.glossary_table, ensure_ascii=False, indent=2, sort_keys=True),
                encoding="utf-8",
            )
            (directory / "concept_graph.json").write_text(
                json.dumps(
                    {
                        "schema_version": 2,
                        "nodes": {nid: n.to_dict() for nid, n in self._nodes.items()},
                        "edges": [e.to_dict() for e in self._edges],
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
        log.info(
            "KnowledgeIndex saved to %s (%d terms, %d nodes, %d edges)",
            directory, len(self._glossary_table), len(self._nodes), len(self._edges),
        )

    def load(self, directory: Path) -> bool:
        """Load a previously saved index.  Returns True if loaded successfully."""
        gt_path = directory / "glossary_table.json"
        cg_path = directory / "concept_graph.json"
        if not gt_path.exists() or not cg_path.exists():
            log.info("KnowledgeIndex: no persisted data at %s", directory)
            return False

        try:
            raw_table = json.loads(gt_path.read_text(encoding="utf-8"))
            cg = json.loads(cg_path.read_text(encoding="utf-8"))
            if cg.get("schema_version") != 2 or not isinstance(raw_table, dict):
                return False  # old caches lost collisions and contained operational data
            if any(not isinstance(v, list) or not v or any(not isinstance(d, str) for d in v)
                   for v in raw_table.values()):
                return False
            glossary_table = {term: set(domains) for term, domains in raw_table.items()}
            nodes = {nid: ConceptNode.from_dict(d) for nid, d in cg.get("nodes", {}).items()}
            if any(n.kind != "glossary_term" for n in nodes.values()):
                return False
            edges = [ConceptEdge.from_dict(d) for d in cg.get("edges", [])]
            if any(e.relation != "related_term" for e in edges):
                return False
            adj: dict[str, list[ConceptEdge]] = {}
            for edge in edges:
                adj.setdefault(edge.source, []).append(edge)
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            log.warning("KnowledgeIndex: invalid cache; rebuild required")
            return False

        with self._lock:
            self._glossary_table = glossary_table
            self._nodes = nodes
            self._edges = edges
            self._adj = adj
            self._built_at = time.time()

        log.info(
            "KnowledgeIndex loaded from %s (%d terms, %d nodes, %d edges)",
            directory, len(glossary_table), len(nodes), len(edges),
        )
        return True
