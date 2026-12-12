"""Regression gates for the glossary-only routing slice."""
from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from lumina.core import nlp
from lumina.core.knowledge_index import KnowledgeIndex
from lumina.core.pack_glossaries import load_pack_glossaries
from lumina.orchestrator.knowledge_retriever import retrieve_grounding
from lumina.retrieval.vector_store import VectorStoreRegistry


def _context(*terms):
    return {"domain": {"glossary": [{"term": t, "aliases": [a]} for t, a in terms]}}


def _index():
    idx = KnowledgeIndex()
    idx.build({"inventory": _context(("stock", "stock level"), ("receiving", "delivery")),
               "finance": _context(("stock", "stock level"), ("equity", "shares"))})
    return idx


def test_collision_survives_roundtrip_and_order(tmp_path):
    idx = _index()
    assert idx.lookup_candidates("STOCK") == ("finance", "inventory")
    assert idx.lookup_candidates("stock level") == ("finance", "inventory")
    assert idx.lookup_term("stock") is None
    idx.save(tmp_path)
    restored = KnowledgeIndex()
    assert restored.load(tmp_path)
    assert restored.glossary_table == idx.glossary_table
    idx.build({"finance": _context(("stock", "stock level")), "inventory": _context(("stock", "stock level"))})
    assert idx.lookup_candidates("stock") == ("finance", "inventory")


def test_legacy_cache_requires_rebuild(tmp_path):
    (tmp_path / "glossary_table.json").write_text('{"stock":"inventory"}')
    (tmp_path / "concept_graph.json").write_text('{"nodes":{},"edges":[]}')
    assert not KnowledgeIndex().load(tmp_path)


def test_glossary_tie_is_not_a_route_and_global_vectors_not_used(monkeypatch):
    monkeypatch.setattr(nlp, "_knowledge_index", _index())
    monkeypatch.setattr(nlp, "get_nlp", lambda: None)
    registry = Mock()
    embedder = Mock()
    monkeypatch.setattr(nlp, "_vector_registry", registry)
    monkeypatch.setattr(nlp, "_doc_embedder", embedder)
    domains = {"finance": {}, "inventory": {}}
    assert nlp.classify_domain("stock level", domains) is None
    assert nlp.classify_domain("stock stock stock", domains) is None
    assert nlp.classify_domain("stock level delivery", domains)["domain_id"] == "inventory"
    assert nlp.classify_domain("stock level equity", domains, ["inventory"])["domain_id"] == "inventory"
    assert nlp.classify_domain("unmatched", domains) is None
    assert not registry.mock_calls
    assert not embedder.mock_calls


def test_pack_glossary_only_no_module_read(tmp_path):
    root = tmp_path / "model-packs" / "inventory"
    (root / "cfg").mkdir(parents=True)
    (root / "cfg/runtime-config.yaml").write_text("not loaded")
    (root / "domain-physics.json").write_text(json.dumps({"glossary": [{"term": "stock"}], "invariants": [{"id": "private"}]}))
    module = root / "modules/receiving"
    module.mkdir(parents=True)
    (module / "domain-physics.json").write_text("invalid JSON must never be read by top-level routing")
    domains = [{"domain_id": "inventory", "runtime_config_path": "model-packs/inventory/cfg/runtime-config.yaml"}]
    assert load_pack_glossaries(tmp_path, domains) == {"inventory": {"domain": {"glossary": [{"term": "stock"}]}}}
    (root / "domain-physics.json").unlink()
    assert load_pack_glossaries(tmp_path, domains) == {}


def test_pack_manifest_declares_scoped_glossary_source(tmp_path):
    root = tmp_path / "model-packs" / "system"
    (root / "cfg").mkdir(parents=True)
    (root / "cfg/runtime-config.yaml").write_text("not loaded")
    module = root / "modules/system-core"
    module.mkdir(parents=True)
    (module / "domain-physics.json").write_text(json.dumps({
        "glossary": [{"term": "ledger"}],
        "invariants": [{"id": "private"}],
    }))
    manifest = {
        "pack_id": "system", "version": "0.1.0", "description": "Fixture pack.",
        "modules": ["system-core"],
        "routing": {"glossary_source": "modules/system-core/domain-physics.json"},
        "entry_points": {"runtime_config": "cfg/runtime-config.yaml", "runtime_adapter": "controllers/runtime_adapters.py"},
    }
    (root / "pack.json").write_text(json.dumps(manifest))
    domains = [{"domain_id": "system", "runtime_config_path": "model-packs/system/cfg/runtime-config.yaml"}]

    assert load_pack_glossaries(tmp_path, domains) == {"system": {"domain": {"glossary": [{"term": "ledger"}]}}}

    manifest["routing"]["glossary_source"] = "../other/domain-physics.json"
    (root / "pack.json").write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="routing/glossary_source"):
        load_pack_glossaries(tmp_path, domains)


def test_repository_system_pack_keeps_glossary_routing():
    root = Path(__file__).resolve().parents[1]
    domains = [{"domain_id": "system", "runtime_config_path": "model-packs/system/cfg/runtime-config.yaml"}]

    glossary = load_pack_glossaries(root, domains)["system"]["domain"]["glossary"]

    assert len(glossary) == 28


def test_active_physics_grounding_ignores_global_and_siblings(monkeypatch):
    monkeypatch.setattr(nlp, "_knowledge_index", _index())
    physics = {"version": "1.2.3", "glossary": [{"term": "stock", "aliases": ["supply"], "related_terms": ["batch"]}, {"term": "batch"}]}
    refs = retrieve_grounding({"skills_required": ["supply", "equity"]}, {}, "inventory", "receiving", physics=physics)
    assert {ref["artifact_id"] for ref in refs} == {"glossary:receiving:stock", "glossary:receiving:batch"}
    assert all(ref["artifact_version"] == "1.2.3" and ref["hash_verified"] is False for ref in refs)
    assert retrieve_grounding({"skills_required": ["equity"]}, {}, "inventory") == []


def test_legacy_global_vector_store_not_eager_loaded(tmp_path):
    registry = VectorStoreRegistry(tmp_path)
    (tmp_path / "_global").mkdir()
    (tmp_path / "_global/vectors.npz").write_bytes(b"not a vector store")
    registry.load_all()
    assert "_global" not in registry._stores


def test_local_daemon_rebuild_leaves_live_index_unchanged(tmp_path):
    from lumina.daemon.tasks import knowledge_graph_rebuild
    idx = _index()
    before = idx.glossary_table
    knowledge_graph_rebuild(domain_id="receiving", domain_physics={"glossary": [{"term": "delivery"}]}, knowledge_index=idx, index_dir=tmp_path)
    assert idx.glossary_table == before
