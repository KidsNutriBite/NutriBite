from collections import deque
from dataclasses import dataclass
import math
import threading
import time
from typing import Callable, Deque, Dict, Optional, Tuple

from app.laao.config import MetricsConfig, WorkloadType
from app.utils.logger import logger

try:
    import psutil  # type: ignore
    _PSUTIL_AVAILABLE = True
except ImportError:
    psutil = None
    _PSUTIL_AVAILABLE = False


@dataclass
class WorkloadSnapshot:
    workload: str
    active_requests: int
    completed_requests: int
    failed_requests: int
    timeout_count: int
    queue_depth: int
    throughput_rps: float
    p50_latency_ms: float
    p95_latency_ms: float
    p99_latency_ms: float
    error_rate: float
    sample_count: int


@dataclass
class SystemSnapshot:
    cpu_percent: Optional[float]
    memory_percent: Optional[float]
    memory_rss_mb: Optional[float]


def _percentile(sorted_values: list[float], pct: float) -> float:
    if not sorted_values:
        return 0.0
    if len(sorted_values) == 1:
        return float(sorted_values[0])
    idx = (len(sorted_values) - 1) * (pct / 100.0)
    lo = math.floor(idx)
    hi = math.ceil(idx)
    if lo == hi:
        return float(sorted_values[lo])
    frac = idx - lo
    return float(sorted_values[lo] * (1.0 - frac) + sorted_values[hi] * frac)


class WorkloadMetricsTracker:
    """Bounded rolling-window metrics tracker for a single AI workload."""

    def __init__(
        self,
        workload: WorkloadType,
        config: MetricsConfig,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.workload = workload
        self.config = config
        self._clock = clock
        self._lock = threading.Lock()
        self._active = 0
        self._completed = 0
        self._failed = 0
        self._timeouts = 0
        self._queue_depth = 0
        # Each entry: (timestamp, latency_ms, success, is_timeout)
        self._samples: Deque[Tuple[float, float, bool, bool]] = deque(
            maxlen=max(1, config.max_samples)
        )

    def _prune(self, now: float) -> None:
        cutoff = now - max(0.001, self.config.window_seconds)
        while self._samples and self._samples[0][0] < cutoff:
            self._samples.popleft()

    def set_queue_depth(self, depth: int) -> None:
        with self._lock:
            self._queue_depth = max(0, int(depth))

    def record_start(self) -> None:
        with self._lock:
            self._active += 1

    def record_finish(
        self,
        latency_ms: float,
        success: bool = True,
        is_timeout: bool = False,
    ) -> None:
        now = self._clock()
        safe_latency = max(0.0, float(latency_ms)) if math.isfinite(latency_ms) else 0.0
        with self._lock:
            if self._active > 0:
                self._active -= 1
            if success:
                self._completed += 1
            else:
                self._failed += 1
            if is_timeout:
                self._timeouts += 1
            self._samples.append((now, safe_latency, bool(success), bool(is_timeout)))
            self._prune(now)

    def snapshot(self) -> WorkloadSnapshot:
        now = self._clock()
        with self._lock:
            self._prune(now)
            samples = list(self._samples)
            active = self._active
            completed = self._completed
            failed = self._failed
            timeouts = self._timeouts
            queue_depth = self._queue_depth

        latencies = sorted(s[1] for s in samples)
        total_in_window = len(samples)
        failures_in_window = sum(1 for s in samples if not s[2])
        error_rate = (failures_in_window / total_in_window) if total_in_window > 0 else 0.0
        window_sec = max(0.001, self.config.window_seconds)
        throughput_rps = total_in_window / window_sec

        return WorkloadSnapshot(
            workload=self.workload.value,
            active_requests=active,
            completed_requests=completed,
            failed_requests=failed,
            timeout_count=timeouts,
            queue_depth=queue_depth,
            throughput_rps=round(throughput_rps, 4),
            p50_latency_ms=round(_percentile(latencies, 50.0), 3),
            p95_latency_ms=round(_percentile(latencies, 95.0), 3),
            p99_latency_ms=round(_percentile(latencies, 99.0), 3),
            error_rate=round(error_rate, 4),
            sample_count=total_in_window,
        )


class LAAOMetricsCollector:
    """Central metrics collector for NER, RAG, Food Recognition, and system resources."""

    def __init__(
        self,
        config: Optional[MetricsConfig] = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.config = config or MetricsConfig()
        self._clock = clock
        self._trackers: Dict[WorkloadType, WorkloadMetricsTracker] = {
            wt: WorkloadMetricsTracker(wt, self.config, clock=self._clock)
            for wt in WorkloadType
        }

    def tracker(self, workload: WorkloadType) -> WorkloadMetricsTracker:
        return self._trackers[workload]

    def get_system_snapshot(self) -> SystemSnapshot:
        if not self.config.enable_system_metrics or not _PSUTIL_AVAILABLE:
            return SystemSnapshot(cpu_percent=None, memory_percent=None, memory_rss_mb=None)
        try:
            cpu = float(psutil.cpu_percent(interval=None))
            vm = psutil.virtual_memory()
            proc = psutil.Process()
            rss_mb = proc.memory_info().rss / (1024 * 1024)
            return SystemSnapshot(
                cpu_percent=round(cpu, 2),
                memory_percent=round(float(vm.percent), 2),
                memory_rss_mb=round(float(rss_mb), 2),
            )
        except Exception as exc:
            logger.warning(f"LAAO system metrics unavailable: {exc}")
            return SystemSnapshot(cpu_percent=None, memory_percent=None, memory_rss_mb=None)

    def snapshot_all(self) -> dict:
        return {
            "system": self.get_system_snapshot().__dict__,
            "workloads": {
                wt.value: self._trackers[wt].snapshot().__dict__
                for wt in WorkloadType
            },
        }
