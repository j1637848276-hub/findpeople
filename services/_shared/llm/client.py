from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Final

from openai import OpenAI

DEFAULT_LITELLM_BASE_URL: Final = "http://localhost:4000/v1"


def litellm_base_url_from_env(env: Mapping[str, str] | None = None) -> str:
    env_map = os.environ if env is None else env
    raw_base_url = env_map.get("LITELLM_BASE_URL", DEFAULT_LITELLM_BASE_URL).strip()
    return _normalize_openai_base_url(raw_base_url or DEFAULT_LITELLM_BASE_URL)


def litellm_api_key_from_env(env: Mapping[str, str] | None = None) -> str:
    env_map = os.environ if env is None else env
    raw_api_key = env_map.get("LITELLM_API_KEY") or env_map.get("LITELLM_MASTER_KEY")

    if raw_api_key is None or raw_api_key.strip() == "":
        raise RuntimeError("LITELLM_API_KEY must be set to call the LiteLLM gateway")

    return raw_api_key.strip()


def build_litellm_headers(
    *,
    tenant_id: str,
    trace_id: str | None = None,
    langfuse_session_id: str | None = None,
    prompt_version: str | None = None,
) -> dict[str, str]:
    normalized_tenant_id = tenant_id.strip()
    if normalized_tenant_id == "":
        raise ValueError("tenant_id is required for LiteLLM gateway calls")

    headers = {"X-Tenant-Id": normalized_tenant_id}
    _set_optional_header(headers, "X-Trace-Id", trace_id)
    _set_optional_header(headers, "X-Langfuse-Session-Id", langfuse_session_id)
    _set_optional_header(headers, "X-Prompt-Version", prompt_version)
    return headers


def build_litellm_client(
    *,
    api_key: str | None = None,
    base_url: str | None = None,
    default_headers: Mapping[str, str] | None = None,
    timeout: float = 60.0,
) -> OpenAI:
    resolved_api_key = _normalize_explicit_api_key(api_key)
    resolved_base_url = (
        _normalize_openai_base_url(base_url)
        if base_url is not None
        else litellm_base_url_from_env()
    )

    return OpenAI(
        api_key=resolved_api_key,
        base_url=resolved_base_url,
        default_headers=default_headers,
        timeout=timeout,
    )


def _normalize_openai_base_url(base_url: str) -> str:
    normalized = base_url.strip().rstrip("/")
    if normalized == "":
        normalized = DEFAULT_LITELLM_BASE_URL.rstrip("/")
    if normalized.endswith("/v1"):
        return normalized
    return f"{normalized}/v1"


def _normalize_explicit_api_key(api_key: str | None) -> str:
    if api_key is None:
        return litellm_api_key_from_env()
    if api_key.strip() == "":
        raise RuntimeError("LITELLM_API_KEY must be set to call the LiteLLM gateway")
    return api_key.strip()


def _set_optional_header(headers: dict[str, str], name: str, value: str | None) -> None:
    if value is not None and value.strip() != "":
        headers[name] = value.strip()
