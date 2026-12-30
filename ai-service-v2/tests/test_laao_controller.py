import pytest

from app.laao.config import FDACWSConfig, LAAOConfig, MetricsConfig, WorkloadQueueConfig, WorkloadType
from app.laao.controller import FDACWSController
from app.laao.metrics import LAAOMetricsCollector
from app.laao.queues import WorkloadQueueManager


class FakeClock:
    def __init__(self, start: float = 100.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


@pytest.mark.anyio
async def test_healthy_load_increases_and_respects_k_max():
    clock = FakeClock()
    cfg = LAAOConfig(
        metrics=MetricsConfig(enable_system_metrics=False),
        workloads={
            WorkloadType.NER: WorkloadQueueConfig(concurrency_limit=2, queue_capacity=20, k_min=1, k_max=4, latency_target_ms=250.0),
            WorkloadType.RAG: WorkloadQueueConfig(concurrency_limit=2, queue_capacity=10, k_min=1, k_max=4, latency_target_ms=1000.0),
            WorkloadType.FOOD_RECOGNITION: WorkloadQueueConfig(concurrency_limit=2, queue_capacity=5, k_min=1, k_max=4, latency_target_ms=1000.0),
        },
        controller=FDACWSConfig(cooldown_seconds=5.0),
    )
    metrics = LAAOMetricsCollector(cfg.metrics, clock=clock)
    mgr = WorkloadQueueManager(cfg, metrics=metrics)
    ctrl = FDACWSController(mgr, clock=clock)

    metrics.tracker(WorkloadType.NER).record_finish(latency_ms=50.0, success=True)
    d1 = await ctrl.step()
    assert d1[WorkloadType.NER].new_k == 3
    assert d1[WorkloadType.NER].action == "increase"

    # Cooldown prevents immediate second increase
    d_cd = await ctrl.step()
    assert d_cd[WorkloadType.NER].new_k == 3
    assert d_cd[WorkloadType.NER].reason == "cooldown"

    clock.advance(6.0)
    d2 = await ctrl.step()
    assert d2[WorkloadType.NER].new_k == 4

    clock.advance(6.0)
    d3 = await ctrl.step()
    assert d3[WorkloadType.NER].new_k == 4  # capped at k_max=4


@pytest.mark.anyio
async def test_overload_latency_queue_and_error_decrease_to_k_min():
    clock = FakeClock()
    cfg = LAAOConfig(
        metrics=MetricsConfig(enable_system_metrics=False),
        workloads={
            WorkloadType.NER: WorkloadQueueConfig(concurrency_limit=6, queue_capacity=10, k_min=1, k_max=10, latency_target_ms=100.0),
            WorkloadType.RAG: WorkloadQueueConfig(concurrency_limit=6, queue_capacity=10, k_min=1, k_max=10, latency_target_ms=100.0),
            WorkloadType.FOOD_RECOGNITION: WorkloadQueueConfig(concurrency_limit=6, queue_capacity=10, k_min=1, k_max=10, latency_target_ms=100.0),
        },
        controller=FDACWSConfig(cooldown_seconds=2.0, beta=0.7),
    )
    metrics = LAAOMetricsCollector(cfg.metrics, clock=clock)
    mgr = WorkloadQueueManager(cfg, metrics=metrics)
    ctrl = FDACWSController(mgr, clock=clock)

    # High latency on NER
    metrics.tracker(WorkloadType.NER).record_finish(latency_ms=400.0, success=True)
    # Queue saturation on RAG
    metrics.tracker(WorkloadType.RAG).set_queue_depth(9)
    # High error rate on FOOD
    metrics.tracker(WorkloadType.FOOD_RECOGNITION).record_finish(latency_ms=50.0, success=False)

    decisions = await ctrl.step()
    assert decisions[WorkloadType.NER].new_k == 4  # floor(0.7 * 6) = 4
    assert decisions[WorkloadType.RAG].new_k == 4
    assert decisions[WorkloadType.FOOD_RECOGNITION].new_k == 4
