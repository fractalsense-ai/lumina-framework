"""Tests for the multi-task turn interpreter.

Covers:
  - turn-task-graph-schema-v1.json validity and example conformance
  - processing.py graph walk integration (secondary task dispatch)
  - pending_tasks carry-forward for blocked nodes
  - degenerate case: one-node graph is equivalent to single-task path
"""

from __future__ import annotations

import functools
import json
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
STANDARDS_DIR = REPO_ROOT / "standards"


# ════════════════════════════════════════════════════════════
# 1. Schema file structure
# ════════════════════════════════════════════════════════════

@pytest.mark.unit
class TestTurnTaskGraphSchema:
    """The turn-task-graph-schema-v1.json must exist, parse, and validate examples."""

    @pytest.fixture(autouse=True)
    def _load_schema(self):
        schema_path = STANDARDS_DIR / "turn-task-graph-schema-v1.json"
        assert schema_path.is_file(), f"Schema not found: {schema_path}"
        self.schema = json.loads(schema_path.read_text(encoding="utf-8"))

    def test_schema_has_required_root_field(self):
        assert "tasks" in self.schema.get("required", [])

    def test_schema_tasks_is_array(self):
        tasks_prop = self.schema["properties"]["tasks"]
        assert tasks_prop["type"] == "array"

    def test_schema_task_node_has_required_fields(self):
        node_schema = self.schema["properties"]["tasks"]["items"]
        required = set(node_schema.get("required", []))
        assert {"task_id", "intent", "status", "blocked_by", "turn_data"} <= required

    def test_schema_status_enum_contains_expected_values(self):
        node_schema = self.schema["properties"]["tasks"]["items"]
        status_enum = set(node_schema["properties"]["status"]["enum"])
        assert {"pending", "in_progress", "completed", "abandoned", "blocked"} <= status_enum

    def test_examples_are_valid_shape(self):
        """Each example in the schema must conform to the graph shape."""
        for example in self.schema.get("examples", []):
            assert isinstance(example.get("tasks"), list)
            assert len(example["tasks"]) >= 1
            for task in example["tasks"]:
                assert "task_id" in task
                assert "intent" in task
                assert "status" in task
                assert "blocked_by" in task
                assert "turn_data" in task

    def test_two_node_example_has_blocking_edge(self):
        two_node = next(
            (e for e in self.schema.get("examples", []) if len(e.get("tasks", [])) == 2),
            None,
        )
        assert two_node is not None, "No two-node example in schema"
        blocked_task = next(
            (t for t in two_node["tasks"] if t.get("blocked_by")), None
        )
        assert blocked_task is not None, "Two-node example should have a blocked task"
        assert blocked_task["blocked_by"] == [1]


# ════════════════════════════════════════════════════════════
# 5. processing.py graph walk integration
# ════════════════════════════════════════════════════════════

@pytest.mark.unit
class TestProcessingGraphWalk:
    """Integration tests for the multi-task graph walk in processing.py."""

    def _make_orch(self, action: str = "task_presentation"):
        mock_orch = MagicMock()
        mock_orch.state = {"turn_count": 0}
        mock_orch.process_turn.return_value = (
            {"action": action, "prompt_type": action},
            action,
        )
        mock_orch.log_records = []
        mock_orch.get_standing_order_attempts.return_value = {}
        mock_orch.last_invariant_results = []
        mock_orch.last_domain_lib_decision = {}
        return mock_orch

    def _make_session(self, orch=None, module_key="domain/asst/conversation/v1"):
        if orch is None:
            orch = self._make_orch()
        return {
            "orchestrator": orch,
            "task_spec": {"task_id": "task-1"},
            "current_task": {},
            "turn_count": 0,
            "module_key": module_key,
            "session_id": "test-sess",
            "domain_id": "acme",
            "user": {"sub": "u1"},
            "holodeck": False,
            "consent": True,
        }

    def _make_runtime(self):
        return {
            "turn_interpreter_fn": MagicMock(return_value={"intent_type": "general", "task_status": "n/a"}),
            "multi_task_turn_interpreter_fn": None,
            "nlp_pre_interpreter_fn": None,
            "turn_interpretation_prompt": "PROMPT",
            "multi_task_interpretation_prompt": None,
            "turn_input_schema": {},
            "turn_input_defaults": {
                "intent_type": "general",
                "task_status": "n/a",
                "tool_call_requested": False,
                "off_task_ratio": 0.0,
                "response_latency_sec": 5.0,
                "satisfaction_signal": "unknown",
            },
            "action_prompt_type_map": {},
            "deterministic_templates": {},
            "tool_call_policies": {},
            "slm_weight_overrides": {},
            "system_prompt": "SYS",
            "domain": {"id": "acme", "physics": {}},
            "module_id": "acme",
            "runtime_provenance": {},
            "state_builder_fn": MagicMock(return_value={}),
            "domain_step_fn": MagicMock(return_value=({}, {})),
            "domain_step_params": {},
            "default_task_spec": {"task_id": "task-1"},
            "pre_turn_checks": [],
            "local_only": False,
            "module_map": {},
            "tool_fns": {},
            "ui_manifest": None,
            "ui_plugin": None,
            "api_route_defs": [],
        }

    def test_secondary_task_orch_process_turn_called(self):
        """With a 2-node graph (1 primary, 1 unblocked secondary), process_turn called twice."""
        from lumina.api import processing as proc

        orch = self._make_orch()
        session = self._make_session(orch)
        runtime = self._make_runtime()

        two_task_graph = {
            "tasks": [
                {"task_id": 1, "intent": "weather", "status": "pending", "blocked_by": [],
                 "turn_data": {"intent_type": "weather", "task_status": "open", "tool_call_requested": True}},
                {"task_id": 2, "intent": "creative", "status": "pending", "blocked_by": [],
                 "turn_data": {"intent_type": "creative", "task_status": "open", "tool_call_requested": False}},
            ]
        }

        with (
            patch.object(proc, "get_or_create_session", return_value=session),
            patch.object(proc._cfg, "DOMAIN_REGISTRY", MagicMock(**{"get_runtime_context.return_value": runtime})),
            patch.object(proc._cfg, "PERSISTENCE", MagicMock()),
            patch.object(proc, "detect_glossary_query", return_value=None),
            patch.object(proc, "slm_available", return_value=False),
            patch.object(proc, "normalize_turn_data", side_effect=lambda d, _s: d),
            patch.object(proc, "interpret_turn_input", return_value=two_task_graph),
            patch.object(proc, "apply_tool_call_policy", return_value=[]),
            patch.object(proc, "build_escalation_content", return_value=(False, None)),
            patch.object(proc, "build_command_content", return_value=None),
            patch.object(proc, "assemble_llm_payload", return_value={}),
            patch.object(proc, "strip_latex_delimiters", side_effect=lambda s: s),
            patch.object(proc, "call_llm", return_value="OK"),
            patch("lumina.api.processing._session_containers", {}),
            patch("lumina.api.processing._persist_session_container"),
        ):
            proc.process_message("sess-mt", "weather poem", deterministic_response=False)

        # Two unblocked tasks → process_turn called twice (primary + secondary)
        assert orch.process_turn.call_count == 2

    def test_blocked_task_deferred_to_pending_tasks(self):
        """A task with blocked_by=[1] must be stored in orch.state['pending_tasks']."""
        from lumina.api import processing as proc

        orch = self._make_orch()
        orch.state = {"turn_count": 0}
        session = self._make_session(orch)
        runtime = self._make_runtime()

        two_task_graph_with_dep = {
            "tasks": [
                {"task_id": 1, "intent": "weather", "status": "pending", "blocked_by": [],
                 "turn_data": {"intent_type": "weather", "task_status": "open", "tool_call_requested": True}},
                {"task_id": 2, "intent": "planning", "status": "pending", "blocked_by": [1],
                 "turn_data": {"intent_type": "planning", "task_status": "open", "tool_call_requested": False}},
            ]
        }

        with (
            patch.object(proc, "get_or_create_session", return_value=session),
            patch.object(proc._cfg, "DOMAIN_REGISTRY", MagicMock(**{"get_runtime_context.return_value": runtime})),
            patch.object(proc._cfg, "PERSISTENCE", MagicMock()),
            patch.object(proc, "detect_glossary_query", return_value=None),
            patch.object(proc, "slm_available", return_value=False),
            patch.object(proc, "normalize_turn_data", side_effect=lambda d, _s: d),
            patch.object(proc, "interpret_turn_input", return_value=two_task_graph_with_dep),
            patch.object(proc, "apply_tool_call_policy", return_value=[]),
            patch.object(proc, "build_escalation_content", return_value=(False, None)),
            patch.object(proc, "build_command_content", return_value=None),
            patch.object(proc, "assemble_llm_payload", return_value={}),
            patch.object(proc, "strip_latex_delimiters", side_effect=lambda s: s),
            patch.object(proc, "call_llm", return_value="OK"),
            patch("lumina.api.processing._session_containers", {}),
            patch("lumina.api.processing._persist_session_container"),
        ):
            proc.process_message("sess-blocked", "weather trip", deterministic_response=False)

        # Primary task processed; blocked secondary deferred
        assert orch.process_turn.call_count == 1
        assert isinstance(orch.state, dict)
        pending = orch.state.get("pending_tasks") or []
        assert len(pending) == 1
        assert pending[0]["task_id"] == 2
        assert pending[0]["intent"] == "planning"

    def test_degenerate_one_node_graph_calls_process_turn_once(self):
        """A one-node graph (degenerate case) must call process_turn exactly once."""
        from lumina.api import processing as proc

        orch = self._make_orch()
        session = self._make_session(orch)
        runtime = self._make_runtime()

        one_task_graph = {
            "tasks": [
                {"task_id": 1, "intent": "weather", "status": "pending", "blocked_by": [],
                 "turn_data": {"intent_type": "weather", "task_status": "open", "tool_call_requested": True}},
            ]
        }

        with (
            patch.object(proc, "get_or_create_session", return_value=session),
            patch.object(proc._cfg, "DOMAIN_REGISTRY", MagicMock(**{"get_runtime_context.return_value": runtime})),
            patch.object(proc._cfg, "PERSISTENCE", MagicMock()),
            patch.object(proc, "detect_glossary_query", return_value=None),
            patch.object(proc, "slm_available", return_value=False),
            patch.object(proc, "normalize_turn_data", side_effect=lambda d, _s: d),
            patch.object(proc, "interpret_turn_input", return_value=one_task_graph),
            patch.object(proc, "apply_tool_call_policy", return_value=[]),
            patch.object(proc, "build_escalation_content", return_value=(False, None)),
            patch.object(proc, "build_command_content", return_value=None),
            patch.object(proc, "assemble_llm_payload", return_value={}),
            patch.object(proc, "strip_latex_delimiters", side_effect=lambda s: s),
            patch.object(proc, "call_llm", return_value="OK"),
            patch("lumina.api.processing._session_containers", {}),
            patch("lumina.api.processing._persist_session_container"),
        ):
            proc.process_message("sess-degen", "just weather", deterministic_response=False)

        assert orch.process_turn.call_count == 1

    def test_flat_turn_data_no_task_graph_still_works(self):
        """Normal single-task path (flat turn_data) must work unchanged (regression)."""
        from lumina.api import processing as proc

        orch = self._make_orch()
        session = self._make_session(orch)
        runtime = self._make_runtime()

        flat_turn_data = {
            "intent_type": "weather",
            "task_status": "open",
            "tool_call_requested": True,
        }

        with (
            patch.object(proc, "get_or_create_session", return_value=session),
            patch.object(proc._cfg, "DOMAIN_REGISTRY", MagicMock(**{"get_runtime_context.return_value": runtime})),
            patch.object(proc._cfg, "PERSISTENCE", MagicMock()),
            patch.object(proc, "detect_glossary_query", return_value=None),
            patch.object(proc, "slm_available", return_value=False),
            patch.object(proc, "normalize_turn_data", side_effect=lambda d, _s: d),
            patch.object(proc, "interpret_turn_input", return_value=flat_turn_data),
            patch.object(proc, "apply_tool_call_policy", return_value=[]),
            patch.object(proc, "build_escalation_content", return_value=(False, None)),
            patch.object(proc, "build_command_content", return_value=None),
            patch.object(proc, "assemble_llm_payload", return_value={}),
            patch.object(proc, "strip_latex_delimiters", side_effect=lambda s: s),
            patch.object(proc, "call_llm", return_value="OK"),
            patch("lumina.api.processing._session_containers", {}),
            patch("lumina.api.processing._persist_session_container"),
        ):
            result = proc.process_message("sess-flat", "weather please", deterministic_response=False)

        # Single-task path: process_turn called once, no pending_tasks
        assert orch.process_turn.call_count == 1
        assert result is not None

    def test_secondary_tool_results_aggregated(self):
        """apply_tool_call_policy called for each unblocked secondary task."""
        from lumina.api import processing as proc

        orch = self._make_orch()
        session = self._make_session(orch)
        runtime = self._make_runtime()

        two_independent_tasks = {
            "tasks": [
                {"task_id": 1, "intent": "weather", "status": "pending", "blocked_by": [],
                 "turn_data": {"intent_type": "weather", "task_status": "open", "tool_call_requested": True}},
                {"task_id": 2, "intent": "search", "status": "pending", "blocked_by": [],
                 "turn_data": {"intent_type": "search", "task_status": "open", "tool_call_requested": True}},
            ]
        }

        mock_tool_policy = MagicMock(side_effect=[
            [{"tool_id": "weather_lookup", "result": "sunny"}],
            [{"tool_id": "web_search", "result": "flights found"}],
        ])

        captured_payload: dict[str, Any] = {}

        def capture_payload(prompt_contract, *args, **kwargs):
            tool_results = args[2] if len(args) > 2 else kwargs.get("tool_results", [])
            captured_payload["tool_results"] = tool_results
            return {}

        with (
            patch.object(proc, "get_or_create_session", return_value=session),
            patch.object(proc._cfg, "DOMAIN_REGISTRY", MagicMock(**{"get_runtime_context.return_value": runtime})),
            patch.object(proc._cfg, "PERSISTENCE", MagicMock()),
            patch.object(proc, "detect_glossary_query", return_value=None),
            patch.object(proc, "slm_available", return_value=False),
            patch.object(proc, "normalize_turn_data", side_effect=lambda d, _s: d),
            patch.object(proc, "interpret_turn_input", return_value=two_independent_tasks),
            patch.object(proc, "apply_tool_call_policy", mock_tool_policy),
            patch.object(proc, "build_escalation_content", return_value=(False, None)),
            patch.object(proc, "build_command_content", return_value=None),
            patch.object(proc, "assemble_llm_payload", side_effect=capture_payload),
            patch.object(proc, "strip_latex_delimiters", side_effect=lambda s: s),
            patch.object(proc, "call_llm", return_value="OK"),
            patch("lumina.api.processing._session_containers", {}),
            patch("lumina.api.processing._persist_session_container"),
        ):
            proc.process_message("sess-agg", "weather and search", deterministic_response=False)

        # apply_tool_call_policy called twice (once per task)
        assert mock_tool_policy.call_count == 2


# ════════════════════════════════════════════════════════════
# 6. runtime_loader wires multi-task keys
# ════════════════════════════════════════════════════════════

@pytest.mark.unit
class TestRuntimeLoaderMultiTaskKeys:
    """runtime_loader.py must populate multi_task_* ctx keys."""

    def test_multi_task_keys_present_when_no_adapter(self):
        """When no multi_task_turn_interpreter adapter is configured,
        ctx keys exist with None values."""
        from lumina.core import runtime_loader

        _dummy_cfg = {
            "runtime": {
                "global_system_prompt_path": "docs/5-standards/global-system-prompt.md",
                "domain_system_prompt_path": "model-packs/template/prompts/domain-persona-v1.md",
                "turn_interpretation_prompt_path": "model-packs/template/domain-lib/reference/turn-interpretation-spec-v1.md",
                "domain_physics_path": "model-packs/template/modules/example-module/domain-physics.json",
                "subject_profile_path": "model-packs/template/profiles/entity.json",
            },
            "adapters": {
                "state_builder": {
                    "module_path": "model-packs/template/controllers/runtime_adapters.py",
                    "callable": "build_initial_state",
                },
                "domain_step": {
                    "module_path": "model-packs/template/controllers/runtime_adapters.py",
                    "callable": "domain_step",
                },
                "turn_interpreter": {
                    "module_path": "model-packs/template/controllers/runtime_adapters.py",
                    "callable": "interpret_turn_input",
                },
                # No multi_task_turn_interpreter
            },
        }

        with patch.object(runtime_loader, "load_runtime_config", return_value=_dummy_cfg):
            ctx = runtime_loader.load_runtime_context(REPO_ROOT, "model-packs/template/cfg/runtime-config.json")

        assert "multi_task_turn_interpreter_fn" in ctx
        assert ctx["multi_task_turn_interpreter_fn"] is None
        assert "multi_task_interpretation_prompt" in ctx


class TestProcessingWeightRouting:
    """Weight-routing: turn_interpretation path uses SLM vs LLM per slm_weight_overrides."""

    # ── Helpers ─────────────────────────────────────────────────────────────

    @staticmethod
    def _make_interpreter_runtime(weight_overrides: dict | None = None):
        """Minimal runtime for interpret_turn_input unit tests."""
        captured: dict[str, Any] = {}

        def _fake_interpreter(**kwargs: Any) -> dict[str, Any]:
            captured["call_llm"] = kwargs.get("call_llm")
            return {"intent_type": "general", "task_status": "n/a"}

        return {
            "turn_interpreter_fn": _fake_interpreter,
            "turn_interpretation_prompt": "PROMPT",
            "turn_input_defaults": {"intent_type": "general", "task_status": "n/a"},
            "tool_fns": {},
            "nlp_pre_interpreter_fn": None,
        }, captured

    @staticmethod
    def _make_proc_runtime(weight_overrides: dict | None = None):
        """Full processing.py runtime with optional slm_weight_overrides."""
        captured: dict[str, Any] = {}

        def _fake_mti(**kwargs: Any) -> dict[str, Any]:
            captured["call_llm"] = kwargs.get("call_llm")
            return {"intent_type": "weather", "task_status": "open", "tool_call_requested": False}

        return {
            "turn_interpreter_fn": MagicMock(return_value={"intent_type": "general", "task_status": "n/a"}),
            "multi_task_turn_interpreter_fn": _fake_mti,
            "nlp_pre_interpreter_fn": MagicMock(
                return_value={"intent_scores": {"weather": 0.8, "planning": 0.7}}
            ),
            "turn_interpretation_prompt": "PROMPT",
            "multi_task_interpretation_prompt": None,
            "turn_input_schema": {},
            "turn_input_defaults": {
                "intent_type": "general",
                "task_status": "n/a",
                "tool_call_requested": False,
                "off_task_ratio": 0.0,
                "response_latency_sec": 5.0,
                "satisfaction_signal": "unknown",
            },
            "action_prompt_type_map": {},
            "deterministic_templates": {},
            "tool_call_policies": {},
            "slm_weight_overrides": weight_overrides or {},
            "system_prompt": "SYS",
            "domain": {"id": "acme", "physics": {}},
            "module_id": "acme",
            "runtime_provenance": {},
            "state_builder_fn": MagicMock(return_value={}),
            "domain_step_fn": MagicMock(return_value=({}, {})),
            "domain_step_params": {},
            "default_task_spec": {"task_id": "task-1"},
            "pre_turn_checks": [],
            "local_only": False,
            "module_map": {},
            "tool_fns": {},
            "ui_manifest": None,
            "ui_plugin": None,
            "api_route_defs": [],
        }, captured

    # ── interpret_turn_input unit tests ─────────────────────────────────────

    def test_interpret_turn_input_uses_slm_when_override_low(self):
        """interpret_turn_input passes call_slm when override is low and SLM is available."""
        from lumina.api import runtime_helpers as rh

        runtime, captured = self._make_interpreter_runtime()
        mock_slm = MagicMock()
        mock_llm = MagicMock()

        with (
            patch.object(rh, "slm_available", return_value=True),
            patch.object(rh, "call_slm", mock_slm),
            patch.object(rh, "call_llm", mock_llm),
        ):
            rh.interpret_turn_input(
                "hello", {}, runtime,
                slm_weight_overrides={"turn_interpretation": "low"},
            )

        assert isinstance(captured["call_llm"], functools.partial)
        assert captured["call_llm"].func is mock_slm

    def test_interpret_turn_input_uses_llm_when_no_override(self):
        """interpret_turn_input passes call_llm when slm_weight_overrides is empty."""
        from lumina.api import runtime_helpers as rh

        runtime, captured = self._make_interpreter_runtime()
        mock_slm = MagicMock()
        mock_llm = MagicMock()

        with (
            patch.object(rh, "slm_available", return_value=True),
            patch.object(rh, "call_slm", mock_slm),
            patch.object(rh, "call_llm", mock_llm),
        ):
            rh.interpret_turn_input(
                "hello", {}, runtime,
                slm_weight_overrides={},
            )

        assert captured["call_llm"] is mock_llm

    def test_interpret_turn_input_falls_back_to_llm_when_slm_unavailable(self):
        """interpret_turn_input uses call_llm even with low override when SLM is unavailable."""
        from lumina.api import runtime_helpers as rh

        runtime, captured = self._make_interpreter_runtime()
        mock_slm = MagicMock()
        mock_llm = MagicMock()

        with (
            patch.object(rh, "slm_available", return_value=False),
            patch.object(rh, "call_slm", mock_slm),
            patch.object(rh, "call_llm", mock_llm),
        ):
            rh.interpret_turn_input(
                "hello", {}, runtime,
                slm_weight_overrides={"turn_interpretation": "low"},
            )

        assert captured["call_llm"] is mock_llm

    # ── Multi-task branch integration test ──────────────────────────────────

    def test_mti_branch_uses_slm_when_override_low(self):
        """Non-local_only multi-task branch passes call_slm when override is low and SLM available."""
        from lumina.api import processing as proc

        runtime, captured = self._make_proc_runtime(
            weight_overrides={"turn_interpretation": "low"}
        )
        orch = MagicMock()
        orch.state = {"turn_count": 0}
        orch.process_turn.return_value = (
            {"action": "general", "prompt_type": "general"},
            "general",
        )
        orch.log_records = []
        orch.get_standing_order_attempts.return_value = {}
        orch.last_invariant_results = []
        orch.last_domain_lib_decision = {}
        session = {
            "orchestrator": orch,
            "task_spec": {"task_id": "task-1"},
            "current_task": {},
            "turn_count": 0,
            "module_key": "domain/asst/conversation/v1",
            "session_id": "test-sess-wr",
            "domain_id": "acme",
            "user": {"sub": "u1"},
            "holodeck": False,
            "consent": True,
        }
        mock_slm = MagicMock(return_value="OK")
        mock_llm = MagicMock(return_value="OK")

        with (
            patch.object(proc, "get_or_create_session", return_value=session),
            patch.object(proc._cfg, "DOMAIN_REGISTRY", MagicMock(**{"get_runtime_context.return_value": runtime})),
            patch.object(proc._cfg, "PERSISTENCE", MagicMock()),
            patch.object(proc, "detect_glossary_query", return_value=None),
            patch.object(proc, "slm_available", return_value=True),
            patch.object(proc, "normalize_turn_data", side_effect=lambda d, _s: d),
            patch.object(proc, "apply_tool_call_policy", return_value=[]),
            patch.object(proc, "build_escalation_content", return_value=(False, None)),
            patch.object(proc, "build_command_content", return_value=None),
            patch.object(proc, "assemble_llm_payload", return_value={}),
            patch.object(proc, "strip_latex_delimiters", side_effect=lambda s: s),
            patch.object(proc, "call_slm", mock_slm),
            patch.object(proc, "call_llm", mock_llm),
            patch("lumina.api.processing._session_containers", {}),
            patch("lumina.api.processing._persist_session_container"),
        ):
            proc.process_message("sess-wr-mti", "weather and trip plan", deterministic_response=False)

        # The _fake_mti should have received a partial wrapping call_slm, not call_llm
        assert isinstance(captured["call_llm"], functools.partial)
        assert captured["call_llm"].func is mock_slm
