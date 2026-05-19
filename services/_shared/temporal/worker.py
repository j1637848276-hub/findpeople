from __future__ import annotations

from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from temporalio.client import Client
from temporalio.worker import Worker

from services._shared.temporal.client import get_client


def create_worker(
    client: Client,
    *,
    task_queue: str,
    workflows: Sequence[type],
    activities: Sequence[Callable[..., Any]],
    max_activity_workers: int = 32,
) -> Worker:
    if task_queue.strip() == "":
        raise ValueError("task_queue is required for Temporal worker")

    activity_executor = ThreadPoolExecutor(max_workers=max_activity_workers)
    return Worker(
        client,
        task_queue=task_queue,
        workflows=list(workflows),
        activities=list(activities),
        activity_executor=activity_executor,
    )


async def run_worker(
    *,
    task_queue: str,
    workflows: Sequence[type],
    activities: Sequence[Callable[..., Any]],
    address: str | None = None,
    namespace: str | None = None,
) -> None:
    client = await get_client(address=address, namespace=namespace)
    worker = create_worker(
        client,
        task_queue=task_queue,
        workflows=workflows,
        activities=activities,
    )
    await worker.run()
