from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from lumina.api.processing import _apply_nlp_context_enrichment
from lumina.core.runtime_loader import load_runtime_context


def test_pack_nlp_context_hook_merges_evidence() -> None:
    options = {"feature": "journal"}
    context = {"task_id": "task-1"}
    evidence = {"sva_direct": {"valence": 0.5}}
    hook = Mock(return_value=evidence)
    result: dict = {"intent": "general"}

    _apply_nlp_context_enrichment(
        {"nlp_context_enricher_fn": hook},
        "input",
        options,
        context,
        result,
    )

    hook.assert_called_once_with("input", options, context)
    assert result == {"intent": "general", **evidence}


def test_nlp_options_require_active_pack_hook() -> None:
    with pytest.raises(ValueError, match="does not declare an NLP context enricher"):
        _apply_nlp_context_enrichment({}, "input", {}, {}, {})


def test_pack_nlp_context_hook_rejects_non_mapping_result() -> None:
    with pytest.raises(RuntimeError, match="must return a mapping"):
        _apply_nlp_context_enrichment(
            {"nlp_context_enricher_fn": Mock(return_value=["not", "a", "mapping"])},
            "input",
            {},
            {},
            {},
        )


def test_runtime_loader_loads_pack_declared_nlp_context_hook(tmp_path: Path) -> None:
    (tmp_path / "global.md").write_text("Global", encoding="utf-8")
    (tmp_path / "domain.md").write_text("Domain", encoding="utf-8")
    (tmp_path / "turn.md").write_text("Turn", encoding="utf-8")
    (tmp_path / "profile.json").write_text("{}", encoding="utf-8")
    (tmp_path / "physics.json").write_text(
        json.dumps({"id": "fixture", "version": "1"}),
        encoding="utf-8",
    )
    (tmp_path / "adapter.py").write_text(
        "def build(): return {}\n"
        "def step(): return {}\n"
        "def interpret(): return {}\n"
        "def enrich(input_text, options, task_context):\n"
        "    return {'enriched': input_text, 'option': options['feature']}\n",
        encoding="utf-8",
    )
    (tmp_path / "runtime.json").write_text(
        json.dumps({
            "runtime": {
                "global_system_prompt_path": "global.md",
                "domain_system_prompt_path": "domain.md",
                "turn_interpretation_prompt_path": "turn.md",
                "domain_physics_path": "physics.json",
                "subject_profile_path": "profile.json",
            },
            "adapters": {
                key: {"module_path": "adapter.py", "callable": name}
                for key, name in {
                    "state_builder": "build", "domain_step": "step",
                    "turn_interpreter": "interpret", "nlp_context_enricher": "enrich",
                }.items()
            },
        }),
        encoding="utf-8",
    )

    runtime = load_runtime_context(tmp_path, "runtime.json")
    assert runtime["nlp_context_enricher_fn"]("hello", {"feature": "x"}, {}) == {
        "enriched": "hello",
        "option": "x",
    }
