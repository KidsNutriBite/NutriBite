import os
from typing import Any, Callable, List, Optional

from app.laao.batcher import NERMicroBatcher
from app.laao.config import LAAOConfig, WorkloadType
from app.laao.controller import FDACWSController
from app.laao.metrics import LAAOMetricsCollector
from app.laao.queues import WorkloadQueueManager


class LAAOOrchestrator:
    """Unified LAAO orchestration layer for NER, RAG, and Food Recognition."""

    def __init__(self, config: Optional[LAAOConfig] = None, enabled: Optional[bool] = None) -> None:
        self.config = config or LAAOConfig()
        if enabled is None:
            self.enabled = os.getenv("LAAO_ENABLED", "true").lower() != "false"
        else:
            self.enabled = enabled

        self.metrics = LAAOMetricsCollector(self.config.metrics)
        self.queue_manager = WorkloadQueueManager(self.config, metrics=self.metrics)
        self.controller = FDACWSController(self.queue_manager, config=self.config.controller)
        self._ner_single_fn: Optional[Callable[[Any], Any]] = None
        self.ner_batcher = NERMicroBatcher(
            self.queue_manager,
            batch_fn=self._dispatch_ner_batch,
            config=self.config.batcher,
        )
        self._started = False

    async def _dispatch_ner_batch(self, payloads: List[Any]) -> List[Any]:
        if self._ner_single_fn is None:
            raise RuntimeError("NER handler not registered")
        results: List[Any] = []
        for p in payloads:
            try:
                results.append(await self._ner_single_fn(p))
            except Exception as exc:
                results.append(exc)
        return results

    def start(self) -> None:
        if not self.enabled or self._started:
            return
        self.ner_batcher.start()
        self.queue_manager.start_all()
        self.controller.start()
        self._started = True

    async def stop(self) -> None:
        if not self._started:
            return
        await self.ner_batcher.stop()
        await self.controller.stop()
        await self.queue_manager.stop_all()
        self._started = False

    async def run_ner(
        self,
        fn: Callable[[Any], Any],
        payload: Any,
        request_id: Optional[str] = None,
    ) -> Any:
        if not self.enabled:
            return await fn(payload)
        if not self._started:
            self.start()
        self._ner_single_fn = fn
        return await self.ner_batcher.submit(payload, request_id=request_id)

    async def run_rag(
        self,
        fn: Callable[..., Any],
        *args: Any,
        request_id: Optional[str] = None,
        **kwargs: Any,
    ) -> Any:
        if not self.enabled:
            return await fn(*args, **kwargs)
        if not self._started:
            self.start()
        return await self.queue_manager.submit(
            WorkloadType.RAG, fn, *args, request_id=request_id, **kwargs
        )

    async def run_food(
        self,
        fn: Callable[..., Any],
        *args: Any,
        request_id: Optional[str] = None,
        **kwargs: Any,
    ) -> Any:
        if not self.enabled:
            return await fn(*args, **kwargs)
        if not self._started:
            self.start()
        return await self.queue_manager.submit(
            WorkloadType.FOOD_RECOGNITION, fn, *args, request_id=request_id, **kwargs
        )

    def status(self) -> dict:
        return {
            "enabled": self.enabled,
            "started": self._started,
            "metrics": self.metrics.snapshot_all(),
            "controller": self.controller.get_state(),
        }


laao_orchestrator = LAAOOrchestrator()
