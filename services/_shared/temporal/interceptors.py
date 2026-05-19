from __future__ import annotations

from dataclasses import dataclass

from temporalio.client import Interceptor as ClientInterceptor
from temporalio.worker import Interceptor as WorkerInterceptor


@dataclass(frozen=True)
class TemporalContext:
    tenant_id: str
    trace_id: str | None = None
    langfuse_session_id: str | None = None

    def __post_init__(self) -> None:
        if self.tenant_id.strip() == "":
            raise ValueError("tenant_id is required for Temporal context propagation")

        object.__setattr__(self, "tenant_id", self.tenant_id.strip())
        if self.trace_id is not None:
            object.__setattr__(self, "trace_id", self.trace_id.strip() or None)
        if self.langfuse_session_id is not None:
            object.__setattr__(
                self,
                "langfuse_session_id",
                self.langfuse_session_id.strip() or None,
            )


@dataclass
class ContextPropagationInterceptor(ClientInterceptor, WorkerInterceptor):
    context: TemporalContext


def build_temporal_headers(context: TemporalContext) -> dict[str, str]:
    headers = {"x-tenant-id": context.tenant_id}
    _set_optional(headers, "x-trace-id", context.trace_id)
    _set_optional(headers, "x-langfuse-session-id", context.langfuse_session_id)
    return headers


def build_workflow_memo(context: TemporalContext) -> dict[str, str]:
    memo = {"tenant_id": context.tenant_id}
    _set_optional(memo, "trace_id", context.trace_id)
    _set_optional(memo, "langfuse_session_id", context.langfuse_session_id)
    return memo


def default_temporal_interceptors(
    context: TemporalContext | None = None,
) -> list[ContextPropagationInterceptor]:
    if context is None:
        return []
    return [ContextPropagationInterceptor(context=context)]


def _set_optional(payload: dict[str, str], key: str, value: str | None) -> None:
    if value is not None and value.strip() != "":
        payload[key] = value.strip()
