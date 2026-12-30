# Phase 0 – Repository Audit and Baseline (LAAO)

**Date:** December 17, 2026  
**Status:** Complete (Read-only audit; no application code modified)

---

## 1. Objective
Inspect the NutriBite repository to map the frontend, Node.js backend, and Python AI services (`ai-service-v2/`, `ai-services/food-recognition/`), trace NER/RAG/Food Recognition request flows, identify concurrency/blocking risks, and establish a baseline measurement plan.

---

## 2. Existing Code Inspected
- **Frontend:** `frontend/` (Next.js `16.2.4`, React `19.2.4`).
- **Node.js Backend:** `backend/app.js`, `backend/controllers/ai.controller.js`, `backend/controllers/meal.controller.js` (calls `${aiUrl}/api/food-recognition` with `axios` 10s timeout).
- **AI Service V2 (`ai-service-v2/app/main.py`):** FastAPI `0.111.0`, Uvicorn `0.29.0`, `api_router` (`health`, `websocket`, `chat`, `dynamic_entities`, `candidate_review`, `adaptation`, `ner_demo`). Middleware: `CORSMiddleware`, `RequestLoggingMiddleware`, `JWTAuthMiddleware` (`RateLimitMiddleware` commented out).
- **Food Recognition (`ai-services/food-recognition/main.py`):** FastAPI service loading `ultralytics.YOLO` (`bestV6.pt`) at module import time on `cpu`, with `google.generativeai` fallback.

---

## 3. Identified Risks & Bottlenecks
1. **No Workload Isolation:** NER, RAG, and Food Recognition share process/event-loop resources without independent bounded queues or per-workload concurrency limits.
2. **Synchronous CPU-Intensive Inference:** YOLO segmentation (`ai-services/food-recognition/main.py`) and NER/embedding operations can block the FastAPI event loop if not offloaded to bounded worker pools.
3. **Unbounded Concurrency & Overload Risk:** No admission control or queue-depth limits; traffic spikes can cause memory growth and cascading timeouts.
4. **No NER Micro-Batching:** Individual NER requests are processed one-by-one.

---

## 4. Baseline Verification & Measurement Plan
- **Existing Test Suite Executed:** `cd ai-service-v2; pytest -q`
  - **Actual Result:** `35 passed, 16 warnings in 3.05s` (exit code `0`).
- **Baseline Benchmarking Plan (for Phase 6 comparison):**
  - Measure RPS, p50/p95/p99 latency, CPU %, memory RSS, error rate, timeout rate, and concurrent requests under 10, 25, and 50 concurrent virtual users across NER, RAG, and Food Recognition endpoints.

---

## 5. Next Phase Dependencies
Awaiting user approval to proceed to **Phase 1: Metrics & Resource Monitoring (`ai-service-v2/app/laao/metrics.py`)**.
