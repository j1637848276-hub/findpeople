from __future__ import annotations

import re
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from typing import Any, Literal

_CLIENT: Any | None = None
_OTEL_TRACE_ID_RE = re.compile(r"^[0-9a-f]{32}$")
_PII_KEY_MARKERS = (
    "candidate_email",
    "candidate_name",
    "candidate_phone",
    "email",
    "full_name",
    "id_card",
    "mobile",
    "person_name",
    "phone",
    "raw_resume",
    "resume",
)


def get_client() -> Any:
    global _CLIENT
    if _CLIENT is None:
        _CLIENT = _langfuse_get_client()
    return _CLIENT


@contextmanager
def trace(
    *,
    name: str,
    tenant_id: str,
    trace_id: str | None = None,
    session_id: str | None = None,
    prompt_version: str | None = None,
    metadata: Mapping[str, Any] | None = None,
    input: Any | None = None,
    output: Any | None = None,
) -> Iterator[Any]:
    with _observation(
        name=name,
        tenant_id=tenant_id,
        trace_id=trace_id,
        session_id=session_id,
        prompt_version=prompt_version,
        metadata=metadata,
        input=input,
        output=output,
        as_type="span",
    ) as observation:
        yield observation


@contextmanager
def span(
    *,
    name: str,
    tenant_id: str,
    trace_id: str | None = None,
    metadata: Mapping[str, Any] | None = None,
    input: Any | None = None,
    output: Any | None = None,
) -> Iterator[Any]:
    with _observation(
        name=name,
        tenant_id=tenant_id,
        trace_id=trace_id,
        session_id=None,
        prompt_version=None,
        metadata=metadata,
        input=input,
        output=output,
        as_type="span",
    ) as observation:
        yield observation


def get_prompt(
    name: str,
    *,
    version: int | None = None,
    label: str | None = None,
    prompt_type: Literal["text", "chat"] = "text",
    cache_ttl_seconds: int = 300,
    fallback: str | list[dict[str, str]] | None = "",
) -> Any:
    if version is not None and label is not None:
        raise ValueError("Specify either version or label, not both")

    resolved_label = label if version is None else None
    if resolved_label is None and version is None:
        resolved_label = "production"

    return get_client().get_prompt(
        name,
        version=version,
        label=resolved_label,
        type=prompt_type,
        cache_ttl_seconds=cache_ttl_seconds,
        fallback=fallback,
    )


@contextmanager
def _observation(
    *,
    name: str,
    tenant_id: str,
    trace_id: str | None,
    session_id: str | None,
    prompt_version: str | None,
    metadata: Mapping[str, Any] | None,
    input: Any | None,
    output: Any | None,
    as_type: Literal["span", "generation", "event"],
) -> Iterator[Any]:
    if tenant_id.strip() == "":
        raise ValueError("tenant_id is required for Langfuse observations")

    observation_metadata = _build_metadata(
        tenant_id=tenant_id,
        trace_id=trace_id,
        session_id=session_id,
        prompt_version=prompt_version,
        metadata=metadata,
    )

    with get_client().start_as_current_observation(
        name=name,
        as_type=as_type,
        trace_context=_trace_context(trace_id),
        input=input,
        output=output,
        metadata=observation_metadata,
        version=prompt_version,
    ) as observation:
        yield observation


def _build_metadata(
    *,
    tenant_id: str,
    trace_id: str | None,
    session_id: str | None,
    prompt_version: str | None,
    metadata: Mapping[str, Any] | None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {"tenant_id": tenant_id.strip()}
    _set_optional(payload, "trace_id", trace_id)
    _set_optional(payload, "session_id", session_id)
    _set_optional(payload, "prompt_version", prompt_version)

    if metadata:
        payload.update(_redact_pii(metadata))

    return payload


def _redact_pii(value: Any, key: str | None = None) -> Any:
    if key is not None and _is_pii_key(key):
        return "[REDACTED]"

    if isinstance(value, Mapping):
        return {
            str(item_key): _redact_pii(item_value, str(item_key))
            for item_key, item_value in value.items()
        }

    if isinstance(value, list):
        return [_redact_pii(item) for item in value]

    return value


def _trace_context(trace_id: str | None) -> dict[str, str] | None:
    if trace_id is None:
        return None

    normalized = trace_id.strip().lower()
    if _OTEL_TRACE_ID_RE.match(normalized):
        return {"trace_id": normalized}
    return None


def _set_optional(payload: dict[str, Any], key: str, value: str | None) -> None:
    if value is not None and value.strip() != "":
        payload[key] = value.strip()


def _is_pii_key(key: str) -> bool:
    normalized = key.lower()
    return any(marker in normalized for marker in _PII_KEY_MARKERS)


def _langfuse_get_client() -> Any:
    from langfuse import get_client as langfuse_get_client

    return langfuse_get_client()
