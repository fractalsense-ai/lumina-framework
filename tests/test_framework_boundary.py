import os
import re
from pathlib import Path


_SRC_ROOT = Path(__file__).resolve().parents[1] / "src"
_VERTICAL = r"(?:education|agriculture|assistant|coding-agent|business-ops)(?![\w-])"
_VERTICAL_PACK_REFERENCE = re.compile(
    rf"""(?:model-packs[/\\]+|@domain/|model-packs["']\s*/\s*["']){_VERTICAL}"""
)
_SOURCE_SUFFIXES = {".py", ".ts", ".tsx", ".js", ".jsx", ".json", ".yaml", ".yml"}
_GENERATED_DIRS = {"__pycache__", "node_modules", "dist", "coverage", "test-results", "playwright-report"}
_TEMPORARY_REFERENCES = {
    ("web/src/test/vocabularyAnalyzer.test.ts", "model-packs/education"),
}


def test_framework_source_does_not_reference_learning_packs() -> None:
    found_exceptions = set()
    violations = []
    for folder, directories, filenames in os.walk(_SRC_ROOT):
        directories[:] = sorted(set(directories) - _GENERATED_DIRS)
        for filename in sorted(filenames):
            path = Path(folder) / filename
            if path.suffix not in _SOURCE_SUFFIXES:
                continue
            relative = path.relative_to(_SRC_ROOT).as_posix()
            text = path.read_text(encoding="utf-8-sig")
            for match in _VERTICAL_PACK_REFERENCE.finditer(text):
                reference = relative, match.group()
                if reference in _TEMPORARY_REFERENCES and reference not in found_exceptions:
                    found_exceptions.add(reference)
                else:
                    line = text.count("\n", 0, match.start()) + 1
                    violations.append(f"src/{relative}:{line}: {match.group()}")

    assert not violations, "Hardcoded learning-pack references:\n" + "\n".join(violations)
    assert found_exceptions == _TEMPORARY_REFERENCES, "Remove stale boundary exceptions"
