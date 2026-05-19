from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import pytest

from services._shared.observability import langfuse_client


class FakeLangfuseClient:
    def __init__(self) -> None:
        self.observations: list[dict[str, Any]] = []
        self.prompts: list[dict[str, Any]] = []

    def start_as_current_observation(self, **kwargs: Any) -> Any:
        self.observations.append(kwargs)
        return fake_context({"observation": kwargs})

    def get_prompt(self, name: str, **kwargs: Any) -> dict[str, Any]:
        payload = {"name": name, **kwargs}
        self.prompts.append(payload)
        return payload


@contextmanager
def fake_context(value: dict[str, Any]) -> Iterator[dict[str, Any]]:
    yield value


def test_get_client_is_singleton(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_client = FakeLangfuseClient()
    calls = 0

    def fake_provider() -> FakeLangfuseClient:
        nonlocal calls
        calls += 1
        return fake_client

    monkeypatch.setattr(langfuse_client, "_CLIENT", None)
    monkeypatch.setattr(langfuse_client, "_langfuse_get_client", fake_provider)

    assert langfuse_client.get_client() is fake_client
    assert langfuse_client.get_client() is fake_client
    assert calls == 1


def test_trace_passes_valid_otel_trace_context_and_sanitized_metadata(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_client = FakeLangfuseClient()
    trace_id = "abcdef1234567890abcdef1234567890"
    monkeypatch.setattr(langfuse_client, "_CLIENT", fake_client)

    with langfuse_client.trace(
        name="resume-screening",
        tenant_id="tenant-a",
        trace_id=trace_id,
        session_id="candidate-session",
        prompt_version="resume-screening@1",
        metadata={
            "source": "unit-test",
            "candidate_email": "person@example.com",
            "nested": {"phone": "13800000000"},
        },
    ):
        pass

    assert fake_client.observations == [
        {
            "name": "resume-screening",
            "as_type": "span",
            "trace_context": {"trace_id": trace_id},
            "input": None,
            "output": None,
            "metadata": {
                "tenant_id": "tenant-a",
                "trace_id": trace_id,
                "session_id": "candidate-session",
                "prompt_version": "resume-screening@1",
                "source": "unit-test",
                "candidate_email": "[REDACTED]",
                "nested": {"phone": "[REDACTED]"},
            },
            "version": "resume-screening@1",
        }
    ]


def test_span_does_not_force_trace_context_for_non_otel_trace_id(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_client = FakeLangfuseClient()
    monkeypatch.setattr(langfuse_client, "_CLIENT", fake_client)

    with langfuse_client.span(
        name="parse-resume",
        tenant_id="tenant-a",
        trace_id="external-trace-id",
        metadata={"safe": True},
    ):
        pass

    assert fake_client.observations[0]["trace_context"] is None
    assert fake_client.observations[0]["metadata"] == {
        "tenant_id": "tenant-a",
        "trace_id": "external-trace-id",
        "safe": True,
    }


def test_get_prompt_fetches_production_by_default_and_specific_version(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_client = FakeLangfuseClient()
    monkeypatch.setattr(langfuse_client, "_CLIENT", fake_client)

    assert langfuse_client.get_prompt("resume-screening") == {
        "name": "resume-screening",
        "version": None,
        "label": "production",
        "type": "text",
        "cache_ttl_seconds": 300,
        "fallback": "",
    }
    assert langfuse_client.get_prompt("resume-screening", version=2) == {
        "name": "resume-screening",
        "version": 2,
        "label": None,
        "type": "text",
        "cache_ttl_seconds": 300,
        "fallback": "",
    }
