# Phase 7 – LAAO Final Technical Report & Handover

**Project:** NutriBite – Load-Adaptive AI Orchestration (LAAO)  
**Algorithm:** FDAC-WS (Feedback-Driven Adaptive Concurrency and Workload Scheduling)  
**Date:** December 18, 2026  

---

## 1. Project Overview & Problem Statement
NutriBite serves heterogeneous AI workloads—Named Entity Recognition (NER), Retrieval-Augmented Generation (RAG), and Food Recognition—over shared Python FastAPI infrastructure. Without workload isolation, bounded queues, or adaptive concurrency, burst traffic causes event-loop contention, unbounded memory growth, and cascading timeouts. **LAAO** introduces a modular orchestration layer (`ai-service-v2/app/laao/`) driven by **FDAC-WS** to isolate workloads, bound queues, adapt concurrency dynamically, and micro-batch NER requests.

## 2. Existing vs. Proposed Architecture
- **Existing:** Express backend (`backend/`) routes `/api/ai/*` to `ai-service-v2` (`app/main.py`) and `/api/meals/*` to `ai-services/food-recognition/main.py`.
- **Proposed LAAO (`ai-service-v2/app/laao/`):**
  - `config.py`: `WorkloadType`, `MetricsConfig`, `WorkloadQueueConfig`, `FDACWSConfig`, `BatcherConfig`, `LAAOConfig`.
  - `metrics.py`: `WorkloadMetricsTracker`, `LAAOMetricsCollector` (rolling-window p50/p95/p99, throughput, error/timeout rates, optional `psutil` CPU/memory).
  - `queues.py`: `AdaptiveConcurrencyGate` (`asyncio.Condition`-based resizable gate), `WorkloadQueue`, `WorkloadQueueManager` (independent bounded `asyncio.Queue`s + `ThreadPoolExecutor` for sync inference).
  - `controller.py`: `FDACWSController` (pressure score + AIMD concurrency control + EMA smoothing + cooldown).
  - `batcher.py`: `NERMicroBatcher` (`max_batch_size=8`, `max_wait_ms=20.0`).
  - `orchestrator.py`: `LAAOOrchestrator` integrated into `app/main.py` (`lifespan`, `/api/v1/laao/status`) and `app/api/v1/ner_demo.py` (`/extract`).

## 3. FDAC-WS Mathematical Formulation
$$P_i = w_L \left(\frac{L_i}{L_{\text{target},i}}\right) + w_Q \left(\frac{Q_i}{Q_{\max,i}}\right) + w_E \left(\frac{E_i}{E_{\text{target}}}\right)$$
Experimental defaults: $w_L = 0.5, w_Q = 0.3, w_E = 0.2, \alpha = 1, \beta = 0.7$.
- **Healthy:** $K_i(t+1) = \min(K_i(t) + \alpha, K_{i,\max})$
- **Overloaded:** $K_i(t+1) = \max(K_{i,\min}, \lfloor \beta \cdot K_i(t) \rfloor)$

## 4. Phase-by-Phase Summary Table

| Phase | Description | Key Files | Tests Performed & Actual Results | Status |
| :---: | :--- | :--- | :--- | :---: |
| **Phase 0** | Repository Audit & Baseline | `docs/laao/phase_0_repository_audit.md` | `pytest -q`: **35 passed** in `3.05s` | **Complete** |
| **Phase 1** | Metrics & Monitoring | `app/laao/metrics.py`, `config.py` | `pytest tests/test_laao_metrics.py -v`: **4 passed** in `0.12s` | **Complete** |
| **Phase 2** | Workload Queues & Gates | `app/laao/queues.py` | `pytest tests/test_laao_queues.py -v`: **3 passed** in `0.39s` | **Complete** |
| **Phase 3** | FDAC-WS Controller | `app/laao/controller.py` | `pytest tests/test_laao_controller.py -v`: **2 passed** in `0.17s` | **Complete** |
| **Phase 4** | NER Micro-Batching | `app/laao/batcher.py` | `pytest tests/test_laao_batcher.py -v`: **3 passed** in `0.12s` | **Complete** |
| **Phase 5** | Service Integration | `app/laao/orchestrator.py`, `main.py`, `ner_demo.py` | `pytest -q`: **48 passed** (fixed `NERMicroBatcher.start()` reset) | **Complete** |
| **Phase 6** | Load Testing & Benchmarks | `tests/benchmark_laao.py` | `benchmark_laao.py`: 4 scenarios (10–60 clients), raw JSON saved | **Complete** |
| **Phase 7** | Final Documentation | `docs/laao/phase_7_final_report.md`, `README.md` | All documentation verified against code & outputs | **Complete** |

## 5. Benchmark Highlights (Baseline vs. LAAO)
- **Spike & Overload NER (50–60 concurrent clients):** LAAO micro-batching reduced **p50 latency** from `15.79 ms` → `2.73 ms` (50 clients) and `15.87 ms` → `4.09 ms` (60 clients); p95 increased to `132.28 ms` / `130.59 ms` due to bounded concurrency queuing.
- **Light Load (10 concurrent clients):** `20 ms` batch wait increased p50 (`15.45 ms` → `61.94 ms`).
- **Mixed Workloads (30 concurrent clients):** `FOOD_RECOGNITION` (`queue_capacity=5`) shed `18` excess requests (`12.00%`) via `QueueFullError` to prevent unbounded queue growth.

## 6. Known Limitations & Future Work
- `ai-services/food-recognition/main.py` runs as a separate FastAPI process; `LAAOOrchestrator.run_food` is ready for direct in-process or proxy integration.
- Experimental FDAC-WS weights (`0.5, 0.3, 0.2`) and `NERMicroBatcher` wait (`20 ms`) should be tuned per production hardware.
