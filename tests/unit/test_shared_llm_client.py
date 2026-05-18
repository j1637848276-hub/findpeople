from __future__ import annotations

import pytest

from services._shared.llm.client import (
    DEFAULT_LITELLM_BASE_URL,
    build_litellm_client,
    build_litellm_headers,
    litellm_base_url_from_env,
)


def test_litellm_base_url_from_env_defaults_to_v1_endpoint(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("LITELLM_BASE_URL", raising=False)

    assert litellm_base_url_from_env() == DEFAULT_LITELLM_BASE_URL


def test_litellm_base_url_from_env_normalizes_missing_v1_suffix(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("LITELLM_BASE_URL", "http://litellm.recruit-platform:4000")

    assert litellm_base_url_from_env() == "http://litellm.recruit-platform:4000/v1"


def test_build_litellm_headers_requires_tenant_id() -> None:
    with pytest.raises(ValueError, match="tenant_id"):
        build_litellm_headers(tenant_id="")


def test_build_litellm_headers_passes_trace_and_langfuse_context() -> None:
    headers = build_litellm_headers(
        tenant_id="tenant-a",
        trace_id="trace-123",
        langfuse_session_id="candidate-session-456",
        prompt_version="resume-screening@2026-05-19",
    )

    assert headers == {
        "X-Tenant-Id": "tenant-a",
        "X-Trace-Id": "trace-123",
        "X-Langfuse-Session-Id": "candidate-session-456",
        "X-Prompt-Version": "resume-screening@2026-05-19",
    }


def test_build_litellm_client_requires_gateway_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LITELLM_API_KEY", raising=False)
    monkeypatch.delenv("LITELLM_MASTER_KEY", raising=False)

    with pytest.raises(RuntimeError, match="LITELLM_API_KEY"):
        build_litellm_client()


def test_build_litellm_client_uses_openai_compatible_litellm_endpoint(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("LITELLM_API_KEY", "test-litellm-key")
    monkeypatch.setenv("LITELLM_BASE_URL", "http://localhost:4000")

    client = build_litellm_client(
        default_headers=build_litellm_headers(
            tenant_id="tenant-a",
            trace_id="trace-123",
            langfuse_session_id="session-123",
        )
    )

    assert str(client.base_url) == "http://localhost:4000/v1/"
    assert client.api_key == "test-litellm-key"
    assert client.default_headers["X-Tenant-Id"] == "tenant-a"
    assert client.default_headers["X-Trace-Id"] == "trace-123"
    assert client.default_headers["X-Langfuse-Session-Id"] == "session-123"
