from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]

PROVENANCE_RUNTIME_KEYS = [
    "model_pack_id",
    "model_pack_version",
    "domain_physics_hash",
    "global_prompt_hash",
    "domain_prompt_hash",
    "turn_interpretation_prompt_hash",
    "system_prompt_hash",
    "turn_data_hash",
    "prompt_contract_hash",
]

PROVENANCE_POST_PAYLOAD_KEYS = [
    "tool_results_hash",
    "llm_payload_hash",
    "response_hash",
]

PROVENANCE_STRICT_FILES = [
    Path("standards/trace-event-schema-v1.json"),
    Path("docs/7-concepts/dsa-framework.md"),
    Path("docs/8-admin/audit-log-spec.md"),
    Path("docs/8-admin/evaluation-harness.md"),
]

PROVENANCE_ESCALATION_ADVISORY_FILE = Path("standards/escalation-record-schema-v1.json")


def load_yaml(path: Path) -> dict[str, Any]:
    from lumina.core.yaml_loader import load_yaml as _load_yaml
    parsed = _load_yaml(str(path))
    if not isinstance(parsed, dict):
        raise RuntimeError(f"YAML file did not parse as a mapping: {path}")
    return parsed


def parse_latest_changelog_version(changelog_path: Path) -> str:
    heading_re = re.compile(r"^##\s+v(\d+\.\d+\.\d+)\b")
    for line in changelog_path.read_text(encoding="utf-8").splitlines():
        m = heading_re.match(line.strip())
        if m:
            return m.group(1)
    raise RuntimeError(f"No version heading found in {changelog_path}")


def _pack_runtime_configs() -> list[Path]:
    """Return each pack's runtime-config.yaml (``cfg/`` preferred, pack root as legacy fallback)."""
    packs_root = REPO_ROOT / "model-packs"
    found: list[Path] = []
    if not packs_root.is_dir():
        return found
    for pack_dir in sorted(d for d in packs_root.iterdir() if d.is_dir()):
        for candidate in (pack_dir / "cfg" / "runtime-config.yaml", pack_dir / "runtime-config.yaml"):
            if candidate.exists():
                found.append(candidate)
                break
    return found


def check_runtime_config_paths(errors: list[str]) -> None:
    configs = _pack_runtime_configs()
    if not configs:
        errors.append("no runtime-config.yaml found under model-packs/*/cfg/")
        return
    for runtime_cfg_path in configs:
        _check_one_runtime_config(runtime_cfg_path, errors)


def _check_one_runtime_config(runtime_cfg_path: Path, errors: list[str]) -> None:
    label = runtime_cfg_path.relative_to(REPO_ROOT).as_posix()
    cfg = load_yaml(runtime_cfg_path)

    runtime_cfg = cfg.get("runtime")
    if not isinstance(runtime_cfg, dict):
        errors.append(f"{label}: missing or invalid root.runtime mapping")
        return

    required_paths = [
        "domain_system_prompt_path",
        "turn_interpretation_prompt_path",
        "domain_physics_path",
        "subject_profile_path",
    ]

    for key in required_paths:
        value = runtime_cfg.get(key)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{label}: runtime.{key} missing or invalid")
            continue
        target = REPO_ROOT / value
        if not target.exists():
            errors.append(f"{label}: runtime.{key} points to missing file: {value}")

    additional_specs = runtime_cfg.get("additional_specs", [])
    if additional_specs is not None and not isinstance(additional_specs, list):
        errors.append(f"{label}: runtime.additional_specs must be a list")
    elif isinstance(additional_specs, list):
        for idx, value in enumerate(additional_specs):
            path_value: str | None = None
            if isinstance(value, str):
                path_value = value
            elif isinstance(value, dict):
                raw = value.get("path")
                if isinstance(raw, str) and raw.strip():
                    path_value = raw.strip()

            if not path_value:
                errors.append(
                    f"{label}: runtime.additional_specs[{idx}] must be a string or mapping with 'path'"
                )
                continue

            target = REPO_ROOT / path_value
            if not target.exists():
                errors.append(
                    f"{label}: runtime.additional_specs[{idx}] missing file: {path_value}"
                )


def _extract_md_links(text: str) -> list[str]:
    return re.findall(r"\]\(([^)]+)\)", text)


def _is_external_link(link: str) -> bool:
    prefixes = ("http://", "https://", "mailto:", "tel:")
    return link.startswith(prefixes)


def check_markdown_relative_links(errors: list[str]) -> None:
    excluded_parts = {"node_modules", ".git", "dist", "__pycache__", ".venv"}
    markdown_files = [
        p for p in REPO_ROOT.rglob("*.md") if not any(part in excluded_parts for part in p.parts)
    ]

    for md_path in markdown_files:
        text = md_path.read_text(encoding="utf-8", errors="replace")
        for raw_link in _extract_md_links(text):
            link = raw_link.strip()
            if not link or _is_external_link(link) or link.startswith("#"):
                continue

            link_no_anchor = link.split("#", 1)[0].strip()
            if not link_no_anchor:
                continue
            # Treat absolute-from-repo links as repo-relative, all others as file-relative.
            candidate = (REPO_ROOT / link_no_anchor.lstrip("/")) if link_no_anchor.startswith("/") else (md_path.parent / link_no_anchor)
            if not candidate.exists():
                rel_md = md_path.relative_to(REPO_ROOT)
                errors.append(f"Broken markdown link in {rel_md}: {raw_link}")


def check_frontend_essentials(errors: list[str]) -> None:
    frontend = REPO_ROOT / "src" / "web"
    required = [
        "package.json",
        "tsconfig.json",
        "vite.config.ts",
        "index.html",
        "src/main.tsx",
        "src/main.css",
    ]
    for rel in required:
        if not (frontend / rel).exists():
                errors.append(f"src/web missing required file: {rel}")

def check_domain_tool_adapter_linkage(errors: list[str]) -> None:
    module_physics_files = list((REPO_ROOT / "model-packs").glob("*/*/domain-physics.json"))

    for physics_path in module_physics_files:
        try:
            physics = json.loads(physics_path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{physics_path.relative_to(REPO_ROOT)} parse error: {exc}")
            continue

        declared = physics.get("tool_adapters") or []
        if not isinstance(declared, list):
            errors.append(f"{physics_path.relative_to(REPO_ROOT)}: tool_adapters must be a list")
            continue

        declared_ids = [str(x) for x in declared if isinstance(x, str) and x.strip()]
        if not declared_ids:
            continue

        module_dir = physics_path.parent
        adapter_dir = module_dir / "tool-adapters"
        if not adapter_dir.exists():
            errors.append(
                f"{physics_path.relative_to(REPO_ROOT)} declares tool_adapters but {adapter_dir.relative_to(REPO_ROOT)} is missing"
            )
            continue

        available_ids: set[str] = set()
        for adapter_file in adapter_dir.glob("*.yaml"):
            try:
                adapter_cfg = load_yaml(adapter_file)
            except Exception as exc:
                errors.append(f"{adapter_file.relative_to(REPO_ROOT)} parse error: {exc}")
                continue

            adapter_id = adapter_cfg.get("id")
            if isinstance(adapter_id, str) and adapter_id.strip():
                available_ids.add(adapter_id.strip())

        for adapter_id in declared_ids:
            if adapter_id not in available_ids:
                errors.append(
                    f"{physics_path.relative_to(REPO_ROOT)} declares missing adapter id: {adapter_id}"
                )


def check_provenance_contract_consistency(errors: list[str]) -> None:
    required_keys = PROVENANCE_RUNTIME_KEYS + PROVENANCE_POST_PAYLOAD_KEYS

    for rel_path in PROVENANCE_STRICT_FILES:
        abs_path = REPO_ROOT / rel_path
        if not abs_path.exists():
            errors.append(f"Missing provenance contract file: {rel_path}")
            continue

        text = abs_path.read_text(encoding="utf-8", errors="replace")
        for key in required_keys:
            if key not in text:
                errors.append(
                    f"Provenance contract drift: {rel_path} missing key '{key}'"
                )

    advisory_abs = REPO_ROOT / PROVENANCE_ESCALATION_ADVISORY_FILE
    if not advisory_abs.exists():
        errors.append(f"Missing provenance advisory file: {PROVENANCE_ESCALATION_ADVISORY_FILE}")
        return

    advisory_text = advisory_abs.read_text(encoding="utf-8", errors="replace").lower()
    if "provenance" not in advisory_text:
        errors.append(
            "Escalation schema advisory drift: "
            f"{PROVENANCE_ESCALATION_ADVISORY_FILE} should include provenance guidance text"
        )
    if "hash" not in advisory_text:
        errors.append(
            "Escalation schema advisory drift: "
            f"{PROVENANCE_ESCALATION_ADVISORY_FILE} should include hash-lineage guidance text"
        )


def check_auth_infrastructure(errors: list[str]) -> None:
    """Verify auth module, permissions module, and RBAC schemas exist and import."""
    auth_path = REPO_ROOT / "src" / "lumina" / "auth" / "auth.py"
    perms_path = REPO_ROOT / "src" / "lumina" / "core" / "permissions.py"
    rbac_schema = REPO_ROOT / "standards" / "rbac-permission-schema-v1.json"
    role_schema = REPO_ROOT / "standards" / "role-definition-schema-v1.json"
    rbac_spec = REPO_ROOT / "docs" / "5-standards" / "rbac-spec.md"

    for p, label in [
        (auth_path, "auth.py"),
        (perms_path, "permissions.py"),
        (rbac_schema, "rbac-permission-schema-v1.json"),
        (role_schema, "role-definition-schema-v1.json"),
        (rbac_spec, "rbac-spec-v1.md"),
    ]:
        if not p.exists():
            errors.append(f"Auth infrastructure missing: {label}")

    # Validate RBAC permission schema parses as JSON
    if rbac_schema.exists():
        try:
            data = json.loads(rbac_schema.read_text(encoding="utf-8"))
            if "properties" not in data:
                errors.append("rbac-permission-schema-v1.json: missing 'properties' key")
        except json.JSONDecodeError as exc:
            errors.append(f"rbac-permission-schema-v1.json: invalid JSON — {exc}")


def check_docs_structure(errors: list[str]) -> None:
    """Verify docs/ man-page directory structure exists."""
    docs_root = REPO_ROOT / "docs"
    if not docs_root.is_dir():
        errors.append("docs/ directory missing")
        return

    expected_sections = [
        "1-commands",
        "2-syscalls",
        "3-functions",
        "4-formats",
        "5-standards",
        "6-examples",
        "7-concepts",
        "8-admin",
    ]
    for section in expected_sections:
        section_dir = docs_root / section
        if not section_dir.is_dir():
            errors.append(f"docs/{section}/ directory missing")
        elif not (section_dir / "README.md").exists():
            errors.append(f"docs/{section}/README.md missing")

    if not (docs_root / "README.md").exists():
        errors.append("docs/README.md master index missing")


def main() -> int:
    errors: list[str] = []

    check_runtime_config_paths(errors)
    check_markdown_relative_links(errors)
    check_frontend_essentials(errors)
    check_domain_tool_adapter_linkage(errors)
    check_provenance_contract_consistency(errors)
    check_auth_infrastructure(errors)
    check_docs_structure(errors)

    if errors:
        print("[FAIL] Repo integrity checks found issues:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("[PASS] Repo integrity checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
