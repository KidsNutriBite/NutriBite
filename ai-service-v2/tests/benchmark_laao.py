import asyncio
import json
import math
import time
from pathlib import Path

from app.laao.config import LAAOConfig, MetricsConfig
from app.laao.orchestrator import LAAOOrchestrator
from app.laao.queues import QueueFullError, WorkloadTimeoutError


def pct(sorted_vals, p):
    if not sorted_vals:
        return 0.0
    idx = (len(sorted_vals) - 1) * (p / 100.0)
    lo, hi = math.floor(idx), math.ceil(idx)
    if lo == hi:
        return round(sorted_vals[lo], 2)
    return round(sorted_vals[lo] * (1 - (idx - lo)) + sorted_vals[hi] * (idx - lo), 2)


async def sim_ner(text: str):
    await asyncio.sleep(0.008)
    return {"text": text, "entities": ["FOOD"]}


async def sim_rag(query: str):
    await asyncio.sleep(0.025)
    return {"query": query, "answer": "ok"}


async def sim_food(img: str):
    await asyncio.sleep(0.020)
    return {"img": img, "label": "rice"}


async def run_scenario(name: str, enabled: bool, concurrency: int, total_requests: int, mixed: bool = False):
    cfg = LAAOConfig(metrics=MetricsConfig(enable_system_metrics=True))
    orch = LAAOOrchestrator(config=cfg, enabled=enabled)
    orch.start()

    latencies = []
    errors = 0
    rejected = 0
    timeouts = 0
    idx = 0
    lock = asyncio.Lock()

    async def worker():
        nonlocal idx, errors, rejected, timeouts
        while True:
            async with lock:
                if idx >= total_requests:
                    return
                i = idx
                idx += 1
            t0 = time.perf_counter()
            try:
                if mixed:
                    mod = i % 3
                    if mod == 0:
                        await orch.run_ner(sim_ner, f"steamed rice {i}")
                    elif mod == 1:
                        await orch.run_rag(sim_rag, f"iron rich {i}")
                    else:
                        await orch.run_food(sim_food, f"img_{i}.jpg")
                else:
                    await orch.run_ner(sim_ner, f"steamed rice {i}")
            except QueueFullError:
                rejected += 1
            except WorkloadTimeoutError:
                timeouts += 1
            except Exception:
                errors += 1
            latencies.append((time.perf_counter() - t0) * 1000.0)

    t_start = time.perf_counter()
    await asyncio.gather(*(worker() for _ in range(concurrency)))
    elapsed = max(0.001, time.perf_counter() - t_start)

    latencies.sort()
    status = orch.status() if enabled else {}
    await orch.stop()

    return {
        "scenario": name,
        "laao_enabled": enabled,
        "concurrency": concurrency,
        "total_requests": total_requests,
        "elapsed_s": round(elapsed, 3),
        "rps": round(total_requests / elapsed, 2),
        "p50_ms": pct(latencies, 50),
        "p95_ms": pct(latencies, 95),
        "p99_ms": pct(latencies, 99),
        "rejected_queue_full": rejected,
        "timeouts": timeouts,
        "errors": errors,
        "error_rate_pct": round(((errors + timeouts + rejected) / total_requests) * 100.0, 2),
        "controller_state": status.get("controller", {}),
    }


async def main():
    scenarios = [
        ("1_normal_ner", 10, 100, False),
        ("2_spike_ner", 50, 200, False),
        ("3_mixed_workloads", 30, 150, True),
        ("4_overload_ner", 60, 180, False),
    ]
    results = []
    for name, conc, total, mixed in scenarios:
        results.append(await run_scenario(name, False, conc, total, mixed))
        results.append(await run_scenario(name, True, conc, total, mixed))

    out_path = Path(__file__).resolve().parents[2] / "docs" / "laao" / "benchmark_raw_results.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
