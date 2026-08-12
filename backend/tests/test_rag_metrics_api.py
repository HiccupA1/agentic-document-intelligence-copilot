from fastapi.testclient import TestClient

from app.main import app
from app.rag.retriever import RAGRetriever
from app.services.metrics_service import MetricsService


def test_rag_retriever_ingests_and_retrieves(tmp_path):
    data_dir = tmp_path / "docs"
    data_dir.mkdir()
    (data_dir / "prd.md").write_text("Purchase orders require finance approval and audit history.", encoding="utf-8")
    retriever = RAGRetriever(str(data_dir), str(tmp_path / "index.json"))

    ingest_result = retriever.ingest()
    retrieval = retriever.retrieve("finance approval", limit=2)

    assert ingest_result["chunks"] == 1
    assert retrieval["count"] == 1
    assert retrieval["chunks"][0]["document"] == "prd.md"


def test_metrics_aggregate_empty(tmp_path):
    service = MetricsService(str(tmp_path / "metrics.json"))
    summary = service.aggregate()
    assert summary["total_runs"] == 0
    assert summary["task_success_rate"] is None


def test_metrics_endpoint_returns_summary():
    client = TestClient(app)
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "total_runs" in response.json()
