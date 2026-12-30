import math
from app.laao.config import MetricsConfig, WorkloadType
from app.laao.metrics import LAAOMetricsCollector


class FakeClock:
    def __init__(self, start: float = 100.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


def test_metric_updates_and_percentiles():
    clock = FakeClock()
    collector = LAAOMetricsCollector(
        config=MetricsConfig(window_seconds=60.0, max_samples=100),
        clock=clock,
    )
    ner = collector.tracker(WorkloadType.NER)

    for lat in [10.0, 20.0, 30.0, 40.0, 100.0]:
        ner.record_start()
        ner.record_finish(latency_ms=lat, success=True)

    snap = ner.snapshot()
    assert snap.active_requests == 0
    assert snap.completed_requests == 5
    assert snap.failed_requests == 0
    assert snap.p50_latency_ms == 30.0
    assert snap.p95_latency_ms >= 88.0
    assert snap.p99_latency_ms >= 97.0
    assert snap.error_rate == 0.0


def test_rolling_window_expiration_and_max_samples():
    clock = FakeClock()
    collector = LAAOMetricsCollector(
        config=MetricsConfig(window_seconds=10.0, max_samples=3),
        clock=clock,
    )
    rag = collector.tracker(WorkloadType.RAG)

    for lat in [10.0, 20.0, 30.0, 40.0]:
        rag.record_finish(latency_ms=lat, success=True)

    # Bounded by max_samples=3 -> [20, 30, 40]
    assert rag.snapshot().sample_count == 3

    # Advance past window_seconds=10.0
    clock.advance(11.0)
    assert rag.snapshot().sample_count == 0
    assert rag.snapshot().throughput_rps == 0.0


def test_error_and_timeout_tracking():
    clock = FakeClock()
    collector = LAAOMetricsCollector(clock=clock)
    food = collector.tracker(WorkloadType.FOOD_RECOGNITION)

    food.record_start()
    food.record_finish(latency_ms=50.0, success=True)
    food.record_start()
    food.record_finish(latency_ms=5000.0, success=False, is_timeout=True)

    snap = food.snapshot()
    assert snap.completed_requests == 1
    assert snap.failed_requests == 1
    assert snap.timeout_count == 1
    assert snap.error_rate == 0.5


def test_multiple_workloads_and_invalid_values():
    clock = FakeClock()
    collector = LAAOMetricsCollector(
        config=MetricsConfig(enable_system_metrics=False),
        clock=clock,
    )
    ner = collector.tracker(WorkloadType.NER)
    rag = collector.tracker(WorkloadType.RAG)

    ner.record_finish(latency_ms=-25.0, success=True)
    ner.record_finish(latency_ms=math.nan, success=True)
    rag.set_queue_depth(-5)

    assert ner.snapshot().p50_latency_ms == 0.0
    assert rag.snapshot().queue_depth == 0
    sys_snap = collector.get_system_snapshot()
    assert sys_snap.cpu_percent is None
    assert sys_snap.memory_percent is None
