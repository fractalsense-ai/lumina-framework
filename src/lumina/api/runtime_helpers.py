"""Runtime-driven helpers: contract rendering, turn interpretation, tool invocation.

See also:
    docs/7-concepts/domain-adapter-pattern.md
    docs/7-concepts/slm-compute-distribution.md
"""

from __future__ import annotations

import functools
import inspect
from typing import Any

from lumina.api.llm import call_llm
from lumina.api.utils.templates import render_template_value
from lumina.core.slm import SLM_TURN_MAX_TOKENS, TaskWeight, call_slm, classify_task_weight, slm_available


def render_contract_response(
    prompt_contract: dict[str, Any],
    runtime: dict[str, Any],
) -> str:
    """Deterministic fallback driven by domain runtime config templates."""
    prompt_type = str(prompt_contract.get("prompt_type", "default"))
    task_id = str(prompt_contract.get("task_id", "task"))

    templates = runtime["deterministic_templates"]
    template = templates.get(prompt_type) or templates.get("default") or "Continue with {task_id}."
    try:
        return template.format(task_id=task_id, prompt_type=prompt_type)
    except KeyError:
        return template


def interpret_turn_input(
    input_text: str,
    task_context: dict[str, Any],
    runtime: dict[str, Any],
    slm_weight_overrides: dict[str, str] | None = None,
) -> dict[str, Any]:
    interpreter = runtime["turn_interpreter_fn"]
    _overrides = slm_weight_overrides or {}
    _use_slm = (
        bool(_overrides)
        and slm_available()
        and classify_task_weight("turn_interpretation", _overrides) == TaskWeight.LOW
    )
    _call_fn = (
        functools.partial(call_slm, max_tokens=SLM_TURN_MAX_TOKENS)
        if _use_slm
        else call_llm
    )
    kwargs: dict[str, Any] = {
        "call_llm": _call_fn,
        "input_text": input_text,
        "task_context": task_context,
        "prompt_text": runtime["turn_interpretation_prompt"],
        "default_fields": runtime["turn_input_defaults"],
        "tool_fns": runtime.get("tool_fns"),
    }
    _interp_sig = inspect.signature(interpreter)
    if "call_slm" in _interp_sig.parameters:
        kwargs["call_slm"] = call_slm
    nlp_fn = runtime.get("nlp_pre_interpreter_fn")
    if nlp_fn is not None and "nlp_pre_interpreter_fn" in _interp_sig.parameters:
        kwargs["nlp_pre_interpreter_fn"] = nlp_fn
    try:
        return interpreter(**kwargs)
    except Exception as _exc:
        if _use_slm:
            import logging as _log
            _log.getLogger("lumina-api").warning(
                "SLM turn interpretation failed (%s: %s), retrying with LLM",
                type(_exc).__name__, _exc,
            )
            kwargs["call_llm"] = call_llm
            return interpreter(**kwargs)
        raise


def invoke_runtime_tool(tool_id: str, payload: dict[str, Any], runtime: dict[str, Any]) -> dict[str, Any]:
    tool_fns: dict[str, Any] = runtime.get("tool_fns") or {}
    tool_fn = tool_fns.get(tool_id)
    if tool_fn is None:
        raise RuntimeError(f"Unknown tool adapter: {tool_id}")
    result = tool_fn(payload)
    if not isinstance(result, dict):
        raise RuntimeError(f"Tool adapter '{tool_id}' must return a dict result")
    return result


def apply_tool_call_policy(
    resolved_action: str,
    prompt_contract: dict[str, Any],
    turn_data: dict[str, Any],
    task_spec: dict[str, Any],
    runtime: dict[str, Any],
) -> list[dict[str, Any]]:
    policies: dict[str, Any] = runtime.get("tool_call_policies") or {}
    entries = policies.get(resolved_action) or []
    if not isinstance(entries, list):
        return []

    context = {
        "action": resolved_action,
        "prompt_contract": prompt_contract,
        "turn_data": turn_data,
        "task_spec": task_spec,
    }

    results: list[dict[str, Any]] = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        tool_id = entry.get("tool_id")
        if not isinstance(tool_id, str) or not tool_id:
            continue
        payload = render_template_value(entry.get("payload") or {}, context)
        if not isinstance(payload, dict):
            payload = {}
        tool_result = invoke_runtime_tool(tool_id, payload, runtime)
        results.append({"tool_id": tool_id, "payload": payload, "result": tool_result})
    return results
