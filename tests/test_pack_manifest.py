"""Pack manifest contract: pack.json validated against its JSON Schema."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from lumina.core.pack_manifest import PackManifestError, load_pack_manifest, validate_pack_manifest

_REPO_ROOT = Path(__file__).resolve().parents[1]

_VALID = {
    "pack_id": "inventory",
    "version": "0.1.0",
    "description": "Fixture pack.",
    "modules": ["receiving"],
    "default_module": "receiving",
    "entry_points": {
        "runtime_config": "cfg/runtime-config.json",
        "runtime_adapter": "controllers/runtime_adapters.py",
    },
}


@pytest.mark.parametrize("pack", ["system", "template"])
def test_repository_packs_satisfy_manifest_contract(pack):
    manifest = load_pack_manifest(_REPO_ROOT / "model-packs" / pack)
    assert manifest["pack_id"] == pack
    assert not (_REPO_ROOT / "model-packs" / pack / "pack.yaml").exists()


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda m: m.pop("modules"), "'modules' is a required property"),
        (lambda m: m.update(unknown_key=True), "Additional properties"),
        (lambda m: m.update(default_module="missing"), "not listed in modules"),
        (lambda m: m.update(routing={"glossary_source": "/etc/physics.json"}), "routing/glossary_source"),
        (lambda m: m.update(routing={"glossary_source": "C:/physics.json"}), "routing/glossary_source"),
        (lambda m: m["entry_points"].update(runtime_config="../other/cfg.json"), "entry_points/runtime_config"),
    ],
)
def test_invalid_manifest_is_rejected(mutate, message):
    manifest = copy.deepcopy(_VALID)
    mutate(manifest)
    with pytest.raises(PackManifestError, match=message):
        validate_pack_manifest(manifest)


def test_pack_id_must_match_directory(tmp_path):
    pack_root = tmp_path / "other"
    pack_root.mkdir()
    (pack_root / "pack.json").write_text(json.dumps(_VALID))
    with pytest.raises(PackManifestError, match="does not match directory"):
        load_pack_manifest(pack_root)


def test_missing_manifest_returns_none(tmp_path):
    assert load_pack_manifest(tmp_path) is None
