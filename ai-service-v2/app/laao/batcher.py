import asyncio
from dataclasses import dataclass
import inspect
from typing import Any, Callable, List, Optional
import uuid

from app.laao.config import BatcherConfig, WorkloadType
from app.laao.queues import WorkloadQueueManager


@dataclass
class BatchItem:
    request_id: str
    payload: Any
    future: asyncio.Future


class NERMicroBatcher:
    """
    Collects NER requests and flushes them as micro-batches when either
    max_batch_size or max_wait_ms is reached, executing through WorkloadQueueManager.
    """

    def __init__(
        self,
        queue_manager: WorkloadQueueManager,
        batch_fn: Callable[[List[Any]], Any],
        config: Optional[BatcherConfig] = None,
    ) -> None:
        self.queue_manager = queue_manager
        self.batch_fn = batch_fn
        self.config = config or queue_manager.config.batcher
        self._pending: List[BatchItem] = []
        self._lock = asyncio.Lock()
        self._timer_task: Optional[asyncio.Task] = None
        self._stopped = False

    def start(self) -> None:
        self._stopped = False

    async def submit(self, payload: Any, request_id: Optional[str] = None) -> Any:
        if self._stopped:
            raise RuntimeError("NERMicroBatcher is stopped")

        loop = asyncio.get_running_loop()
        fut = loop.create_future()
        item = BatchItem(
            request_id=request_id or str(uuid.uuid4()),
            payload=payload,
            future=fut,
        )

        batch_to_flush: Optional[List[BatchItem]] = None
        async with self._lock:
            self._pending.append(item)
            if len(self._pending) >= max(1, self.config.max_batch_size):
                batch_to_flush = self._pending
                self._pending = []
                if self._timer_task and not self._timer_task.done():
                    self._timer_task.cancel()
                    self._timer_task = None
            elif self._timer_task is None or self._timer_task.done():
                self._timer_task = asyncio.create_task(self._wait_and_flush())

        if batch_to_flush is not None:
            asyncio.create_task(self._execute_batch(batch_to_flush))

        return await fut

    async def _wait_and_flush(self) -> None:
        try:
            await asyncio.sleep(max(0.001, self.config.max_wait_ms / 1000.0))
            async with self._lock:
                if not self._pending:
                    return
                batch = self._pending
                self._pending = []
                self._timer_task = None
            await self._execute_batch(batch)
        except asyncio.CancelledError:
            pass

    async def _execute_batch(self, batch: List[BatchItem]) -> None:
        payloads = [item.payload for item in batch]

        async def _run_batch() -> List[Any]:
            if inspect.iscoroutinefunction(self.batch_fn):
                return await self.batch_fn(payloads)
            return self.batch_fn(payloads)

        try:
            results = await self.queue_manager.submit(
                WorkloadType.NER,
                _run_batch,
                request_id=f"batch-{batch[0].request_id}",
            )
            if len(results) != len(batch):
                raise ValueError(f"Batch result length {len(results)} != {len(batch)}")
            for item, res in zip(batch, results):
                if not item.future.done():
                    if isinstance(res, Exception):
                        item.future.set_exception(res)
                    else:
                        item.future.set_result(res)
        except Exception as exc:
            for item in batch:
                if not item.future.done():
                    item.future.set_exception(exc)

    async def stop(self) -> None:
        self._stopped = True
        async with self._lock:
            if self._timer_task and not self._timer_task.done():
                self._timer_task.cancel()
                self._timer_task = None
            remaining = self._pending
            self._pending = []
        if remaining:
            await self._execute_batch(remaining)
