import json
import statistics
from pathlib import Path
from typing import Any

from app.core.config import settings


EMPTY_METRICS = {
    "total_runs": 0,
    "task_success_rate": None,
    "json_validity_rate": None,
    "tool_success_rate": None,
    "fallback_rate": None,
    "average_latency_ms": None,
    "p95_latency_ms": None,
    "groundedness": None,
    "citation_coverage": None,
    "time_saved_percent": None,
    "throughput_improvement": None,
    "correction_reduction": None,
}


class MetricsService:
    def __init__(self, store_path: str = settings.metrics_store_path) -> None:
        self.store_path = _resolve_local_path(store_path)

    def load_events(self) -> list[dict[str, Any]]:
        if not self.store_path.exists():
            return []
        data = json.loads(self.store_path.read_text(encoding="utf-8"))
        return data.get("events", [])

    def record_event(self, event: dict[str, Any]) -> None:
        events = self.load_events()
        events.append(event)
        self.store_path.parent.mkdir(parents=True, exist_ok=True)
        self.store_path.write_text(json.dumps({"events": events}, indent=2), encoding="utf-8")

    def aggregate(self) -> dict[str, Any]:
        events = self.load_events()
        if not events:
            return EMPTY_METRICS.copy()

        evaluation_events = [event for event in events if event.get("type") in {"agent_run", "evaluation_case"}]
        benchmark_events = [event for event in events if event.get("type") == "benchmark"]
        latencies = [event["total_latency_ms"] for event in evaluation_events if event.get("total_latency_ms") is not None]

        return {
            "total_runs": len(evaluation_events),
            "task_success_rate": _rate(evaluation_events, "task_success"),
            "json_validity_rate": _rate(evaluation_events, "json_valid"),
            "tool_success_rate": _tool_success_rate(evaluation_events),
            "fallback_rate": _rate(evaluation_events, "fallback_used"),
            "average_latency_ms": round(statistics.mean(latencies), 2) if latencies else None,
            "p95_latency_ms": _p95(latencies),
            "groundedness": _ratio(evaluation_events, "grounded_claims", "source_dependent_claims"),
            "citation_coverage": _ratio(evaluation_events, "citations", "source_dependent_claims"),
            **_benchmark_summary(benchmark_events),
        }


def _rate(events: list[dict[str, Any]], key: str) -> float | None:
    applicable = [event for event in events if key in event]
    if not applicable:
        return None
    return round(sum(1 for event in applicable if bool(event[key])) / len(applicable), 4)


def _ratio(events: list[dict[str, Any]], numerator_key: str, denominator_key: str) -> float | None:
    numerator = sum(int(event.get(numerator_key, 0) or 0) for event in events)
    denominator = sum(int(event.get(denominator_key, 0) or 0) for event in events)
    if denominator == 0:
        return None
    return round(numerator / denominator, 4)


def _tool_success_rate(events: list[dict[str, Any]]) -> float | None:
    total = sum(int(event.get("tool_calls", 0) or 0) for event in events)
    successful = sum(int(event.get("successful_tool_calls", 0) or 0) for event in events)
    if total == 0:
        return None
    return round(successful / total, 4)


def _p95(values: list[float]) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, round((len(ordered) - 1) * 0.95)))
    return round(ordered[index], 2)


def _benchmark_summary(events: list[dict[str, Any]]) -> dict[str, Any]:
    if not events:
        return {
            "time_saved_percent": None,
            "throughput_improvement": None,
            "correction_reduction": None,
        }
    latest = events[-1]
    manual_time = float(latest.get("manual_time_seconds", 0) or 0)
    agent_time = float(latest.get("agent_time_seconds", 0) or 0)
    manual_corrections = float(latest.get("manual_corrections", 0) or 0)
    agent_corrections = float(latest.get("agent_corrections", 0) or 0)
    return {
        "time_saved_percent": round(((manual_time - agent_time) / manual_time) * 100, 2) if manual_time else None,
        "throughput_improvement": round(manual_time / agent_time, 2) if agent_time else None,
        "correction_reduction": round(((manual_corrections - agent_corrections) / manual_corrections) * 100, 2)
        if manual_corrections
        else None,
    }


def _resolve_local_path(path: str) -> Path:
    candidate = Path(path)
    if not candidate.is_absolute() and candidate.parts and candidate.parts[0] == "backend" and Path.cwd().name == "backend":
        return Path(*candidate.parts[1:])
    return candidate
