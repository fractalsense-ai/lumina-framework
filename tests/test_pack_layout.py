import json
import shutil
from pathlib import Path

import pytest

from lumina.core.module_config import ModuleConfigError, load_module_config
from lumina.core.pack_layout import load_module_glossaries, validate_pack_layout

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("pack", ["system", "template"])
def test_repository_pack_layout(pack):
    validate_pack_layout(ROOT, pack)
    glossaries = load_module_glossaries(ROOT, pack)
    assert len(glossaries) == 1
    assert all(set(entry["domain"]) == {"glossary"} for entry in glossaries.values())


@pytest.fixture
def copied_template(tmp_path):
    pack = tmp_path / "model-packs" / "template"
    pack.parent.mkdir()
    shutil.copytree(ROOT / "model-packs" / "template", pack)
    return tmp_path, pack


def test_module_config_rejects_unknown_fields(copied_template):
    _, pack = copied_template
    path = pack / "modules" / "example-module" / "module-config.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["unexpected"] = True
    path.write_text(json.dumps(config), encoding="utf-8")

    with pytest.raises(ModuleConfigError, match="Additional properties"):
        load_module_config(path)


def test_module_physics_must_stay_inside_its_module(copied_template):
    root, pack = copied_template
    path = pack / "modules" / "example-module" / "module-config.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["domain_physics_path"] = "model-packs/template/domain-physics.json"
    path.write_text(json.dumps(config), encoding="utf-8")

    with pytest.raises(ValueError, match="out-of-scope"):
        load_module_glossaries(root, "template")


def test_module_discovery_does_not_read_sibling_packs(copied_template):
    root, _ = copied_template
    other = root / "model-packs" / "unselected"
    other.mkdir()
    (other / "pack.json").write_text("{ invalid", encoding="utf-8")

    assert load_module_glossaries(root, "template")
