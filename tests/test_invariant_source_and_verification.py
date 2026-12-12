"""Tests for the inspection pipeline invariant source.

Bug 1: processing.py was loading invariants from runtime["domain"] (the default
       fallback physics) instead of domain_physics (the module-specific physics
       from the orchestrator). This meant module-level invariants were silently
       skipped by the inspection gate.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
_PACK_RUNTIME_CONFIGS = sorted((REPO / "model-packs").glob("*/cfg/runtime-config.yaml"))


# ── Inspection gate must not block orchestrator-grade invariants ───────


class TestInspectionGateDoesNotBlockStandingOrders:
    """The InspectionPipeline must approve turns where the only critical
    failures come from invariants that have standing_order_on_violation.

    Those invariants are handled by ActorResolver — if the inspection gate
    denies them, the actor gets locked out on their first wrong answer.
    """

    def test_critical_with_standing_order_is_approved(self):
        """Simulates the exact scenario: substitution_check=false triggers
        solution_verifies (critical), but since it has a standing order,
        the inspection pipeline should NOT see it at all."""
        from lumina.middleware.pipeline import InspectionPipeline

        # This invariant has a standing_order — it should be filtered OUT
        # before reaching the pipeline.
        orchestrator_invariant = {
            "id": "solution_verifies",
            "check": "substitution_check",
            "severity": "critical",
            "standing_order_on_violation": "request_verification_retry",
        }

        # Filter the same way processing.py does
        all_invariants = [orchestrator_invariant]
        inspection_invariants = [
            inv for inv in all_invariants
            if not inv.get("standing_order_on_violation")
        ]

        pipe = InspectionPipeline(invariants=inspection_invariants)
        result = pipe.run({"substitution_check": False})
        assert result.approved is True, (
            "Orchestrator-grade invariants must be filtered out; "
            "the inspection gate should not deny this turn"
        )

    def test_critical_without_standing_order_is_denied(self):
        """A pure-validation invariant (no standing order) with critical
        severity SHOULD still cause denial."""
        from lumina.middleware.pipeline import InspectionPipeline

        validation_invariant = {
            "id": "input_safe",
            "check": "safe_input",
            "severity": "critical",
            # No standing_order_on_violation — this is inspection-grade
        }

        pipe = InspectionPipeline(invariants=[validation_invariant])
        result = pipe.run({"safe_input": False})
        assert result.approved is False


# ── Bug 1 regression: inspection pipeline invariant source ─────────────


class TestInvariantSourceUsesModulePhysics:
    """Verify that the inspection pipeline receives module-specific invariants
    (not the default-domain list) AND that orchestrator-grade invariants are
    filtered out so the inspection gate does not deny ordinary turns.
    """

    def test_processing_uses_domain_physics_for_invariants(self):
        """Invariants must be sourced from domain_physics (module-specific),
        not from runtime.get('domain') (default fallback)."""
        src = (REPO / "src" / "lumina" / "api" / "processing.py").read_text(encoding="utf-8")

        assert 'domain_physics.get("invariants"' in src, (
            "processing.py must load invariants from domain_physics "
            "(module-specific), not from runtime.get('domain') (default fallback)"
        )

        # Make sure the old buggy pattern is gone
        assert '(runtime.get("domain") or {}).get("invariants"' not in src, (
            "The old buggy invariant source (runtime['domain']) must be removed"
        )

    def test_orchestrator_invariants_excluded_from_inspection_gate(self):
        """Invariants with standing_order_on_violation must NOT be passed to
        the InspectionPipeline — they are handled by ActorResolver.resolve().
        Passing them to the inspection gate causes false denials on normal
        turns (e.g. a missed verification step locks the session)."""
        src = (REPO / "src" / "lumina" / "api" / "processing.py").read_text(encoding="utf-8")

        assert "standing_order_on_violation" in src, (
            "processing.py must filter out orchestrator-grade invariants "
            "(those with standing_order_on_violation) before passing to "
            "the InspectionPipeline"
        )


# ── Action-prompt-type map completeness ────────────────────────────────


class TestActionPromptTypeMapCompleteness:
    """Ensure standing-order-driven actions that map to a prompt_type
    also have a deterministic template entry.

    Only checks actions that originate from invariant violations
    (standing_order_on_violation), since those are the ones the actor
    hits when the system needs to redirect behaviour.
    """

    @pytest.mark.parametrize("cfg_path", _PACK_RUNTIME_CONFIGS, ids=lambda p: p.parents[1].name)
    def test_standing_order_prompt_types_have_templates(self, cfg_path):
        """Every standing-order action that maps to a prompt_type must have
        a deterministic template so the fallback path gives a meaningful
        instruction — not the generic 'Continue with {task_id}'."""
        raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
        runtime = raw.get("runtime", raw)
        action_map = runtime.get("action_prompt_type_map", {})
        templates = runtime.get("deterministic_templates", {})
        tool_policies = runtime.get("tool_call_policies", {})
        # Standing-order-driven actions are those with tool_call_policies entries
        # or whose names start with 'request_' / 'hint_' / 'trigger_'.
        so_prefixes = ("request_", "hint_", "trigger_")
        so_actions = set(tool_policies.keys())
        for action in action_map:
            if any(action.startswith(p) for p in so_prefixes):
                so_actions.add(action)
        missing = []
        for action in so_actions:
            prompt_type = action_map.get(action)
            if prompt_type and prompt_type not in templates:
                missing.append(f"{action} -> {prompt_type}")
        assert not missing, (
            f"These standing-order action->prompt_type mappings lack "
            f"deterministic templates: {missing}"
        )
