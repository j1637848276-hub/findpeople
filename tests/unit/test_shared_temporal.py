from __future__ import annotations

from typing import Any

import pytest

from services._shared.temporal import client as temporal_client
from services._shared.temporal.interceptors import (
    TemporalContext,
    build_temporal_headers,
    default_temporal_interceptors,
)


def test_temporal_connection_settings_default_to_local_recruit_namespace(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("TEMPORAL_ADDRESS", raising=False)
    monkeypatch.delenv("TEMPORAL_NAMESPACE", raising=False)

    assert temporal_client.temporal_address_from_env() == "localhost:7233"
    assert temporal_client.temporal_namespace_from_env() == "recruit"


def test_temporal_context_requires_tenant_id() -> None:
    with pytest.raises(ValueError, match="tenant_id"):
        TemporalContext(tenant_id="")


def test_build_temporal_headers_carries_tenant_trace_and_langfuse_context() -> None:
    headers = build_temporal_headers(
        TemporalContext(
            tenant_id="tenant-a",
            trace_id="trace-123",
            langfuse_session_id="session-456",
        )
    )

    assert headers == {
        "x-tenant-id": "tenant-a",
        "x-trace-id": "trace-123",
        "x-langfuse-session-id": "session-456",
    }


def test_default_temporal_interceptors_capture_context() -> None:
    context = TemporalContext(tenant_id="tenant-a", trace_id="trace-123")

    interceptors = default_temporal_interceptors(context)

    assert len(interceptors) == 1
    assert interceptors[0].context == context


async def test_get_client_is_singleton_per_address_namespace(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[dict[str, Any]] = []

    async def fake_connect(**kwargs: Any) -> dict[str, Any]:
        calls.append(kwargs)
        return {"client": len(calls)}

    monkeypatch.setattr(temporal_client, "_CLIENTS", {})
    monkeypatch.setattr(temporal_client, "_connect_temporal_client", fake_connect)

    first = await temporal_client.get_client(address="temporal:7233", namespace="recruit-dev")
    second = await temporal_client.get_client(address="temporal:7233", namespace="recruit-dev")

    assert first is second
    assert len(calls) == 1
    assert calls[0]["target_host"] == "temporal:7233"
    assert calls[0]["namespace"] == "recruit-dev"
    assert calls[0]["runtime"] is None
    assert [item.__class__.__name__ for item in calls[0]["interceptors"]] == ["TracingInterceptor"]
