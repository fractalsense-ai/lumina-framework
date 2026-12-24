"""Extended tests for lumina.persistence.filesystem."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest

from lumina.core.profile_config import ProfileContractError
from lumina.persistence.filesystem import FilesystemPersistenceAdapter

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def adapter(tmp_path: Path) -> FilesystemPersistenceAdapter:
    return FilesystemPersistenceAdapter(repo_root=REPO_ROOT, log_dir=tmp_path / "ctl")


# ── save_subject_profile ──────────────────────────────────────────────────────


@pytest.mark.unit
def test_save_subject_profile_creates_file(adapter: FilesystemPersistenceAdapter, tmp_path: Path) -> None:
    profile_path = str(tmp_path / "profiles" / "student.json")
    data = {"student_id": "s1", "mastered": ["algebra"], "level": 3}
    adapter.save_subject_profile(profile_path, data)
    assert Path(profile_path).exists()


@pytest.mark.unit
def test_save_subject_profile_content(adapter: FilesystemPersistenceAdapter, tmp_path: Path) -> None:
    profile_path = str(tmp_path / "profile.json")
    data = {"name": "learner", "score": 90}
    adapter.save_subject_profile(profile_path, data)
    content = json.loads(Path(profile_path).read_text(encoding="utf-8"))
    assert content == data


@pytest.mark.unit
def test_save_subject_profile_rejects_yaml_path(adapter: FilesystemPersistenceAdapter, tmp_path: Path) -> None:
    with pytest.raises(ProfileContractError, match="Expected JSON profile path"):
        adapter.save_subject_profile(str(tmp_path / "profile.yaml"), {"name": "learner"})


@pytest.mark.unit
def test_save_subject_profile_rejects_lossy_json_keys(
    adapter: FilesystemPersistenceAdapter, tmp_path: Path,
) -> None:
    path = tmp_path / "profile.json"
    with pytest.raises(ProfileContractError, match="cannot round-trip through JSON"):
        adapter.save_subject_profile(str(path), {"state": {1: "first", "1": "second"}})
    assert not path.exists()


@pytest.mark.unit
def test_load_subject_profile_rejects_invalid_structure(
    adapter: FilesystemPersistenceAdapter, tmp_path: Path,
) -> None:
    path = tmp_path / "profile.json"
    path.write_text('{"preferences": []}', encoding="utf-8")
    with pytest.raises(ProfileContractError, match="Invalid profile"):
        adapter.load_subject_profile(str(path))


@pytest.mark.unit
def test_load_profile_reports_legacy_yaml(tmp_path: Path) -> None:
    adapter = FilesystemPersistenceAdapter(repo_root=tmp_path, log_dir=tmp_path / "ctl")
    legacy = tmp_path / "data" / "profiles" / "learner-1" / "education.yaml"
    legacy.parent.mkdir(parents=True)
    legacy.write_text("entity_id: learner-1\n", encoding="utf-8")

    with pytest.raises(ProfileContractError, match="migrate-profiles-to-json.py --apply"):
        adapter.load_profile("learner-1", "education")


# ── get_log_ledger_path with domain_id ────────────────────────────────────────


@pytest.mark.unit
def test_get_log_ledger_path_with_domain_id(adapter: FilesystemPersistenceAdapter) -> None:
    path = adapter.get_log_ledger_path("session-1", domain_id="edu")
    assert "session-1" in path
    assert "edu" in path


@pytest.mark.unit
def test_get_log_ledger_path_without_domain_id(adapter: FilesystemPersistenceAdapter) -> None:
    path = adapter.get_log_ledger_path("session-1")
    assert "session-1" in path
    assert path.endswith(".jsonl")


# ── validate_log_chain all sessions ──────────────────────────────────────────


@pytest.mark.unit
def test_validate_log_chain_all_sessions(adapter: FilesystemPersistenceAdapter) -> None:
    for sid in ("s1", "s2"):
        ledger = adapter.get_log_ledger_path(sid)
        r = {"record_type": "TraceEvent", "record_id": f"r-{sid}",
             "prev_record_hash": "genesis", "event_type": "turn"}
        adapter.append_log_record(sid, r, ledger)

    result = adapter.validate_log_chain()
    assert result["scope"] == "all"
    assert result["sessions_checked"] >= 2
    assert "intact" in result


@pytest.mark.unit
def test_validate_log_chain_no_sessions(adapter: FilesystemPersistenceAdapter) -> None:
    result = adapter.validate_log_chain()
    assert result["scope"] == "all"
    # With no ledger files on disk, nothing to check
    assert result["sessions_checked"] == 0


# ── has_policy_commitment ────────────────────────────────────────────────────


@pytest.mark.unit
def test_has_policy_commitment_true(adapter: FilesystemPersistenceAdapter) -> None:
    sid = "s-commit"
    record: dict[str, Any] = {
        "record_type": "CommitmentRecord",
        "record_id": "c1",
        "prev_record_hash": "genesis",
        "subject_id": "domain-123",
        "subject_version": "1.0.0",
        "subject_hash": "abc123hashed",
        "commitment_type": "model_pack_activation",
    }
    adapter.append_log_record(sid, record)
    assert adapter.has_policy_commitment("domain-123", "1.0.0", "abc123hashed") is True


@pytest.mark.unit
def test_has_policy_commitment_false(adapter: FilesystemPersistenceAdapter) -> None:
    assert adapter.has_policy_commitment("nonexistent", "1.0.0", "hash") is False


@pytest.mark.unit
def test_has_policy_commitment_version_none(adapter: FilesystemPersistenceAdapter) -> None:
    sid = "s-commit2"
    record: dict[str, Any] = {
        "record_type": "CommitmentRecord",
        "record_id": "c2",
        "prev_record_hash": "genesis",
        "subject_id": "domain-x",
        "subject_version": "2.0",
        "subject_hash": "deadbeef",
        "commitment_type": "model_pack_activation",
    }
    adapter.append_log_record(sid, record)
    # With version=None, should match any version
    assert adapter.has_policy_commitment("domain-x", None, "deadbeef") is True


# ── has_system_physics_commitment ────────────────────────────────────────────


@pytest.mark.unit
def test_has_system_physics_commitment_false_empty(adapter: FilesystemPersistenceAdapter) -> None:
    assert adapter.has_system_physics_commitment("any_hash") is False


@pytest.mark.unit
def test_has_system_physics_commitment_true(adapter: FilesystemPersistenceAdapter) -> None:
    record: dict[str, Any] = {
        "record_type": "CommitmentRecord",
        "record_id": "sp1",
        "prev_record_hash": "genesis",
        "commitment_type": "system_physics_activation",
        "subject_hash": "physics_hash_abc",
    }
    adapter.append_system_log_record(record)
    assert adapter.has_system_physics_commitment("physics_hash_abc") is True


@pytest.mark.unit
def test_has_system_physics_commitment_wrong_hash(adapter: FilesystemPersistenceAdapter) -> None:
    record: dict[str, Any] = {
        "record_type": "CommitmentRecord",
        "record_id": "sp2",
        "prev_record_hash": "genesis",
        "commitment_type": "system_physics_activation",
        "subject_hash": "physics_hash_abc",
    }
    adapter.append_system_log_record(record)
    assert adapter.has_system_physics_commitment("wrong_hash") is False


# ── update_user_password ──────────────────────────────────────────────────────


@pytest.mark.unit
def test_update_user_password_success(adapter: FilesystemPersistenceAdapter) -> None:
    adapter.create_user("u1", "alice", "old_hash", "user")
    result = adapter.update_user_password("u1", "new_hash")
    assert result is True
    user = adapter.get_user("u1")
    assert user is not None
    assert user["password_hash"] == "new_hash"


@pytest.mark.unit
def test_update_user_password_not_found(adapter: FilesystemPersistenceAdapter) -> None:
    assert adapter.update_user_password("nonexistent", "hash") is False


@pytest.mark.unit
def test_update_user_role_not_found(adapter: FilesystemPersistenceAdapter) -> None:
    result = adapter.update_user_role("nonexistent", "admin")
    assert result is None


@pytest.mark.unit
def test_deactivate_user_not_found(adapter: FilesystemPersistenceAdapter) -> None:
    assert adapter.deactivate_user("nonexistent") is False


# ── query_log_records ─────────────────────────────────────────────────────────


@pytest.mark.unit
def test_query_log_records_all(adapter: FilesystemPersistenceAdapter) -> None:
    sid = "s-query"
    r1: dict[str, Any] = {
        "record_type": "TraceEvent", "record_id": "q1",
        "prev_record_hash": "genesis", "session_id": sid,
        "event_type": "turn", "timestamp_utc": "2024-01-01T00:00:00Z",
    }
    r2: dict[str, Any] = {
        "record_type": "EscalationRecord", "record_id": "q2",
        "prev_record_hash": adapter._hash_record(r1), "session_id": sid,
        "timestamp_utc": "2024-01-01T00:01:00Z",
    }
    adapter.append_log_record(sid, r1)
    adapter.append_log_record(sid, r2)

    all_records = adapter.query_log_records(session_id=sid)
    assert len(all_records) == 2


@pytest.mark.unit
def test_query_log_records_filter_by_type(adapter: FilesystemPersistenceAdapter) -> None:
    sid = "s-filter"
    r1: dict[str, Any] = {
        "record_type": "TraceEvent", "record_id": "f1",
        "prev_record_hash": "genesis", "session_id": sid,
        "timestamp_utc": "2024-01-01T00:00:00Z",
    }
    r2: dict[str, Any] = {
        "record_type": "CommitmentRecord", "record_id": "f2",
        "prev_record_hash": adapter._hash_record(r1), "session_id": sid,
        "timestamp_utc": "2024-01-01T00:01:00Z",
    }
    adapter.append_log_record(sid, r1)
    adapter.append_log_record(sid, r2)

    trace_records = adapter.query_log_records(session_id=sid, record_type="TraceEvent")
    assert len(trace_records) == 1
    assert trace_records[0]["record_id"] == "f1"


@pytest.mark.unit
def test_query_log_records_filter_by_event_type(adapter: FilesystemPersistenceAdapter) -> None:
    sid = "s-event"
    r: dict[str, Any] = {
        "record_type": "TraceEvent", "record_id": "ev1",
        "prev_record_hash": "genesis", "session_id": sid,
        "event_type": "state_update", "timestamp_utc": "2024-01-01T00:00:00Z",
    }
    adapter.append_log_record(sid, r)
    result = adapter.query_log_records(session_id=sid, event_type="state_update")
    assert len(result) == 1
    result_none = adapter.query_log_records(session_id=sid, event_type="other_event")
    assert result_none == []


@pytest.mark.unit
def test_query_log_records_with_domain_id(adapter: FilesystemPersistenceAdapter) -> None:
    sid = "s-domain"
    domain = "edu-domain"
    ledger_path = adapter.get_log_ledger_path(sid, domain_id=domain)
    r: dict[str, Any] = {
        "record_type": "TraceEvent", "record_id": "d1",
        "prev_record_hash": "genesis", "session_id": sid,
        "timestamp_utc": "2024-01-01T00:00:00Z",
    }
    adapter.append_log_record(sid, r, ledger_path)

    result = adapter.query_log_records(session_id=sid, domain_id=domain)
    assert len(result) >= 1


@pytest.mark.unit
def test_query_log_records_offset_limit(adapter: FilesystemPersistenceAdapter) -> None:
    sid = "s-page"
    for i in range(5):
        r: dict[str, Any] = {
            "record_type": "TraceEvent", "record_id": f"p{i}",
            "prev_record_hash": "genesis" if i == 0 else "prev",
            "session_id": sid,
            "timestamp_utc": f"2024-01-01T00:0{i}:00Z",
        }
        adapter.append_log_record(sid, r)

    page1 = adapter.query_log_records(session_id=sid, limit=2, offset=0)
    page2 = adapter.query_log_records(session_id=sid, limit=2, offset=2)
    assert len(page1) == 2
    assert len(page2) == 2
    assert page1[0]["record_id"] != page2[0]["record_id"]


@pytest.mark.unit
def test_query_log_records_filter_by_org_and_site(adapter: FilesystemPersistenceAdapter) -> None:
    sid = "s-scope"
    adapter.append_log_record(
        sid,
        {
            "record_type": "TraceEvent",
            "record_id": "scope-1",
            "prev_record_hash": "genesis",
            "session_id": sid,
            "organization_id": "org-a",
            "site_id": "site-1",
            "timestamp_utc": "2024-01-01T00:00:00Z",
        },
    )
    adapter.append_log_record(
        sid,
        {
            "record_type": "TraceEvent",
            "record_id": "scope-2",
            "prev_record_hash": "genesis",
            "session_id": sid,
            "organization_id": "org-b",
            "site_id": "site-2",
            "timestamp_utc": "2024-01-01T00:01:00Z",
        },
    )

    filtered = adapter.query_log_records(session_id=sid, organization_id="org-a", site_id="site-1")
    assert len(filtered) == 1
    assert filtered[0]["record_id"] == "scope-1"


# ── list_log_sessions_summary ────────────────────────────────────────────────


@pytest.mark.unit
def test_list_log_sessions_summary_empty(adapter: FilesystemPersistenceAdapter) -> None:
    result = adapter.list_log_sessions_summary()
    assert isinstance(result, list)


@pytest.mark.unit
def test_list_log_sessions_summary_with_records(adapter: FilesystemPersistenceAdapter) -> None:
    for sid in ("summary-s1", "summary-s2"):
        r: dict[str, Any] = {
            "record_type": "TraceEvent", "record_id": f"r-{sid}",
            "prev_record_hash": "genesis", "session_id": sid,
            "timestamp_utc": "2024-01-01T00:00:00Z",
        }
        adapter.append_log_record(sid, r)

    summaries = adapter.list_log_sessions_summary()
    assert len(summaries) >= 2
    session_ids = {s["session_id"] for s in summaries}
    assert "summary-s1" in session_ids
    assert "summary-s2" in session_ids
    for s in summaries:
        assert "record_count" in s
        assert s["record_count"] >= 1


# ── query_escalations ────────────────────────────────────────────────────────


@pytest.mark.unit
def test_query_escalations_empty(adapter: FilesystemPersistenceAdapter) -> None:
    result = adapter.query_escalations()
    assert isinstance(result, list)


@pytest.mark.unit
def test_query_escalations_filter_status(adapter: FilesystemPersistenceAdapter) -> None:
    sid = "s-esc"
    r: dict[str, Any] = {
        "record_type": "EscalationRecord", "record_id": "e1",
        "prev_record_hash": "genesis", "session_id": sid,
        "status": "pending", "model_pack_id": "edu",
        "timestamp_utc": "2024-01-01T00:00:00Z",
    }
    adapter.append_log_record(sid, r)

    pending = adapter.query_escalations(status="pending")
    assert any(rec["record_id"] == "e1" for rec in pending)
    resolved = adapter.query_escalations(status="resolved")
    assert not any(rec["record_id"] == "e1" for rec in resolved)


@pytest.mark.unit
def test_query_escalations_filter_org_and_site(adapter: FilesystemPersistenceAdapter) -> None:
    sid = "s-esc-scope"
    adapter.append_log_record(
        sid,
        {
            "record_type": "EscalationRecord",
            "record_id": "es-scope-1",
            "prev_record_hash": "genesis",
            "session_id": sid,
            "status": "pending",
            "organization_id": "org-a",
            "site_id": "site-1",
            "timestamp_utc": "2024-01-01T00:00:00Z",
        },
    )
    adapter.append_log_record(
        sid,
        {
            "record_type": "EscalationRecord",
            "record_id": "es-scope-2",
            "prev_record_hash": "genesis",
            "session_id": sid,
            "status": "pending",
            "organization_id": "org-b",
            "site_id": "site-2",
            "timestamp_utc": "2024-01-01T00:01:00Z",
        },
    )

    filtered = adapter.query_escalations(organization_id="org-a", site_id="site-1")
    assert len(filtered) == 1
    assert filtered[0]["record_id"] == "es-scope-1"


@pytest.mark.unit
def test_query_escalations_does_not_truncate_before_status_filter(
    adapter: FilesystemPersistenceAdapter,
) -> None:
    sid = "s-esc-many"
    for index in range(101):
        adapter.append_log_record(
            sid,
            {
                "record_type": "EscalationRecord",
                "record_id": f"es-many-{index}",
                "prev_record_hash": "genesis",
                "session_id": sid,
                "status": "resolved" if index < 100 else "pending",
                "timestamp_utc": f"2024-01-01T00:{index // 60:02d}:{index % 60:02d}Z",
            },
        )

    pending = adapter.query_escalations(status="pending")
    assert len(pending) == 1
    assert pending[0]["record_id"] == "es-many-100"


# ── query_commitments ─────────────────────────────────────────────────────────


@pytest.mark.unit
def test_query_commitments(adapter: FilesystemPersistenceAdapter) -> None:
    sid = "s-commitments"
    r: dict[str, Any] = {
        "record_type": "CommitmentRecord", "record_id": "cm1",
        "prev_record_hash": "genesis", "session_id": sid,
        "subject_id": "domain-abc", "timestamp_utc": "2024-01-01T00:00:00Z",
    }
    adapter.append_log_record(sid, r)

    result = adapter.query_commitments("domain-abc")
    assert len(result) >= 1
    assert result[0]["subject_id"] == "domain-abc"

    no_result = adapter.query_commitments("nonexistent-subject")
    assert no_result == []
