"""``_default_current_task``: pack-declared task initializers and fallback."""

from __future__ import annotations

from typing import Any

import pytest

from lumina.api.session import _default_current_task


@pytest.mark.unit
class TestDefaultCurrentTask:

    def test_initializer_receives_module_subsystem_configs(self) -> None:
        captured: dict[str, Any] = {}

        def fake_initializer(task_spec: dict, runtime: dict, *, domain_id: str | None = None) -> dict:
            captured["subsystem_configs"] = (runtime.get("domain") or {}).get("subsystem_configs") or {}
            return {"task_id": "t1", "stage": "stage_1"}

        runtime = {"domain": {"subsystem_configs": {"work_stages": ["stage_1", "stage_2"]}}}

        result = _default_current_task({"nominal_difficulty": 0.5}, runtime, task_initializer_fn=fake_initializer)

        assert result["task_id"] == "t1"
        assert captured["subsystem_configs"]["work_stages"] == ["stage_1", "stage_2"]

    def test_failing_initializer_falls_back_to_task_spec(self) -> None:
        def failing_initializer(task_spec: dict, runtime: dict, *, domain_id: str | None = None) -> dict:
            raise IndexError("no stages configured")

        task_spec = {"task_id": "fallback-task", "nominal_difficulty": 0.5}

        result = _default_current_task(task_spec, {"domain": {"subsystem_configs": {}}}, task_initializer_fn=failing_initializer)

        assert result["task_id"] == "fallback-task"
        assert result["status"] == "in_progress"
