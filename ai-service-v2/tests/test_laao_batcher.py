import asyncio
import pytest

from app.laao.batcher import NERMicroBatcher
from app.laao.config import BatcherConfig, LAAOConfig
from app.laao.queues import WorkloadQueueManager


@pytest.mark.anyio
async def test_single_item_and_timeout_flush():
    mgr = WorkloadQueueManager(LAAOConfig())
    mgr.start_all()
    batches_seen = []

    async def batch_fn(texts):
        batches_seen.append(len(texts))
        return [t.upper() for t in texts]

    batcher = NERMicroBatcher(mgr, batch_fn, BatcherConfig(max_batch_size=8, max_wait_ms=20.0))
    try:
        res = await batcher.submit("steamed rice", request_id="r1")
        assert res == "STEAMED RICE"
        assert batches_seen == [1]
    finally:
        await batcher.stop()
        await mgr.stop_all()


@pytest.mark.anyio
async def test_full_batch_and_ordering():
    mgr = WorkloadQueueManager(LAAOConfig())
    mgr.start_all()
    batches_seen = []

    async def batch_fn(items):
        batches_seen.append(len(items))
        return [f"ok:{x}" for x in items]

    batcher = NERMicroBatcher(mgr, batch_fn, BatcherConfig(max_batch_size=4, max_wait_ms=200.0))
    try:
        results = await asyncio.gather(*(batcher.submit(i, request_id=f"id-{i}") for i in range(4)))
        assert results == ["ok:0", "ok:1", "ok:2", "ok:3"]
        assert batches_seen == [4]
    finally:
        await batcher.stop()
        await mgr.stop_all()


@pytest.mark.anyio
async def test_per_item_error_isolation():
    mgr = WorkloadQueueManager(LAAOConfig())
    mgr.start_all()

    async def batch_fn(items):
        out = []
        for x in items:
            if x == "bad":
                out.append(ValueError("invalid item"))
            else:
                out.append(f"ok:{x}")
        return out

    batcher = NERMicroBatcher(mgr, batch_fn, BatcherConfig(max_batch_size=2, max_wait_ms=50.0))
    try:
        t1 = asyncio.create_task(batcher.submit("good"))
        t2 = asyncio.create_task(batcher.submit("bad"))
        assert await t1 == "ok:good"
        with pytest.raises(ValueError, match="invalid item"):
            await t2
    finally:
        await batcher.stop()
        await mgr.stop_all()
