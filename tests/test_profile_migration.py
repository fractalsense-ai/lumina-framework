from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION_SCRIPT = REPO_ROOT / "scripts" / "migrate-profiles-to-json.py"


def _run_migration(profiles_dir: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(MIGRATION_SCRIPT), "--profiles-dir", str(profiles_dir), *args],
        capture_output=True,
        text=True,
        check=False,
        env=os.environ.copy(),
    )


def test_profile_yaml_migration_dry_run_and_apply_preserve_source(tmp_path: Path) -> None:
    profiles = tmp_path / "profiles"
    user_dir = profiles / "learner-1"
    user_dir.mkdir(parents=True)
    source = user_dir / "education.yaml"
    source.write_text("entity_id: learner-1\npreferences:\n  language: en\n", encoding="utf-8")

    dry_run = _run_migration(profiles)
    target = user_dir / "education.json"
    assert dry_run.returncode == 0, dry_run.stderr
    assert not target.exists()

    applied = _run_migration(profiles, "--apply")
    assert applied.returncode == 0, applied.stderr
    assert source.exists()
    assert json.loads(target.read_text(encoding="utf-8")) == {
        "entity_id": "learner-1",
        "preferences": {"language": "en"},
    }


def test_profile_yaml_migration_refuses_existing_json(tmp_path: Path) -> None:
    profiles = tmp_path / "profiles"
    user_dir = profiles / "learner-1"
    user_dir.mkdir(parents=True)
    (user_dir / "education.yaml").write_text("entity_id: learner-1\n", encoding="utf-8")
    target = user_dir / "education.json"
    target.write_text('{"entity_id":"existing"}\n', encoding="utf-8")

    result = _run_migration(profiles, "--apply")

    assert result.returncode == 1
    assert json.loads(target.read_text(encoding="utf-8")) == {"entity_id": "existing"}


def test_profile_yaml_migration_maps_flat_profiles_to_default_domain(tmp_path: Path) -> None:
    profiles = tmp_path / "profiles"
    profiles.mkdir()
    source = profiles / "learner-1.yaml"
    source.write_text("entity_id: learner-1\n", encoding="utf-8")

    result = _run_migration(profiles, "--apply")

    assert result.returncode == 0, result.stderr
    assert (profiles / "learner-1" / "default.json").is_file()
    assert source.is_file()


@pytest.mark.parametrize("payload", ["state: [\n", "state:\n  last_visit: 2026-01-01\n"])
def test_profile_yaml_migration_rejects_unconvertible_source_before_writing(
    tmp_path: Path, payload: str,
) -> None:
    (tmp_path / "a.yaml").write_text("entity_id: first\n", encoding="utf-8")
    (tmp_path / "b.yaml").write_text(payload, encoding="utf-8")

    for args in ((), ("--apply",)):
        result = _run_migration(tmp_path, *args)
        assert result.returncode == 1
        assert "no profiles were written" in result.stderr
        assert not list(tmp_path.glob("*/*.json"))
