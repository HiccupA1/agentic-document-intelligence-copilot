import json
import time
from pathlib import Path
from typing import Any

from app.agents.po_agent import ProductOwnerAgent
from app.schemas.agent import AgentRunRequest
from app.services.metrics_service import MetricsService
from evaluation.metrics import evaluate_case_output, invest_compliance


def load_dataset(path: str) -> list[dict[str, Any]]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def run_evaluation(dataset_path: str, metrics_service: MetricsService | None = None) -> list[dict[str, Any]]:
    agent = ProductOwnerAgent()
    metrics = metrics_service or MetricsService()
    results = []
    for test_case in load_dataset(dataset_path):
        started = time.perf_counter()
        response = agent.run(AgentRunRequest(task=test_case["task"], input=test_case["input"]))
        output = response.model_dump()
        case_metrics = evaluate_case_output(test_case, output)
        final_output = output.get("final_output", {})
        if isinstance(final_output, dict):
            case_metrics["invest_compliance"] = invest_compliance(final_output.get("decomposed_user_stories", []))
        event = {
            "type": "evaluation_case",
            "case_id": test_case["id"],
            "task": test_case["task"],
            "total_latency_ms": round((time.perf_counter() - started) * 1000, 2),
            "fallback_used": output.get("runtime", {}).get("fallback_used", False),
            "tool_calls": sum(1 for step in output.get("trace", []) if step.get("type") == "tool"),
            "successful_tool_calls": sum(
                1
                for step in output.get("trace", [])
                if step.get("type") == "tool" and (step.get("metadata") or {}).get("status") == "success"
            ),
            **case_metrics,
        }
        metrics.record_event(event)
        results.append(event)
    return results
