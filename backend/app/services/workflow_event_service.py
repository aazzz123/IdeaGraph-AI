from __future__ import annotations

import asyncio
from collections import defaultdict

from app.schemas.workflow import WorkflowEvent


class WorkflowEventService:
    def __init__(self) -> None:
        self._queues: dict[str, list[asyncio.Queue[str]]] = defaultdict(list)

    async def publish(self, event: WorkflowEvent) -> None:
        payload = f"data: {event.model_dump_json()}\n\n"
        for queue in list(self._queues[event.run_id]):
            await queue.put(payload)

    async def stream(self, run_id: str):
        queue: asyncio.Queue[str] = asyncio.Queue()
        self._queues[run_id].append(queue)
        try:
            while True:
                yield await queue.get()
        finally:
            self._queues[run_id].remove(queue)
