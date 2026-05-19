from __future__ import annotations

import os
from collections.abc import Sequence
from typing import Final

from temporalio.client import Client, Interceptor
from temporalio.contrib.opentelemetry import TracingInterceptor
from temporalio.runtime import Runtime

DEFAULT_TEMPORAL_ADDRESS: Final = "localhost:7233"
DEFAULT_TEMPORAL_NAMESPACE: Final = "recruit"

_CLIENTS: dict[tuple[str, str], Client] = {}


def temporal_address_from_env() -> str:
    return (
        os.environ.get("TEMPORAL_ADDRESS", DEFAULT_TEMPORAL_ADDRESS).strip()
        or DEFAULT_TEMPORAL_ADDRESS
    )


def temporal_namespace_from_env() -> str:
    return (
        os.environ.get("TEMPORAL_NAMESPACE", DEFAULT_TEMPORAL_NAMESPACE).strip()
        or DEFAULT_TEMPORAL_NAMESPACE
    )


async def get_client(
    *,
    address: str | None = None,
    namespace: str | None = None,
    interceptors: Sequence[Interceptor] | None = None,
    runtime: Runtime | None = None,
) -> Client:
    resolved_address = (address or temporal_address_from_env()).strip()
    resolved_namespace = (namespace or temporal_namespace_from_env()).strip()
    cache_key = (resolved_address, resolved_namespace)

    if cache_key not in _CLIENTS:
        _CLIENTS[cache_key] = await _connect_temporal_client(
            target_host=resolved_address,
            namespace=resolved_namespace,
            interceptors=list(interceptors)
            if interceptors is not None
            else default_client_interceptors(),
            runtime=runtime,
        )

    return _CLIENTS[cache_key]


async def _connect_temporal_client(
    *,
    target_host: str,
    namespace: str,
    interceptors: Sequence[Interceptor],
    runtime: Runtime | None,
) -> Client:
    return await Client.connect(
        target_host,
        namespace=namespace,
        interceptors=interceptors,
        runtime=runtime,
    )


def default_client_interceptors() -> list[Interceptor]:
    return [TracingInterceptor()]
