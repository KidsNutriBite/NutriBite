import asyncio
import pytest

from app.laao.config import LAAOConfig, WorkloadQueueConfig, WorkloadType
from app.laao.queues import QueueFullError, WorkloadQueueManager, WorkloadTimeoutError


@pytest.mark.anyio
async def test_concurrency_limit_enforcement():
    cfg = LAAOConfig(
        workloads={
            WorkloadType.NER: WorkloadQueueConfig(concurrency_limit=2, queue_capacity=10, timeout_seconds=5.0),
            WorkloadType.RAG: WorkloadQueueConfig(concurrency_limit=2, queue_capacity=10, timeout_seconds=5.0),
            WorkloadType.FOOD_RECOGNITION: WorkloadQueueConfig(concurrency_limit=1, queue_capacity=5, timeout_seconds=5.0),
        }
    )
    mgr = WorkloadQueueManager(config=cfg)
    mgr.start_all()

    active = 0
    max_active = 0

    async def work(x: int) -> int:
        nonlocal active, max_active
        active += 1
        max_active = max(max_active, active)
        await asyncio.sleep(0.05)
        active -= 1
        return x * 2

    try:
        results = await asyncio.gather(*(mgr.submit(WorkloadType.NER, work, i) for i in range(6)))
        assert results == [0, 2, 4, 6, 8, 10]
        assert max_active <= 2
    finally:
        await mgr.stop_all()


@pytest.mark.anyio
async def test_queue_full_rejection():
    cfg = LAAOConfig(
        workloads={
            WorkloadType.NER: WorkloadQueueConfig(concurrency_limit=1, queue_capacity=2, timeout_seconds=5.0),
            WorkloadType.RAG: WorkloadQueueConfig(concurrency_limit=1, queue_capacity=2, timeout_seconds=5.0),
            WorkloadType.FOOD_RECOGNITION: WorkloadQueueConfig(concurrency_limit=1, queue_capacity=1, timeout_seconds=5.0),
        }
    )
    mgr = WorkloadQueueManager(config=cfg)
    mgr.start_all()
    gate = asyncio.Event()

    async def slow():
        await gate.wait()
        return "ok"

    try:
        # 1st enters execution, 2nd & 3rd fill queue_capacity=2, 4th raises QueueFullError
        t1 = asyncio.create_task(mgr.submit(WorkloadType.NER, slow))
        await asyncio.sleep(0.02)
        t2 = asyncio.create_task(mgr.submit(WorkloadType.NER, slow))
        t3 = asyncio.create_task(mgr.submit(WorkloadType.NER, slow))
        await asyncio.sleep(0.01)

        with pytest.raises(QueueFullError):
            await mgr.submit(WorkloadType.NER, slow)

        gate.set()
        await asyncio.gather(t1, t2, t3)
    finally:
        await mgr.stop_all()


@pytest.mark.anyio
async def test_timeout_and_workload_isolation():
    cfg = LAAOConfig(
        workloads={
            WorkloadType.NER: WorkloadQueueConfig(concurrency_limit=1, queue_capacity=5, timeout_seconds=0.05),
            WorkloadType.RAG: WorkloadQueueConfig(concurrency_limit=1, queue_capacity=5, timeout_seconds=2.0),
            WorkloadType.FOOD_RECOGNITION: WorkloadQueueConfig(concurrency_limit=1, queue_capacity=5, timeout_seconds=2.0),
        }
    )
    mgr = WorkloadQueueManager(config=cfg)
    mgr.start_all()

    async def hang():
        await asyncio.sleep(1.0)
        return "never"

    async def fast_rag():
        return "rag-ok"

    try:
        ner_task = asyncio.create_task(mgr.submit(WorkloadType.NER, hang, request_id="req-1"))
        rag_res = await mgr.submit(WorkloadType.RAG, fast_rag, request_id="req-2")
        assert rag_res == "rag-ok"
        with pytest.raises(WorkloadTimeoutError):
            await ner_task
    finally:
        await mgr.stop_all()
