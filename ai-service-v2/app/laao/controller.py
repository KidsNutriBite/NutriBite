import asyncio
import math
import time
from dataclasses import dataclass
from typing import Callable, Dict, Optional

from app.laao.config import FDACWSConfig, WorkloadType
from app.laao.queues import WorkloadQueueManager
from app.utils.logger import logger


@dataclass
class ControllerDecision:
    workload: str
    previous_k: int
    new_k: int
    pressure: float
    smoothed_latency_ms: float
    queue_depth: int
    error_rate: float
    cpu_percent: Optional[float]
    action: str  # "increase", "decrease", "hold"
    reason: str


class FDACWSController:
    """
    Feedback-Driven Adaptive Concurrency and Workload Scheduling (FDAC-WS).
    Computes normalized workload pressure and adjusts per-workload concurrency
    using AIMD-inspired rules with EMA smoothing and cooldown protection.
    """

    def __init__(
        self,
        queue_manager: WorkloadQueueManager,
        config: Optional[FDACWSConfig] = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.queue_manager = queue_manager
        self.config = config or queue_manager.config.controller
        self._clock = clock
        self._smoothed_latency: Dict[WorkloadType, float] = {wt: 0.0 for wt in WorkloadType}
        self._last_adjustment_at: Dict[WorkloadType, float] = {wt: -1e9 for wt in WorkloadType}
        self._last_decisions: Dict[WorkloadType, ControllerDecision] = {}
        self._task: Optional[asyncio.Task] = None
        self._running = False

    def compute_pressure(
        self,
        latency_ms: float,
        latency_target_ms: float,
        queue_depth: int,
        queue_capacity: int,
        error_rate: float,
    ) -> float:
        l_target = max(1e-6, float(latency_target_ms))
        q_max = max(1, int(queue_capacity))
        e_target = max(1e-6, float(self.config.error_rate_target))

        l_term = self.config.w_latency * (max(0.0, float(latency_ms)) / l_target)
        q_term = self.config.w_queue * (max(0, int(queue_depth)) / q_max)
        e_term = self.config.w_error * (max(0.0, float(error_rate)) / e_target)
        return round(l_term + q_term + e_term, 4)

    def _smooth_latency(self, workload: WorkloadType, raw_p95: float) -> float:
        alpha = min(1.0, max(0.05, self.config.ema_alpha))
        prev = self._smoothed_latency[workload]
        if prev <= 0.0:
            smoothed = float(raw_p95)
        else:
            smoothed = alpha * float(raw_p95) + (1.0 - alpha) * prev
        self._smoothed_latency[workload] = smoothed
        return smoothed

    def is_overloaded(
        self,
        pressure: float,
        cpu_percent: Optional[float],
        error_rate: float,
        queue_ratio: float,
    ) -> Optional[str]:
        if cpu_percent is not None and cpu_percent >= self.config.cpu_overload_percent:
            return f"cpu_overload({cpu_percent:.1f}%)"
        if error_rate >= self.config.error_rate_overload:
            return f"error_overload({error_rate:.3f})"
        if queue_ratio >= self.config.queue_saturation_ratio:
            return f"queue_saturated({queue_ratio:.2f})"
        if pressure >= self.config.pressure_overload_threshold:
            return f"pressure_overload({pressure:.3f})"
        return None

    def is_healthy(
        self,
        pressure: float,
        cpu_percent: Optional[float],
        error_rate: float,
        queue_ratio: float,
    ) -> bool:
        cpu_ok = cpu_percent is None or cpu_percent <= self.config.cpu_healthy_percent
        return (
            cpu_ok
            and pressure <= self.config.pressure_healthy_threshold
            and error_rate < self.config.error_rate_target
            and queue_ratio < self.config.queue_saturation_ratio
        )

    async def step(self) -> Dict[WorkloadType, ControllerDecision]:
        now = self._clock()
        sys_snap = self.queue_manager.metrics.get_system_snapshot()
        cpu = sys_snap.cpu_percent
        decisions: Dict[WorkloadType, ControllerDecision] = {}

        for wt, wq in self.queue_manager.queues.items():
            snap = self.queue_manager.metrics.tracker(wt).snapshot()
            q_cfg = wq.config
            current_k = wq.gate.limit

            smoothed_lat = self._smooth_latency(wt, snap.p95_latency_ms)
            pressure = self.compute_pressure(
                latency_ms=smoothed_lat,
                latency_target_ms=q_cfg.latency_target_ms,
                queue_depth=snap.queue_depth,
                queue_capacity=q_cfg.queue_capacity,
                error_rate=snap.error_rate,
            )
            queue_ratio = snap.queue_depth / max(1, q_cfg.queue_capacity)
            in_cooldown = (now - self._last_adjustment_at[wt]) < self.config.cooldown_seconds

            new_k = current_k
            action = "hold"
            reason = "stable"

            overload_reason = self.is_overloaded(pressure, cpu, snap.error_rate, queue_ratio)
            if in_cooldown:
                reason = "cooldown"
            elif overload_reason is not None:
                candidate_k = max(q_cfg.k_min, math.floor(self.config.beta * current_k))
                if candidate_k < current_k:
                    new_k = candidate_k
                    action = "decrease"
                    reason = overload_reason
                else:
                    reason = f"{overload_reason}_at_k_min"
            elif self.is_healthy(pressure, cpu, snap.error_rate, queue_ratio):
                candidate_k = min(q_cfg.k_max, current_k + self.config.alpha)
                if candidate_k > current_k:
                    new_k = candidate_k
                    action = "increase"
                    reason = f"healthy(P={pressure:.3f})"
                else:
                    reason = "at_k_max"

            if new_k != current_k:
                await wq.gate.set_limit(new_k)
                self._last_adjustment_at[wt] = now
                logger.info(
                    f"FDAC-WS [{wt.value}] {action}: K {current_k} -> {new_k} ({reason}, P={pressure:.3f})"
                )

            decision = ControllerDecision(
                workload=wt.value,
                previous_k=current_k,
                new_k=new_k,
                pressure=pressure,
                smoothed_latency_ms=round(smoothed_lat, 2),
                queue_depth=snap.queue_depth,
                error_rate=snap.error_rate,
                cpu_percent=cpu,
                action=action,
                reason=reason,
            )
            decisions[wt] = decision
            self._last_decisions[wt] = decision

        return decisions

    def start(self) -> None:
        if not self._running:
            self._running = True
            self._task = asyncio.create_task(self._loop())

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None

    async def _loop(self) -> None:
        while self._running:
            try:
                await self.step()
            except Exception as exc:
                logger.error(f"FDAC-WS controller step error: {exc}")
            await asyncio.sleep(self.config.evaluation_interval_seconds)

    def get_state(self) -> dict:
        return {
            wt.value: {
                "current_k": self.queue_manager.queues[wt].gate.limit,
                "active": self.queue_manager.queues[wt].gate.active,
                "last_decision": self._last_decisions[wt].__dict__ if wt in self._last_decisions else None,
            }
            for wt in WorkloadType
        }
