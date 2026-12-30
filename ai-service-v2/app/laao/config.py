from dataclasses import dataclass, field
from enum import Enum
from typing import Dict


class WorkloadType(str, Enum):
    NER = "ner"
    RAG = "rag"
    FOOD_RECOGNITION = "food_recognition"


@dataclass
class MetricsConfig:
    window_seconds: float = 60.0
    max_samples: int = 1000
    enable_system_metrics: bool = True


@dataclass
class WorkloadQueueConfig:
    concurrency_limit: int
    queue_capacity: int
    timeout_seconds: float = 15.0
    k_min: int = 1
    k_max: int = 10
    latency_target_ms: float = 500.0


def default_workload_configs() -> Dict[WorkloadType, WorkloadQueueConfig]:
    return {
        WorkloadType.NER: WorkloadQueueConfig(
            concurrency_limit=5, queue_capacity=20, timeout_seconds=10.0, k_min=1, k_max=16, latency_target_ms=250.0
        ),
        WorkloadType.RAG: WorkloadQueueConfig(
            concurrency_limit=3, queue_capacity=10, timeout_seconds=20.0, k_min=1, k_max=8, latency_target_ms=1500.0
        ),
        WorkloadType.FOOD_RECOGNITION: WorkloadQueueConfig(
            concurrency_limit=2, queue_capacity=5, timeout_seconds=15.0, k_min=1, k_max=6, latency_target_ms=1200.0
        ),
    }


@dataclass
class FDACWSConfig:
    w_latency: float = 0.5
    w_queue: float = 0.3
    w_error: float = 0.2
    alpha: int = 1
    beta: float = 0.7
    pressure_overload_threshold: float = 1.0
    pressure_healthy_threshold: float = 0.7
    cpu_overload_percent: float = 85.0
    cpu_healthy_percent: float = 70.0
    error_rate_target: float = 0.05
    error_rate_overload: float = 0.15
    queue_saturation_ratio: float = 0.85
    ema_alpha: float = 0.4
    cooldown_seconds: float = 5.0
    evaluation_interval_seconds: float = 2.0


@dataclass
class BatcherConfig:
    max_batch_size: int = 8
    max_wait_ms: float = 20.0


@dataclass
class LAAOConfig:
    metrics: MetricsConfig = field(default_factory=MetricsConfig)
    workloads: Dict[WorkloadType, WorkloadQueueConfig] = field(default_factory=default_workload_configs)
    controller: FDACWSConfig = field(default_factory=FDACWSConfig)
    batcher: BatcherConfig = field(default_factory=BatcherConfig)
    sync_worker_threads: int = 4

