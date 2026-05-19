from __future__ import annotations

import asyncio
import os
from uuid import uuid4

from recruit_flow_svc.workflows.hello import HelloWorkflow
from services._shared.temporal.client import get_client
from services._shared.temporal.interceptors import (
    TemporalContext,
    build_temporal_headers,
    build_workflow_memo,
)


async def main() -> None:
    name = os.environ.get("HELLO_NAME", "world")
    task_queue = os.environ.get("TEMPORAL_TASK_QUEUE", "recruit-flow-local")
    context = TemporalContext(
        tenant_id=os.environ.get("DEFAULT_TENANT_ID", "local-dev"),
        trace_id=os.environ.get("TRACE_ID"),
        langfuse_session_id=os.environ.get("LANGFUSE_SESSION_ID"),
    )

    client = await get_client()
    result = await client.execute_workflow(
        HelloWorkflow.run,
        name,
        id=f"hello-{uuid4()}",
        task_queue=task_queue,
        memo=build_workflow_memo(context),
        rpc_metadata=build_temporal_headers(context),
    )
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
