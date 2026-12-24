"""Read, validate, and write JSON profile documents."""
from __future__ import annotations

import json
import os
import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

_PROFILE_SCHEMA = Path(__file__).resolve().parents[3] / "standards" / "profile-schema-v1.json"


class ProfileContractError(ValueError):
    """A profile is not valid JSON or violates the shared profile contract."""


@lru_cache(maxsize=1)
def _validator() -> Draft202012Validator:
    schema = json.loads(_PROFILE_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def validate_profile(data: Any, *, source: str = "<memory>") -> dict[str, Any]:
    try:
        lossless = json.loads(json.dumps(data, allow_nan=False)) == data
    except (TypeError, ValueError) as exc:
        raise ProfileContractError(f"Invalid profile {source}: not JSON-serializable: {exc}") from exc
    if not lossless:
        raise ProfileContractError(
            f"Invalid profile {source}: contains values that cannot round-trip through JSON"
        )
    errors = sorted(
        _validator().iter_errors(data),
        key=lambda error: tuple(map(str, error.absolute_path)),
    )
    if errors:
        details = "; ".join(
            f"{'/'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
            for error in errors
        )
        raise ProfileContractError(f"Invalid profile {source}: {details}")
    return data


def load_profile_text(payload: str, *, source: str) -> dict[str, Any]:
    try:
        data = json.loads(payload, parse_constant=_reject_non_json_constant)
    except ValueError as exc:
        raise ProfileContractError(f"Could not read profile {source}: {exc}") from exc
    return validate_profile(data, source=source)


def _reject_non_json_constant(value: str) -> None:
    raise ValueError(f"{value} is not a valid JSON value")


def load_profile_config(path: Path) -> dict[str, Any]:
    if path.suffix.lower() != ".json":
        raise ProfileContractError(f"Expected JSON profile: convert {path}")
    try:
        payload = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ProfileContractError(f"Could not read profile {path}: {exc}") from exc
    return load_profile_text(payload, source=str(path))


def save_profile_config(path: Path, data: dict[str, Any], *, overwrite: bool = True) -> None:
    validate_profile(data)
    if path.suffix.lower() != ".json":
        raise ProfileContractError(f"Expected JSON profile path: {path}")

    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temp_file:
            temp_path = temp_file.name
            json.dump(data, temp_file, ensure_ascii=False, indent=2, allow_nan=False)
            temp_file.write("\n")
        if overwrite:
            os.replace(temp_path, path)
        else:
            os.link(temp_path, path)
    finally:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)
