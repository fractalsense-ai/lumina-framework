"""Signal-decomposition framework with a pack-declared custom signal.

Proves the instrument-vs-reactions principle without depending on any
vertical pack: the same daemon task (``rhythm_fft_analysis``) and the same
``lumina.signals`` math that drive SVA monitoring also process an arbitrary
signal declared in a pack's ``signals`` block.

1. Baselines are keyed by the pack-declared signal name (no SVA bias).
2. ``record_path`` extraction works for non-SVA signal names, chronic drift
   produces proposals keyed by that name, and per-signal
   ``message_overrides`` are honored with ``{label}`` substitution.
3. Persisted advisories conform to the spectral advisory schema.
"""

from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest

from lumina.daemon.tasks import get_task
from lumina.signals import (
    SignalBaseline,
    SignalSample,
    update_baseline,
    update_spectral_history,
)


REPO_ROOT = Path(__file__).resolve().parents[1]

FIXTURE_PHYSICS: dict[str, Any] = {
    "id": "domain/fixture/signals/v1",
    "version": "1.0.0",
    "signals": {
        "probe_level": {
            "label": "probe level",
            "units": "units",
            "range": [3.0, 10.0],
            "record_path": "sensors.probe.level",
            "advisory_priority": 0,
            "advisory_ttl_seconds": 172800,
            "bands": {
                "dc_drift": {"window_days": [10, 90]},
                "circaseptan": {"window_days": [5, 9]},
            },
            "message_overrides": {
                "dc_drift,negative": "{label} has been trending down over the past several weeks.",
                "circaseptan,*": "Weekly oscillation on {label} has shifted noticeably; check the calibration schedule.",
            },
        },
    },
}


# ── Mock persistence (mirrors the pattern from test_daemon_rhythm_fft.py) ──


class _MockPersistence:
    def __init__(self, profiles: dict[str, dict], records: list[dict]):
        self._profiles = profiles
        self._records = records

    def list_users(self) -> list[dict[str, Any]]:
        return [{"user_id": uid} for uid in self._profiles]

    def list_profiles(self, user_id: str) -> list[str]:
        return list(self._profiles.get(user_id, {}).keys())

    def load_profile(self, user_id: str, domain_key: str):
        return self._profiles.get(user_id, {}).get(domain_key)

    def save_profile(self, user_id: str, domain_key: str, data: dict[str, Any]) -> None:
        self._profiles.setdefault(user_id, {})[domain_key] = data

    def query_log_records(
        self,
        record_type: str | None = None,
        domain_id: str | None = None,
        limit: int = 100,
        **_kw: Any,
    ) -> list[dict[str, Any]]:
        out = self._records
        if record_type:
            out = [r for r in out if r.get("record_type") == record_type]
        return out[:limit]


# ── Helpers ───────────────────────────────────────────────────


def _fixture_physics() -> dict[str, Any]:
    return json.loads(json.dumps(FIXTURE_PHYSICS))


def _make_sensor_trace(
    actor_id: str,
    ts: datetime,
    *,
    level: float,
) -> dict[str, Any]:
    """Build a TraceEvent shaped like a sensor sweep."""
    return {
        "record_type": "TraceEvent",
        "actor_id": actor_id,
        "timestamp_utc": ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "event_type": "sensor_sweep",
        "sensors": {
            "probe": {
                "level": level,
                            },
        },
    }


def _seed_probe_history(stable_dc: float = 6.7, runs: int = 8) -> dict[str, Any]:
    """Pre-seed a mature spectral history for probe_level around `stable_dc`."""
    hist: dict[str, Any] = {}
    for i in range(runs):
        sig = {
            "dc_drift": stable_dc + (0.01 if i % 2 else -0.01),
            "circaseptan": 0.05,
            "noise_floor": 0.04,
            "dc_direction": 1,
        }
        hist = update_spectral_history(hist, sig)
    return hist


# ─────────────────────────────────────────────────────────────
# 1. Fixture physics declares the framework's signals block
# ─────────────────────────────────────────────────────────────


class TestFixturePhysicsDeclaresSignals:

    def test_each_signal_has_record_path_and_label(self):
        for name, sdef in _fixture_physics()["signals"].items():
            assert isinstance(sdef.get("label"), str) and sdef["label"], name
            assert isinstance(sdef.get("record_path"), str), name


# ─────────────────────────────────────────────────────────────
# 2. Framework baselines are keyed by the pack-declared signal name
# ─────────────────────────────────────────────────────────────


class TestBaselineKeyedByDeclaredSignal:

    def test_baseline_keyed_by_custom_signal_name(self):
        samples = [
            SignalSample(name="probe_level", value=6.7, ts="2026-04-01T08:00:00Z"),
            SignalSample(name="probe_level", value=6.6, ts="2026-04-02T08:00:00Z"),
        ]
        baseline = SignalBaseline()
        for s in samples:
            baseline = update_baseline(baseline, s, range_lo=3.0, range_hi=10.0)

        assert "probe_level" in baseline.per_signal
        assert "valence" not in baseline.per_signal
        assert "salience" not in baseline.per_signal


# ─────────────────────────────────────────────────────────────
# 3. End-to-end: chronic drift on a custom signal produces an advisory
# ─────────────────────────────────────────────────────────────


class TestChronicDriftEndToEnd:

    def test_chronic_custom_signal_drift_emits_proposal_with_signal_name(self):
        task = get_task("rhythm_fft_analysis")

        actor = "unit_alpha"
        domain_key = "fixture"
        profile = {
            "subject_id": actor,
            "learning_state": {
                "signal_baselines": {
                    "spectral_history": {
                        "probe_level": _seed_probe_history(stable_dc=6.7),
                    },
                },
            },
        }
        profiles = {actor: {domain_key: profile}}

        # 60 days of sensor sweeps. First 46 days hover around 6.7;
        # last 14 days slide down toward 5.5 → chronic dc_drift
        # negative on probe_level.
        now = datetime(2026, 4, 30, 12, 0, 0, tzinfo=timezone.utc)
        records: list[dict] = []
        for d in range(60):
            ts = now - timedelta(days=59 - d)
            if d < 46:
                level = 6.7 + 0.05 * math.sin(2 * math.pi * d / 7.0)
            else:
                level = 6.7 - 1.2 * (d - 45) / 14.0
            for hour_offset in (0, 6, 12):
                records.append(
                    _make_sensor_trace(actor, ts + timedelta(hours=hour_offset),
                                      level=level))

        persistence = _MockPersistence(profiles, records)
        physics = _fixture_physics()

        result = task("fixture", physics, persistence=persistence)

        assert result.success, f"task failed: {result.error}"
        assert result.metadata["profiles_analyzed"] == 1
        # Framework iterates whichever signals the domain declared
        signals_run = result.metadata["signals_run"]
        assert "probe_level" in signals_run

        # Find chronic drift proposals for probe_level (any band — the
        # spectral detector decides which bands trip; this test only
        # asserts that the framework writes per-signal proposals keyed
        # by the pack-declared name, NOT that any one specific
        # band fires for this synthetic data).
        chronic = [
            p for p in result.proposals
            if p.proposal_type == "chronic_spectral_drift"
            and p.detail.get("signal") == "probe_level"
        ]
        assert chronic, (
            f"expected at least one chronic_spectral_drift proposal for "
            f"probe_level; got proposals: "
            f"{[(p.proposal_type, p.detail.get('signal'), p.detail.get('band')) for p in result.proposals]}")
        # Direction is either +1 or -1 (int from spectral.py)
        assert chronic[0].detail["direction"] in (1, -1)
        assert chronic[0].detail["user_id"] == actor

    def test_advisory_persisted_uses_per_signal_message_override(self):
        """The fixture physics declares a circaseptan,* override for
        probe_level; verify it lands in the persisted advisory message
        (with the {label} substitution applied)."""
        task = get_task("rhythm_fft_analysis")
        actor = "unit_beta"
        domain_key = "fixture"
        profile = {
            "subject_id": actor,
            "learning_state": {
                "signal_baselines": {
                    "spectral_history": {
                        "probe_level": _seed_probe_history(stable_dc=6.7),
                    },
                },
            },
        }
        profiles = {actor: {domain_key: profile}}

        now = datetime(2026, 4, 30, 12, 0, 0, tzinfo=timezone.utc)
        records: list[dict] = []
        for d in range(60):
            ts = now - timedelta(days=59 - d)
            if d < 46:
                level = 6.7
            else:
                level = 6.7 - 1.2 * (d - 45) / 14.0
            for hour_offset in (0, 6, 12):
                records.append(
                    _make_sensor_trace(actor, ts + timedelta(hours=hour_offset),
                                      level=level))

        persistence = _MockPersistence(profiles, records)
        physics = _fixture_physics()

        result = task("fixture", physics, persistence=persistence)
        assert result.success

        saved = persistence.load_profile(actor, domain_key)
        advisories = saved["learning_state"].get("spectral_advisories", [])
        # Find the probe_level/circaseptan advisory (any direction — wildcard override)
        probe_circaseptan = [
            a for a in advisories
            if a.get("signal") == "probe_level" and a.get("band") == "circaseptan"
        ]
        assert probe_circaseptan, (
            f"expected a probe_level circaseptan advisory; got: {advisories}")
        msg = probe_circaseptan[0]["message"]
        # Override template substitutes {label} → "probe level"
        assert "probe level" in msg
        # Override-specific phrase (not the framework default)
        assert "calibration" in msg.lower(), (
            f"expected the per-signal override message text, got: {msg!r}")


# ─────────────────────────────────────────────────────────────
# 4. Conformance — persisted advisory matches the formal schema
# ─────────────────────────────────────────────────────────────


class TestAdvisoryConformsToSchema:

    def test_advisory_entry_conforms_to_spectral_advisory_schema(self):
        try:
            import jsonschema  # type: ignore
        except ImportError:
            pytest.skip("jsonschema not installed in this env")

        schema_path = REPO_ROOT / "standards" / "spectral-advisory-schema-v1.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))

        task = get_task("rhythm_fft_analysis")
        actor = "unit_gamma"
        domain_key = "fixture"
        profile = {
            "subject_id": actor,
            "learning_state": {
                "signal_baselines": {
                    "spectral_history": {
                        "probe_level": _seed_probe_history(stable_dc=6.7),
                    },
                },
            },
        }
        profiles = {actor: {domain_key: profile}}

        now = datetime(2026, 4, 30, 12, 0, 0, tzinfo=timezone.utc)
        records: list[dict] = []
        for d in range(60):
            ts = now - timedelta(days=59 - d)
            level = 6.7 if d < 46 else 6.7 - 1.2 * (d - 45) / 14.0
            for hour_offset in (0, 6, 12):
                records.append(
                    _make_sensor_trace(actor, ts + timedelta(hours=hour_offset),
                                      level=level))

        persistence = _MockPersistence(profiles, records)
        physics = _fixture_physics()
        result = task("fixture", physics, persistence=persistence)
        assert result.success

        saved = persistence.load_profile(actor, domain_key)
        advisories = saved["learning_state"].get("spectral_advisories", [])
        assert advisories, "no advisories produced"
        for adv in advisories:
            jsonschema.validate(adv, schema)
