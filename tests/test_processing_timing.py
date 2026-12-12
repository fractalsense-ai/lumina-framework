"""Processing-pipeline timing tests.

Verifies that:
1. response_latency_sec is set from the pre-SLM request-arrival snapshot
   (it does NOT grow by however long the inbound SLM call took).
2. The pack-declared post-turn timer hook runs after the outgoing LLM response
   is built, so task_presented_at reflects presentation time.
"""
from __future__ import annotations

import time
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock, patch

_timer_clock = SimpleNamespace(time=time.time)


def _reset_timer(*, session, resolved_action, new_task_presented, **_kw) -> None:
    """Minimal pack-style timer hook: reset presentation time on new tasks."""
    if resolved_action == "task_presentation" or new_task_presented:
        session["task_presented_at"] = _timer_clock.time()


class TestProcessingTimingCapture:
    """response_latency_sec is captured before SLM calls; presented_at reset after LLM."""

    def _make_session(self, presented_at: float) -> dict[str, Any]:
        """Return a minimal legacy-shaped session dict."""
        mock_orch = MagicMock()
        mock_orch.state = SimpleNamespace()
        mock_orch.last_domain_lib_decision = {}
        mock_orch.process_turn.return_value = (
            {
                "prompt_type": "task_complete",
                "model_pack_id": "test",
                "model_pack_version": "1",
                "task_id": "t1",
                "task_nominal_difficulty": 0.2,
                "skills_targeted": [],
                "theme": None,
                "standing_order_trigger": None,
                "references": [],
                "grounded": True,
            },
            "task_complete",
        )
        mock_orch.log_records = []
        mock_orch.get_standing_order_attempts.return_value = {}
        mock_orch.append_provenance_trace.return_value = None
        return {
            "orchestrator": mock_orch,
            "task_spec": {"task_id": "t1", "nominal_difficulty": 0.2, "skills_required": []},
            "current_task": {},
            "turn_count": 0,
            "domain_id": "test",
            "task_presented_at": presented_at,
        }

    def _make_runtime(self) -> dict[str, Any]:
        return {
            "system_prompt": "sys",
            "domain": {"id": "test", "version": "1", "glossary": []},
            "runtime_provenance": {},
            "turn_input_schema": {},
            "turn_input_defaults": {"correctness": "correct", "problem_solved": True},
            "slm_weight_overrides": {},
            "tool_fns": None,
            "action_prompt_type_map": {},
            "deterministic_templates": {},
            "local_only": False,
            "post_turn_timer_fn": _reset_timer,
        }

    def test_response_latency_sec_sampled_before_slm(self):
        """response_latency_sec must not include time spent in inbound SLM call."""
        # Simulate: problem presented 10 s before request arrived, SLM takes 60 s.
        SLM_LATENCY = 60.0
        STUDENT_ELAPSED = 10.0
        t_presented = 1_000_000.0
        t_arrived = t_presented + STUDENT_ELAPSED

        # clock: presented_at | +10s arrived | +60s after-SLM | +1s after-LLM
        clock_calls = iter([
            t_arrived,             # time.time() captured at request arrival
            t_arrived + SLM_LATENCY,       # time.time() inside SLM (not used for latency)
            t_arrived + SLM_LATENCY + 1.0,  # time.time() for presented_at reset
        ])

        from lumina.api import processing as proc

        session = self._make_session(t_presented)
        runtime = self._make_runtime()

        captured_turn_data: dict[str, Any] = {}

        def fake_interpret(input_text, task_context, rt, **kw):
            return {"correctness": "correct", "problem_solved": True, "off_task_ratio": 0.0}

        def fake_slm_ctx(**kw):
            return {}

        def fake_call_llm(**kw):
            return "good job"

        with (
            patch.object(proc, "get_or_create_session", return_value=session),
            patch.object(proc._cfg.DOMAIN_REGISTRY, "get_runtime_context", return_value=runtime),
            patch.object(proc, "detect_glossary_query", return_value=None),
            patch.object(proc, "interpret_turn_input", side_effect=fake_interpret),
            patch.object(proc, "slm_available", return_value=False),
            patch.object(proc, "call_llm", return_value="good job"),
            patch.object(proc, "normalize_turn_data", side_effect=lambda d, _s: d),
            patch.object(proc, "apply_tool_call_policy", return_value=[]),
            patch.object(proc, "strip_latex_delimiters", side_effect=lambda s: s),
            patch("lumina.api.processing.time") as mock_time,
        ):
            mock_time.time.side_effect = list(clock_calls)
            result = proc.process_message("sess-1", "10/10x = 110/10 so x = 11")

        # turn_data is the second positional arg passed to orch.process_turn
        turn_data_passed = session["orchestrator"].process_turn.call_args[0][1]
        assert "response_latency_sec" in turn_data_passed, (
            f"turn_data keys: {list(turn_data_passed.keys())}"
        )
        # Must equal student elapsed (10 s), NOT student_elapsed + SLM latency (70 s)
        assert abs(turn_data_passed["response_latency_sec"] - STUDENT_ELAPSED) < 0.01, (
            f"Expected {STUDENT_ELAPSED}, got {turn_data_passed['response_latency_sec']}"
        )

    def test_task_presented_at_updated_after_llm_on_task_presentation(self):
        """task_presented_at must be set after call_llm completes."""
        T_PRESENTED = 1_000_000.0
        T_ARRIVED = T_PRESENTED + 5.0
        T_AFTER_LLM = T_ARRIVED + 3.0  # after LLM response is built

        call_sequence = iter([T_ARRIVED, T_AFTER_LLM])

        from lumina.api import processing as proc

        session = self._make_session(T_PRESENTED)
        # Make orchestrator return task_presentation action to trigger reset
        session["orchestrator"].process_turn.return_value = (
            {
                "prompt_type": "task_presentation",
                "model_pack_id": "test",
                "model_pack_version": "1",
                "task_id": "t1",
                "task_nominal_difficulty": 0.2,
                "skills_targeted": [],
                "theme": None,
                "standing_order_trigger": None,
                "references": [],
                "grounded": True,
            },
            "task_presentation",
        )
        runtime = self._make_runtime()

        with (
            patch.object(proc, "get_or_create_session", return_value=session),
            patch.object(proc._cfg.DOMAIN_REGISTRY, "get_runtime_context", return_value=runtime),
            patch.object(proc, "detect_glossary_query", return_value=None),
            patch.object(proc, "interpret_turn_input",
                         return_value={"correctness": "correct", "problem_solved": False,
                                       "off_task_ratio": 0.0}),
            patch.object(proc, "slm_available", return_value=False),
            patch.object(proc, "call_llm", return_value="Here is your next problem"),
            patch.object(proc, "normalize_turn_data", side_effect=lambda d, _s: d),
            patch.object(proc, "apply_tool_call_policy", return_value=[]),
            patch.object(proc, "strip_latex_delimiters", side_effect=lambda s: s),
            patch("lumina.api.processing.time") as mock_time,
            patch.object(_timer_clock, "time") as mock_hook_time,
        ):
            mock_time.time.side_effect = list(call_sequence)
            mock_hook_time.side_effect = [T_AFTER_LLM]
            proc.process_message("sess-2", "let's go")

        # presented_at must be T_AFTER_LLM (after the response was built)
        assert abs(session["task_presented_at"] - T_AFTER_LLM) < 0.01, (
            f"Expected {T_AFTER_LLM}, got {session['task_presented_at']}"
        )
        assert session["task_presented_at"] > T_ARRIVED
