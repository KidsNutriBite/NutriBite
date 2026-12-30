# NutriBite – Load-Adaptive AI Orchestration (LAAO)

**Algorithm:** FDAC-WS (Feedback-Driven Adaptive Concurrency and Workload Scheduling)

## Architecture
```
Client / Node.js Backend
        │
        ▼
ai-service-v2 (FastAPI :8000)
  └── LAAOOrchestrator (LAAO_ENABLED=true|false)
        ├── NERMicroBatcher (batch=8, wait=20ms) ──► WorkloadQueue(NER, K=5..16, Q=20)
        ├── WorkloadQueue(RAG, K=3..8, Q=10)
        ├── WorkloadQueue(FOOD_RECOGNITION, K=2..6, Q=5)
        └── FDACWSController (pressure P_i + AIMD + EMA + cooldown)
```

## Quick Commands
- **Run Service:** `cd ai-service-v2; uvicorn app.main:app --host 0.0.0.0 --port 8000`
- **Disable LAAO:** Set `LAAO_ENABLED=false`
- **Run All Tests:** `cd ai-service-v2; pytest -q`
- **Run Benchmarks:** `cd ai-service-v2; $env:PYTHONPATH="."; python tests/benchmark_laao.py`

## Documentation Index
- [phase_0_repository_audit.md](file:///c:/Users/LENOVO/Desktop/project-phase/docs/laao/phase_0_repository_audit.md)
- [phase_1_metrics_monitoring.md](file:///c:/Users/LENOVO/Desktop/project-phase/docs/laao/phase_1_metrics_monitoring.md)
- [phase_2_workload_queues.md](file:///c:/Users/LENOVO/Desktop/project-phase/docs/laao/phase_2_workload_queues.md)
- [phase_3_adaptive_controller.md](file:///c:/Users/LENOVO/Desktop/project-phase/docs/laao/phase_3_adaptive_controller.md)
- [algorithm_fdac_ws.md](file:///c:/Users/LENOVO/Desktop/project-phase/docs/laao/algorithm_fdac_ws.md)
- [phase_4_ner_micro_batching.md](file:///c:/Users/LENOVO/Desktop/project-phase/docs/laao/phase_4_ner_micro_batching.md)
- [phase_5_integration.md](file:///c:/Users/LENOVO/Desktop/project-phase/docs/laao/phase_5_integration.md)
- [phase_6_benchmark_results.md](file:///c:/Users/LENOVO/Desktop/project-phase/docs/laao/phase_6_benchmark_results.md)
- [phase_7_final_report.md](file:///c:/Users/LENOVO/Desktop/project-phase/docs/laao/phase_7_final_report.md)
- [implementation_log.md](file:///c:/Users/LENOVO/Desktop/project-phase/docs/laao/implementation_log.md)
