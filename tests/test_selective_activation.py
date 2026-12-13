import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi import HTTPException
from starlette.requests import Request

from lumina.api import server
from lumina.core import runtime_loader
from lumina.core.config_contracts import ConfigContractError, load_runtime_config

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_MODULE = "domain/tmpl/example-module/v1"


def test_template_module_resources_are_deferred_until_activation(monkeypatch):
    loaded: list[str] = []
    load = runtime_loader._load_callable

    def track_load(repo_root: Path, module_path: str, callable_name: str):
        loaded.append(module_path)
        return load(repo_root, module_path, callable_name)

    monkeypatch.setattr(runtime_loader, "_load_callable", track_load)
    runtime = runtime_loader.load_runtime_context(
        ROOT, "model-packs/template/cfg/runtime-config.json",
    )
    module = runtime["module_map"][TEMPLATE_MODULE]
    assert "domain_physics" not in module
    assert "state_builder_fn" not in module
    assert not any("modules/example-module" in path for path in loaded)

    activated = runtime_loader.activate_module(runtime, TEMPLATE_MODULE)
    assert activated["domain_physics"]["id"] == TEMPLATE_MODULE
    assert activated["_activated"] is True
    assert runtime_loader.activate_module(runtime, TEMPLATE_MODULE) is activated


def test_route_catalog_defers_import_until_handler_invocation(monkeypatch):
    async def handler(**kwargs):
        return kwargs

    import_handler = Mock(return_value=handler)
    monkeypatch.setattr(runtime_loader, "_load_callable", import_handler)
    routes = runtime_loader.load_api_route_catalog(
        ROOT, "model-packs/system/cfg/runtime-config.json",
    )
    assert routes
    import_handler.assert_not_called()

    result = asyncio.run(routes[0]["handler_fn"](value=1))
    assert result == {"value": 1}
    import_handler.assert_called_once()


def test_json_runtime_rejects_invalid_route_policy_before_import(tmp_path, monkeypatch):
    config = load_runtime_config(ROOT / "model-packs/system/cfg/runtime-config.json")
    config["adapters"]["api_routes"]["list_escalations"]["roles"] = "root"
    (tmp_path / "runtime.json").write_text(json.dumps(config), encoding="utf-8")
    importer = Mock()
    monkeypatch.setattr(runtime_loader, "_load_callable", importer)

    for load in (runtime_loader.load_runtime_context, runtime_loader.load_api_route_catalog):
        with pytest.raises(ConfigContractError, match="adapters/api_routes/list_escalations/roles"):
            load(tmp_path, "runtime.json")
    importer.assert_not_called()


@pytest.mark.parametrize(
    ("name", "content", "message"),
    [
        ("runtime.yaml", "runtime: {}", "convert"),
        ("runtime.json", '{"runtime":', "Could not read JSON configuration"),
        ("runtime.json", '{"runtime": {"turn_input_defaults": {"score": NaN}}}', "NaN is not a valid JSON"),
    ],
)
def test_runtime_config_reports_invalid_input(tmp_path, name, content, message):
    path = tmp_path / name
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ConfigContractError, match=message):
        load_runtime_config(path)


def _request(body: bytes) -> Request:
    messages = iter([
        {"type": "http.request", "body": body, "more_body": False},
    ])

    async def receive():
        return next(messages)

    scope = {
        "type": "http",
        "method": "POST",
        "path": "/private",
        "headers": [],
        "query_string": b"",
        "server": ("test", 80),
        "client": ("test", 1234),
        "scheme": "http",
        "http_version": "1.1",
    }
    return Request(scope, receive)


def test_route_auth_and_body_validation_precede_handler_import(monkeypatch):
    import_handler = Mock()
    deferred = runtime_loader._deferred_route_handler(ROOT, "module.py", "handler")
    monkeypatch.setattr(runtime_loader, "_load_callable", import_handler)
    middleware = __import__("lumina.api.middleware", fromlist=["get_current_user"])
    monkeypatch.setattr(middleware, "get_current_user", AsyncMock(return_value=None))
    monkeypatch.setattr(
        middleware, "require_auth",
        Mock(side_effect=HTTPException(status_code=401, detail="Authentication required")),
    )
    endpoint = server._make_domain_endpoint("/private", "POST", deferred, [])

    with pytest.raises(HTTPException) as unauthenticated:
        asyncio.run(endpoint(_request(b"{}"), credentials=None))
    assert unauthenticated.value.status_code == 401
    import_handler.assert_not_called()

    monkeypatch.setattr(middleware, "get_current_user", AsyncMock(return_value={"sub": "actor"}))
    monkeypatch.setattr(middleware, "require_auth", Mock(side_effect=lambda user: user))
    authenticated_endpoint = server._make_domain_endpoint("/private", "POST", deferred, [])
    with pytest.raises(HTTPException) as malformed:
        asyncio.run(authenticated_endpoint(_request(b"{"), credentials=None))
    assert malformed.value.status_code == 400
    import_handler.assert_not_called()


def test_concurrent_activation_publishes_one_complete_module(tmp_path, monkeypatch):
    repo = tmp_path
    module_dir = repo / "model-packs" / "test-pack" / "modules" / "one"
    module_dir.mkdir(parents=True)
    physics_path = module_dir / "domain-physics.json"
    physics_path.write_text(json.dumps({"id": "one"}), encoding="utf-8")
    adapter_path = repo / "model-packs" / "test-pack" / "controllers" / "adapter.py"
    adapter_path.parent.mkdir()
    adapter_path.write_text("def build():\n    return None\n", encoding="utf-8")
    runtime = {
        "_module_repo_root": str(repo),
        "module_map": {
            "one": {
                "module_path": str(module_dir.relative_to(repo)),
                "domain_physics_path": str(physics_path),
                "adapters": {
                    "state_builder": {
                        "module_path": str(adapter_path.relative_to(repo)),
                        "callable": "build",
                    },
                },
            },
            "two": {},
        },
    }
    load = Mock(return_value=lambda: None)
    monkeypatch.setattr(runtime_loader, "_load_callable", load)

    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(lambda _: runtime_loader.activate_module(runtime, "one"), range(8)))

    assert all(result is results[0] for result in results)
    assert results[0]["domain_physics"]["id"] == "one"
    assert results[0]["_activated"] is True
    assert "domain_physics" not in runtime["module_map"]["two"]
    load.assert_called_once_with(repo, str(adapter_path.relative_to(repo)), "build")


def test_failed_activation_does_not_publish_partial_state(tmp_path, monkeypatch):
    physics = tmp_path / "one.json"
    physics.write_text(json.dumps({"id": "one"}), encoding="utf-8")
    (tmp_path / "broken.py").write_text("def build():\n    return None\n", encoding="utf-8")
    runtime = {
        "_module_repo_root": str(tmp_path),
        "module_map": {
            "one": {
                "domain_physics_path": str(physics),
                "adapters": {
                    "state_builder": {"module_path": "broken.py", "callable": "build"},
                },
            },
        },
    }
    monkeypatch.setattr(runtime_loader, "_load_callable", Mock(side_effect=ImportError("broken")))

    with pytest.raises(RuntimeError, match="Failed to activate module adapter"):
        runtime_loader.activate_module(runtime, "one")
    assert "_activated" not in runtime["module_map"]["one"]
    assert "domain_physics" not in runtime["module_map"]["one"]


def test_module_identity_mismatch_fails_before_import(tmp_path, monkeypatch):
    physics = tmp_path / "one.json"
    physics.write_text(json.dumps({"id": "other"}), encoding="utf-8")
    runtime = {
        "_module_repo_root": str(tmp_path),
        "module_map": {"one": {"domain_physics_path": str(physics)}},
    }
    load = Mock()
    monkeypatch.setattr(runtime_loader, "_load_callable", load)

    with pytest.raises(RuntimeError, match="identity mismatch"):
        runtime_loader.activate_module(runtime, "one")
    load.assert_not_called()


def test_unknown_module_is_not_treated_as_activated(tmp_path):
    runtime = {"_module_repo_root": str(tmp_path), "module_map": {"one": {}}}

    with pytest.raises(KeyError, match="not registered"):
        runtime_loader.activate_module(runtime, "unknown")
