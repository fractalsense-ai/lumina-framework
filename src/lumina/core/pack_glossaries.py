"""Read pack-level glossary declarations without loading module runtimes."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from lumina.core.pack_manifest import load_pack_manifest

log = logging.getLogger(__name__)


def _routing_glossary_path(pack_root: Path, domain_id: str) -> Path:
    manifest = load_pack_manifest(pack_root)
    source = ((manifest or {}).get("routing") or {}).get("glossary_source")
    if source is None:
        return pack_root / "domain-physics.json"
    path = pack_root / source
    # The schema rejects absolute and ".." paths; resolve() also catches symlinks.
    if not path.resolve().is_relative_to(pack_root):
        raise ValueError(f"Pack glossary source escapes its scope: {domain_id}")
    return path


def load_pack_glossaries(repo_root: Path, domains: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Read only each registered pack's declared routing glossary.

    ``pack.json`` may declare ``routing.glossary_source`` as a JSON physics file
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
