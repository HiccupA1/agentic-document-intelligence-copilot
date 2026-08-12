"use client";

import { useEffect, useState } from "react";
import { getMetrics, MetricsSummary } from "../lib/api";

const metricLabels: Array<[keyof MetricsSummary, string, "rate" | "percent" | "ms" | "number"]> = [
  ["task_success_rate", "Task success", "rate"],
  ["json_validity_rate", "JSON validity", "rate"],
  ["tool_success_rate", "Tool success", "rate"],
  ["fallback_rate", "Fallback rate", "rate"],
  ["average_latency_ms", "Average latency", "ms"],
  ["p95_latency_ms", "P95 latency", "ms"],
  ["groundedness", "Groundedness", "rate"],
  ["citation_coverage", "Citation coverage", "rate"],
  ["time_saved_percent", "Time saved", "percent"]
];

export function EvaluationMetricsPanel() {
  const [metrics, setMetrics] = useState<MetricsSummary | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getMetrics()
      .then(setMetrics)
      .catch((requestError) => setError(requestError.message));
  }, []);

  return (
    <section className="panel metrics-panel">
      <div className="section-heading">
        <div>
          <p className="muted">Evaluation & Metrics</p>
          <h2>Measured Agent Quality</h2>
        </div>
        <strong>{metrics?.total_runs ?? 0} runs</strong>
      </div>

      {error ? <p className="error">{error}</p> : null}

      <div className="metric-grid">
        {metricLabels.map(([key, label, format]) => (
          <div key={key}>
            <span>{label}</span>
            <strong>{formatMetric(metrics?.[key] ?? null, format)}</strong>
          </div>
        ))}
      </div>
    </section>
  );
}

function formatMetric(value: number | null, format: "rate" | "percent" | "ms" | "number") {
  if (value === null) {
    return "No data";
  }
  if (format === "rate") {
    return `${Math.round(value * 1000) / 10}%`;
  }
  if (format === "percent") {
    return `${value}%`;
  }
  if (format === "ms") {
    return `${value} ms`;
  }
  return String(value);
}
