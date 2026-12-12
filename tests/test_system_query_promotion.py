"""System pack query-type promotion: general → admin_command for command discovery."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SYS_PATH = _REPO_ROOT / "model-packs" / "system" / "controllers" / "runtime_adapters.py"
_sys_spec = importlib.util.spec_from_file_location("sys_runtime_adapters_promo", str(_SYS_PATH))
_sys_mod = importlib.util.module_from_spec(_sys_spec)  # type: ignore[arg-type]
sys.modules["sys_runtime_adapters_promo"] = _sys_mod
_sys_spec.loader.exec_module(_sys_mod)  # type: ignore[union-attr]

_sys_maybe_promote = _sys_mod._maybe_promote_query_type


def _promote(evidence: dict[str, Any], input_text: str) -> dict[str, Any]:
    _sys_maybe_promote(evidence, input_text)
    return evidence


@pytest.mark.unit
@pytest.mark.parametrize("text", ["what commands do I have?", "list all users"])
def test_command_discovery_promotes(text: str) -> None:
    assert _promote({"query_type": "general"}, text)["query_type"] == "admin_command"


@pytest.mark.unit
@pytest.mark.parametrize(
    "text",
    [
        "good morning",
        "assign student alice to teacher bob",
        "remove module bio-101 from student1",
    ],
)
def test_unrelated_input_not_promoted(text: str) -> None:
    assert _promote({"query_type": "general"}, text)["query_type"] == "general"


@pytest.mark.unit
def test_non_general_query_type_not_overridden() -> None:
    ev = _promote({"query_type": "status_query"}, "list all users")
    assert ev["query_type"] == "status_query"
