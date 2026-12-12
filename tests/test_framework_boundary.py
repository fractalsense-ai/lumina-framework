"""Guards that keep vertical (learning) packs out of the framework.

``src/`` must stay domain-independent: no hardcoded references to vertical
pack paths and no learning-domain vocabulary.  Vertical packs live in their
own repositories (see the ``archive/learning-verticals-2026-12`` tag).
"""

import os
import re
from pathlib import Path

import yaml

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SRC_ROOT = _REPO_ROOT / "src"
_VERTICAL = r"(?:education|agriculture|assistant|coding-agent|business-ops)(?![\w-])"
_VERTICAL_PACK_REFERENCE = re.compile(
    rf"""(?:model-packs[/\\]+|@domain/|model-packs["']\s*/\s*["']){_VERTICAL}"""
)
_LEARNING_VOCABULARY = re.compile(
    r"\b(?:students?|teachers?|teaching_assistant|mastery|algebra|classroom|curriculum"
    r"|tutor(?:ing)?|learners?|guardians?|pupils?|education)\b|domain/edu/",
    re.IGNORECASE,
)
_SOURCE_SUFFIXES = {".py", ".ts", ".tsx", ".js", ".jsx", ".json", ".yaml", ".yml"}
_GENERATED_DIRS = {"__pycache__", "node_modules", "dist", "coverage", "test-results", "playwright-report"}
_GENERATED_FILES = {"web/package-lock.json"}


def _source_files():
    for folder, directories, filenames in os.walk(_SRC_ROOT):
        directories[:] = sorted(set(directories) - _GENERATED_DIRS)
        for filename in sorted(filenames):
            path = Path(folder) / filename
            relative = path.relative_to(_SRC_ROOT).as_posix()
            if path.suffix in _SOURCE_SUFFIXES and relative not in _GENERATED_FILES:
                yield relative, path.read_text(encoding="utf-8-sig")


def _violations(pattern: re.Pattern[str]) -> list[str]:
    found = []
    for relative, text in _source_files():
        for match in pattern.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            found.append(f"src/{relative}:{line}: {match.group()}")
    return found


def test_framework_source_does_not_reference_learning_packs() -> None:
    violations = _violations(_VERTICAL_PACK_REFERENCE)
    assert not violations, "Hardcoded vertical-pack references:\n" + "\n".join(violations)


def test_framework_source_has_no_learning_vocabulary() -> None:
    violations = _violations(_LEARNING_VOCABULARY)
    assert not violations, "Learning-domain vocabulary in src/:\n" + "\n".join(violations)


def test_shipped_registry_is_system_only() -> None:
    registry = yaml.safe_load(
        (_REPO_ROOT / "model-packs" / "system" / "cfg" / "domain-registry.yaml").read_text(encoding="utf-8")
    )
    assert set(registry["domains"]) == {"system"}
    assert registry["default_domain"] == "system"
