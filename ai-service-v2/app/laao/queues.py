import asyncio
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import inspect
import time
from typing import Any, Callable, Dict, Optional
import uuid

from app.laao.config import LAAOConfig, WorkloadQueueConfig, WorkloadType
from app.laao.metrics import LAAOMetricsCollector


class QueueFullError(Exception):
    """Raised when a workload's bounded queue is at capacity."""


class WorkloadTimeoutError(Exception):
    """Raised when a queued/executing workload exceeds its timeout."""


class AdaptiveConcurrencyGate:
    """
    Asyncio concurrency gate using Condition + counter so limits can be
    safely resized at runtime by the Phase 3 FDAC-WS controller.
    """

    def __init__(self, initial_limit: int) -> None:
        self._limit = max(1, int(initial_limit))
        self._active = 0
        self._condition = asyncio.Condition()

    @property
    def limit(self) -> int:
        return self._limit

    @property
    def active(self) -> int:
        return self._active

    async def set_limit(self, new_limit: int) -> None:
        async with self._condition:
            self._limit = max(1, int(new_limit))
            self._condition.notify_all()

    async def acquire(self) -> None:
        async with self._condition:
            while self._active >= self._limit:
                await self._condition.wait()
            self._active += 1

    async def release(self) -> None:
        async with self._condition:
            if self._active > 0:
                self._active -= 1
            self._condition.notify_all()


@dataclass
class QueuedTask:
    request_id: str
    fn: Callable[..., Any]
    args: tuple
    kwargs: dict
    future: asyncio.Future
    enqueued_at: float


class WorkloadQueue:
    """Independent bounded queue + resizable concurrency gate for one workload."""

    def __init__(
        self,
        workload: WorkloadType,
        config: WorkloadQueueConfig,
        metrics: LAAOMetricsCollector,
        executor: Optional[ThreadPoolExecutor] = None,
    ) -> None:
        self.workload = workload
        self.config = config
        self.metrics = metrics
        self._executor = executor
        self._queue: asyncio.Queue[QueuedTask] = asyncio.Queue(maxsize=max(1, config.queue_capacity))
        self.gate = AdaptiveConcurrencyGate(config.concurrency_limit)
        self._dispatcher_task: Optional[asyncio.Task] = None
        self._running = False

    def start(self) -> None:
        if not self._running:
            self._running = True
            self._dispatcher_task = asyncio.create_task(self._dispatch_loop())

    async def stop(self) -> None:
        self._running = False
        if self._dispatcher_task:
            self._dispatcher_task.cancel()
            try:
                await self._dispatcher_task
            except asyncio.CancelledError:
                pass
            self._dispatcher_task = None

    async def _dispatch_loop(self) -> None:
        while self._running:
            await self.gate.acquire()
            try:
                task = await self._queue.get()
            except asyncio.CancelledError:
                await self.gate.release()
                raise
            self.metrics.tracker(self.workload).set_queue_depth(self._queue.qsize())
            if task.future.cancelled():
                await self.gate.release()
                self._queue.task_done()
                continue
            asyncio.create_task(self._execute_task(task))

    async def _execute_task(self, task: QueuedTask) -> None:
        tracker = self.metrics.tracker(self.workload)
        tracker.record_start()
        t0 = time.monotonic()
        success = False
        is_timeout = False
        try:
            if inspect.iscoroutinefunction(task.fn):
                coro = task.fn(*task.args, **task.kwargs)
            else:
                loop = asyncio.get_running_loop()
                coro = loop.run_in_executor(self._executor, lambda: task.fn(*task.args, **task.kwargs))

            result = await asyncio.wait_for(coro, timeout=self.config.timeout_seconds)
            if not task.future.done():
                task.future.set_result(result)
            success = True
        except asyncio.TimeoutError:
            is_timeout = True
            if not task.future.done():
                task.future.set_exception(
                    WorkloadTimeoutError(f"{self.workload.value} request {task.request_id} timed out")
                )
        except asyncio.CancelledError:
            if not task.future.done():
                task.future.cancel()
        except Exception as exc:
            if not task.future.done():
                task.future.set_exception(exc)
        finally:
            latency_ms = (time.monotonic() - t0) * 1000.0
            tracker.record_finish(latency_ms=latency_ms, success=success, is_timeout=is_timeout)
            await self.gate.release()
            self._queue.task_done()

    async def submit(
        self,
        fn: Callable[..., Any],
        *args: Any,
        request_id: Optional[str] = None,
        **kwargs: Any,
    ) -> Any:
        if not self._running:
            self.start()
        if self._queue.full():
            raise QueueFullError(f"{self.workload.value} queue is full (capacity={self.config.queue_capacity})")

        loop = asyncio.get_running_loop()
        fut = loop.create_future()
        task = QueuedTask(
            request_id=request_id or str(uuid.uuid4()),
            fn=fn,
            args=args,
            kwargs=kwargs,
            future=fut,
            enqueued_at=time.monotonic(),
        )
        self._queue.put_nowait(task)
        self.metrics.tracker(self.workload).set_queue_depth(self._queue.qsize())
        return await fut


class WorkloadQueueManager:
    """Manages independent bounded queues for NER, RAG, and Food Recognition."""

    def __init__(
        self,
        config: Optional[LAAOConfig] = None,
        metrics: Optional[LAAOMetricsCollector] = None,
    ) -> None:
        self.config = config or LAAOConfig()
        self.metrics = metrics or LAAOMetricsCollector(self.config.metrics)
        self._executor = ThreadPoolExecutor(max_workers=max(1, self.config.sync_worker_threads))
        self.queues: Dict[WorkloadType, WorkloadQueue] = {
            wt: WorkloadQueue(wt, q_cfg, self.metrics, executor=self._executor)
            for wt, q_cfg in self.config.workloads.items()
        }

    def start_all(self) -> None:
        for q in self.queues.values():
            q.start()

    async def stop_all(self) -> None:
        for q in self.queues.values():
            await q.stop()
        self._executor.shutdown(wait=False)

    async def submit(
        self,
        workload: WorkloadType,
        fn: Callable[..., Any],
        *args: Any,
        request_id: Optional[str] = None,
        **kwargs: Any,
    ) -> Any:
        return await self.queues[workload].submit(fn, *args, request_id=request_id, **kwargs)
