from __future__ import annotations

import asyncio
import os

from recruit_flow_svc.workflows.hello import HelloWorkflow, say_hello
from services._shared.temporal.worker import run_worker

DEFAULT_TASK_QUEUE = "recruit-flow-local"


async def main() -> None:
    await run_worker(
        task_queue=os.environ.get("TEMPORAL_TASK_QUEUE", DEFAULT_TASK_QUEUE),
        workflows=[HelloWorkflow],
        activities=[say_hello],
    )


if __name__ == "__main__":
    asyncio.run(main())
