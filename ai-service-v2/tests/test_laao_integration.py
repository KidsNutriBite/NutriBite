import pytest
from fastapi.testclient import TestClient

from app.laao.orchestrator import LAAOOrchestrator
from app.main import app


def test_ner_endpoint_and_laao_status():
    with TestClient(app) as client:
        resp = client.post(
            "/api/v1/ner-demo/extract",
            json={"text": "Steamed vegetables and protein for toddler"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["text"] == "Steamed vegetables and protein for toddler"
        assert len(data["entities"]) >= 2

        status_resp = client.get("/api/v1/laao/status")
        assert status_resp.status_code == 200
        status_data = status_resp.json()
        assert status_data["enabled"] is True
        assert "ner" in status_data["metrics"]["workloads"]


@pytest.mark.anyio
async def test_orchestrator_all_three_workloads_and_disabled_mode():
    orch = LAAOOrchestrator(enabled=True)
    orch.start()

    async def ner_fn(x):
        return f"ner:{x}"

    async def rag_fn(q):
        return f"rag:{q}"

    async def food_fn(img):
        return f"food:{img}"

    try:
        assert await orch.run_ner(ner_fn, "apple") == "ner:apple"
        assert await orch.run_rag(rag_fn, "iron") == "rag:iron"
        assert await orch.run_food(food_fn, "plate.jpg") == "food:plate.jpg"
    finally:
        await orch.stop()

    disabled_orch = LAAOOrchestrator(enabled=False)
    assert await disabled_orch.run_ner(ner_fn, "rice") == "ner:rice"
    assert await disabled_orch.run_rag(rag_fn, "zinc") == "rag:zinc"
    assert await disabled_orch.run_food(food_fn, "dal.jpg") == "food:dal.jpg"
