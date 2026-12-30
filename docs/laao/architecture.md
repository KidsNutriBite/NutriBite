# LAAO Architecture

## 1. Existing Request Flow (Before LAAO)

```
Frontend (Next.js)
   │
   ▼ HTTP / Socket.IO
Node.js Backend (Express :5000)
   ├── /api/ai/* ──────────────────► ai-service-v2 (FastAPI :8000)
   │                                    ├── /api/v1/ner-demo (NER)
   │                                    ├── /api/v1/chat (RAG + LLM)
   │                                    └── /api/v1/dynamic-entities
   │
   └── /api/meals/* ───────────────► ai-services/food-recognition (FastAPI)
                                        └── /api/food-recognition (YOLO + Gemini)
```

## 2. Proposed LAAO Module Structure (`ai-service-v2/app/laao/`)

- `config.py` — Configurable targets ($L_{target}$, $Q_{max}$, $E_{target}$, $\alpha$, $\beta$, $K_{min}$, $K_{max}$, cooldown).
- `metrics.py` — Sliding-window p95 latency, error rate, active count, CPU/memory monitor.
- `queues.py` — Independent bounded `asyncio.Queue`s for NER, RAG, and Food Recognition.
- `controller.py` — FDAC-WS feedback-driven AIMD concurrency controller.
- `batcher.py` — NER micro-batching collector and dispatcher.
- `orchestrator.py` — Unified LAAO admission, scheduling, timeout, and overload handling.
