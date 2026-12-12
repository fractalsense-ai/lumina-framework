"""Read pack-level glossary declarations without loading module runtimes."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from lumina.core.yaml_loader import load_yaml

log = logging.getLogger(__name__)


def _routing_glossary_path(pack_root: Path, domain_id: str) -> Path:
    manifest_path = pack_root / "pack.yaml"
    if manifest_path.is_file():
        manifest = load_yaml(manifest_path)
        if not isinstance(manifest, dict):
            raise ValueError(f"Invalid pack manifest in {manifest_path}")
        routing = manifest.get("routing")
        if routing is not None:
            if not isinstance(routing, dict):
                raise ValueError(f"Invalid routing declaration in {manifest_path}")
            source = routing.get("glossary_source")
            if source is not None:
                if not isinstance(source, str) or not source.strip():
                    raise ValueError(f"Invalid routing glossary source in {manifest_path}")
                if Path(source).is_absolute():
                    raise ValueError(f"Pack glossary source escapes its scope: {domain_id}")
                path = pack_root / source
                if not path.resolve().is_relative_to(pack_root):
                    raise ValueError(f"Pack glossary source escapes its scope: {domain_id}")
                return path
    return pack_root / "domain-physics.json"


def load_pack_glossaries(repo_root: Path, domains: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Read only each registered pack's declared routing glossary.

    ``pack.yaml`` may declare ``routing.glossary_source`` as a JSON physics file
    inside the pack. Otherwise the pack-root ``domain-physics.json`` is used.
    Only the glossary is returned; module runtimes and other physics remain
    unloaded.
    """
    packs = (repo_root / "model-packs").resolve()
    result = {}
    for domain in domains:
        did = domain["domain_id"]
        config = (repo_root / domain["runtime_config_path"]).resolve()
        try:
            relative = config.relative_to(packs)
        except ValueError:
            continue
        if len(relative.parts) < 2:
            continue
        pack_root = packs / relative.parts[0]
        physics_path = _routing_glossary_path(pack_root, did)
        if not physics_path.is_file():
            log.info("Pack %s has no routing glossary source", did)
            continue
        if not physics_path.resolve().is_relative_to(pack_root):
            raise ValueError(f"Pack physics escapes its scope: {did}")
        physics = json.loads(physics_path.read_text(encoding="utf-8"))
        if not isinstance(physics, dict):
            raise ValueError(f"Invalid physics in {physics_path}")
        glossary = physics.get("glossary", [])
        if not isinstance(glossary, list):
            raise ValueError(f"Invalid glossary in {physics_path}")
        if not glossary:
            log.info("Pack %s has an empty or missing glossary", did)
            continue
        result[did] = {"domain": {"glossary": glossary}}
    return result
