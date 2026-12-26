"""Tests for multi-domain runtime routing."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from lumina.auth import auth
from lumina.persistence.adapter import NullPersistenceAdapter
from lumina.core.profile_config import load_profile_config
from lumina.core.domain_registry import DomainRegistry
from lumina.core.runtime_loader import load_runtime_context

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FIXTURE_REGISTRY = "tests/fixtures/multi-domain-registry.json"
_TEMPLATE_DEFAULT_REGISTRY = "tests/fixtures/template-default-registry.json"


def _load_api_module(module_name: str = "lumina.api.server"):
    module_path = _REPO_ROOT / "src" / "lumina" / "api" / "server.py"
    spec = importlib.util.spec_from_file_location(module_name, str(module_path))
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load lumina-api-server module")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def multi_domain_module(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    """Load API module in multi-domain mode with the domain registry."""
    monkeypatch.setenv("LUMINA_DOMAIN_REGISTRY_PATH", _FIXTURE_REGISTRY)
    # Ensure single-domain var is unset so registry takes precedence
    monkeypatch.delenv("LUMINA_RUNTIME_CONFIG_PATH", raising=False)

    mod = _load_api_module("lumina_api_server_multidomain_test")
    mod.PERSISTENCE = NullPersistenceAdapter()
    mod.BOOTSTRAP_MODE = False
    import lumina.api.config as config_module
    monkeypatch.setattr(config_module, "PERSISTENCE", mod.PERSISTENCE)
    monkeypatch.setattr(config_module, "_PROFILES_DIR", tmp_path / "profiles")

    def _load_scoped_profile(path):
        profile = load_profile_config(Path(path))
        if isinstance(profile, dict):
            profile["organization_id"] = "test-org"
            profile["site_id"] = "test-site"
        return profile

    mod.PERSISTENCE.load_subject_profile = _load_scoped_profile

    # Force a fresh multi-domain DomainRegistry so the test is not affected
    # by whichever DomainRegistry was cached in lumina.api.config on first import.
    mod.DOMAIN_REGISTRY = DomainRegistry(
        repo_root=_REPO_ROOT,
        registry_path=_FIXTURE_REGISTRY,
        load_runtime_context_fn=load_runtime_context,
    )

    # Disable SLM so tests don't require a live Ollama instance
    monkeypatch.setattr(mod, "slm_available", lambda: False)
    monkeypatch.setattr("lumina.api.processing.slm_available", lambda: False)

    monkeypatch.setattr(auth, "JWT_SECRET", "test-secret")
    return mod


@pytest.fixture
def multi_client(multi_domain_module):
    return TestClient(multi_domain_module.app)


@pytest.fixture
def template_default_client(multi_domain_module):
    """Client whose registry defaults to template while root/super_admin route to system."""
    multi_domain_module.DOMAIN_REGISTRY = DomainRegistry(
        repo_root=_REPO_ROOT,
        registry_path=_TEMPLATE_DEFAULT_REGISTRY,
        load_runtime_context_fn=load_runtime_context,
    )
    return TestClient(multi_domain_module.app)


_TMPL_TURN = {"on_track": True, "response_latency_sec": 5, "off_task_ratio": 0.0}


def _chat(client: TestClient, message: str, *, domain_id: str | None = None,
          session_id: str | None = None, token: str | None = None):
    payload: dict = {
        "message": message,
        "deterministic_response": True,
        "turn_data_override": dict(_TMPL_TURN),
    }
    if domain_id is not None:
        payload["domain_id"] = domain_id
    if session_id is not None:
        payload["session_id"] = session_id
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return client.post("/api/chat", json=payload, headers=headers)


# ── Domain catalog ───────────────────────────────────────────


@pytest.mark.integration
def test_domains_endpoint_lists_available_domains(multi_client: TestClient) -> None:
    resp = multi_client.get("/api/domains")
    assert resp.status_code == 200
    domains = resp.json()
    domain_ids = [d["domain_id"] for d in domains]
    assert "system" in domain_ids
    assert "template" in domain_ids


@pytest.mark.integration
def test_domain_info_with_explicit_domain(multi_client: TestClient) -> None:
    resp = multi_client.get("/api/domain-info", params={"domain_id": "template"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["domain_id"]


@pytest.mark.integration
def test_domain_info_invalid_domain_returns_400(multi_client: TestClient) -> None:
    resp = multi_client.get("/api/domain-info", params={"domain_id": "nonexistent"})
    assert resp.status_code == 400


# ── Per-session domain binding ───────────────────────────────


@pytest.mark.integration
def test_chat_with_explicit_domain_id(multi_client: TestClient) -> None:
    resp = _chat(multi_client, "Hello from the template domain", domain_id="template")
    assert resp.status_code == 200
    assert resp.json()["domain_id"] == "template"


@pytest.mark.integration
def test_chat_uses_default_domain_when_omitted(multi_client: TestClient) -> None:
    """Unauthenticated request with no domain_id falls back to unauthenticated_domain (system)."""
    resp = _chat(multi_client, "Hello with no domain specified")
    assert resp.status_code == 200
    assert resp.json()["domain_id"] == "system"


@pytest.mark.integration
def test_chat_invalid_domain_returns_400(multi_client: TestClient) -> None:
    resp = multi_client.post(
        "/api/chat",
        json={
            "message": "Hello",
            "deterministic_response": True,
            "domain_id": "nonexistent_domain",
        },
    )
    assert resp.status_code == 400
    assert "nonexistent_domain" in resp.text


@pytest.mark.integration
def test_session_domain_switch(multi_client: TestClient) -> None:
    """A session can switch domain_id to a different domain mid-session."""
    token = _make_token(None, "root")
    resp1 = _chat(multi_client, "First turn in template", domain_id="template",
                  session_id="domain-switch-test", token=token)
    assert resp1.status_code == 200
    assert resp1.json()["domain_id"] == "template"

    resp2 = _chat(multi_client, "Switching to system", domain_id="system",
                  session_id="domain-switch-test", token=token)
    assert resp2.status_code == 200
    assert resp2.json()["domain_id"] == "system"

    resp3 = _chat(multi_client, "Back to template", domain_id="template",
                  session_id="domain-switch-test", token=token)
    assert resp3.status_code == 200
    assert resp3.json()["domain_id"] == "template"


@pytest.mark.integration
def test_parallel_sessions_different_domains(multi_client: TestClient) -> None:
    """Two sessions can run concurrently on different domains."""
    token = _make_token(None, "root")
    tmpl_resp = _chat(multi_client, "Template turn", domain_id="template",
                      session_id="parallel-tmpl", token=token)
    assert tmpl_resp.status_code == 200
    assert tmpl_resp.json()["domain_id"] == "template"

    sys_resp = _chat(multi_client, "System turn", domain_id="system",
                     session_id="parallel-sys", token=token)
    assert sys_resp.status_code == 200
    assert sys_resp.json()["domain_id"] == "system"

    tmpl_resp2 = _chat(multi_client, "Template turn 2", domain_id="template",
                       session_id="parallel-tmpl", token=token)
    assert tmpl_resp2.status_code == 200
    assert tmpl_resp2.json()["domain_id"] == "template"


# ── Role-based default domain routing ────────────────────────


def _make_token(mod, role: str, governed_modules: list[str] | None = None) -> str:
    """Create a signed JWT for the given role using the test JWT_SECRET."""
    return auth.create_jwt(
        user_id=f"test_{role}_001",
        role=role,
        governed_modules=governed_modules or [],
    )


@pytest.mark.integration
def test_root_defaults_to_system_domain(multi_client: TestClient) -> None:
    """Authenticated root user with no domain_id routes to the system domain."""
    token = _make_token(None, "root")
    resp = multi_client.post(
        "/api/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "message": "Show me the current System Log configuration",
            "deterministic_response": True,
        },
    )
    assert resp.status_code == 200
    assert resp.json()["domain_id"] == "system"


@pytest.mark.integration
def test_it_support_defaults_to_system_domain(multi_client: TestClient) -> None:
    """Authenticated super_admin user with no domain_id routes to the system domain."""
    token = _make_token(None, "super_admin")
    resp = multi_client.post(
        "/api/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "message": "Diagnose this session",
            "deterministic_response": True,
        },
    )
    assert resp.status_code == 200
    assert resp.json()["domain_id"] == "system"


@pytest.mark.integration
def test_qa_defaults_to_global_default_domain(template_default_client: TestClient) -> None:
    """Authenticated operator user (not in role_defaults) falls back to global default."""
    resp = _chat(template_default_client, "Run a test", token=_make_token(None, "operator"))
    assert resp.status_code == 200
    assert resp.json()["domain_id"] == "template"


@pytest.mark.integration
def test_auditor_defaults_to_global_default_domain(template_default_client: TestClient) -> None:
    """Authenticated half_operator user (not in role_defaults) falls back to global default."""
    resp = _chat(template_default_client, "Audit something", token=_make_token(None, "half_operator"))
    assert resp.status_code == 200
    assert resp.json()["domain_id"] == "template"


@pytest.mark.integration
def test_domain_authority_defaults_to_governed_domain(multi_client: TestClient) -> None:
    """admin user routes to the domain matching their governed_modules."""
    token = _make_token(None, "admin", governed_modules=["domain/tmpl/example-module/v1"])
    resp = _chat(multi_client, "Let me review my module", token=token)
    assert resp.status_code == 200
    assert resp.json()["domain_id"] == "template"


@pytest.mark.integration
def test_domain_authority_no_governed_modules_uses_global_default(
    template_default_client: TestClient,
) -> None:
    """admin with empty governed_modules falls back to global default."""
    resp = _chat(template_default_client, "Hello", token=_make_token(None, "admin", governed_modules=[]))
    assert resp.status_code == 200
    assert resp.json()["domain_id"] == "template"


@pytest.mark.integration
def test_root_role_default_overrides_global_default(template_default_client: TestClient) -> None:
    resp = _chat(template_default_client, "Hello", token=_make_token(None, "root"))
    assert resp.status_code == 200
    assert resp.json()["domain_id"] == "system"


@pytest.mark.integration
def test_unauthenticated_uses_unauthenticated_domain(template_default_client: TestClient) -> None:
    resp = _chat(template_default_client, "Hello")
    assert resp.status_code == 200
    assert resp.json()["domain_id"] == "template"


@pytest.mark.integration
def test_semantic_routing_never_broadens_unauthenticated_access(
    template_default_client: TestClient, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Message wording cannot route an anonymous caller into another domain."""
    calls: list[list[str] | None] = []

    def _spy(text, domain_map, accessible_domains=None):
        calls.append(accessible_domains)
        return {"domain_id": "system", "confidence": 1.0, "method": "glossary"}

    monkeypatch.setattr("lumina.core.nlp.classify_domain", _spy)

    resp = _chat(template_default_client, "show the system log")
    assert resp.status_code == 200
    assert resp.json()["domain_id"] == "template"
    assert calls == []

    resp = _chat(template_default_client, "show the system log", token=_make_token(None, "root"))
    assert resp.status_code == 200
    assert len(calls) == 1 and calls[0] is not None


@pytest.mark.integration
def test_root_explicit_system_domain_request(multi_client: TestClient) -> None:
    """system domain explicit request from root user reaches system domain."""
    token = _make_token(None, "root")
    resp = multi_client.post(
        "/api/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "message": "Tell me about RBAC",
            "deterministic_response": True,
            "domain_id": "system",
        },
    )
    assert resp.status_code == 200
    assert resp.json()["domain_id"] == "system"
