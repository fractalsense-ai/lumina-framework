"""Structural consistency tests for standardized domain pack layout."""

from __future__ import annotations

from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOMAIN_PACKS = REPO_ROOT / "model-packs"
SYSTEM_PACK = DOMAIN_PACKS / "system"
TEMPLATE_PACK = DOMAIN_PACKS / "template"

ALL_PACKS = [SYSTEM_PACK, TEMPLATE_PACK]
PACK_IDS = ["system", "template"]


class TestReferenceDirectoryExists:
    @pytest.mark.parametrize("pack", ALL_PACKS, ids=PACK_IDS)
    def test_reference_dir(self, pack: Path):
        assert (pack / "domain-lib" / "reference").is_dir()


class TestTurnInterpretationSpecExists:
    @pytest.mark.parametrize("pack", ALL_PACKS, ids=PACK_IDS)
    def test_turn_interpretation_spec(self, pack: Path):
        spec = pack / "domain-lib" / "reference" / "turn-interpretation-spec-v1.md"
        assert spec.is_file(), f"Missing turn-interpretation-spec-v1.md in {pack.name}"


class TestSystemCommandInterpreterSpec:
    def test_command_interpreter_spec_exists(self):
        spec = SYSTEM_PACK / "domain-lib" / "reference" / "command-interpreter-spec-v1.md"
        assert spec.is_file()


class TestSensorsDirectory:
    def test_system_sensors(self):
        assert (SYSTEM_PACK / "domain-lib" / "sensors").is_dir()


class TestSpecsInReference:
    """Spec .md files must live in domain-lib/reference/, not domain-lib root."""

    @pytest.mark.parametrize("pack", ALL_PACKS, ids=PACK_IDS)
    def test_no_spec_markdown_at_domain_lib_root(self, pack: Path):
        domain_lib = pack / "domain-lib"
        if not domain_lib.is_dir():
            pytest.skip(f"{pack.name} has no domain-lib/")
        stray = [p.name for p in domain_lib.glob("*-spec-v*.md")]
        assert not stray, f"Spec files should be in domain-lib/reference/: {stray}"


class TestPromptsContainOnlyPersona:
    """prompts/ should contain only persona files, no interpretation specs."""

    @pytest.mark.parametrize("pack", ALL_PACKS, ids=PACK_IDS)
    def test_no_turn_interpretation_in_prompts(self, pack: Path):
        prompts = pack / "prompts"
        if prompts.is_dir():
            assert not (prompts / "turn-interpretation.md").exists()

    @pytest.mark.parametrize("pack", ALL_PACKS, ids=PACK_IDS)
    def test_no_command_translator_in_prompts(self, pack: Path):
        prompts = pack / "prompts"
        if prompts.is_dir():
            assert not (prompts / "command-translator.md").exists()

    @pytest.mark.parametrize("pack", ALL_PACKS, ids=PACK_IDS)
    def test_persona_file_exists(self, pack: Path):
        persona = pack / "prompts" / "domain-persona-v1.md"
        assert persona.is_file(), f"Missing domain-persona-v1.md in {pack.name}"

    @pytest.mark.parametrize("pack", ALL_PACKS, ids=PACK_IDS)
    def test_no_old_persona_file(self, pack: Path):
        old = pack / "prompts" / "domain-system-override.md"
        assert not old.exists(), f"Old file domain-system-override.md still in {pack.name}"
