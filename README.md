# OpenTelemetry Observability Starter

End-to-end **OpenTelemetry** demo with traces + metrics across two microservices,
wired up via **OpenTelemetry Collector**, **Jaeger**, **Prometheus**, and **Grafana** — all with **Docker Compose**.

## What's inside
- `service-a` (FastAPI) → calls `service-b`
- `service-b` (FastAPI) → simulates work (latency + random errors)
- **OpenTelemetry Collector** → receives OTLP (traces/metrics) from both services; exports:
  - **Traces** → Jaeger
  - **Metrics** → Prometheus (via the Collector's Prometheus exporter endpoint)
- **Jaeger** → distributed tracing UI
- **Prometheus** → metrics store
- **Grafana** → dashboards (pre-provisioned with Prometheus data source + sample dashboard)

## Quick start
```bash
# from repo root
docker compose up --build
```

- Service A: http://localhost:8000/hello
- Service B: http://localhost:8001/work
- Jaeger: http://localhost:16686
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000  (user: admin, pass: admin)

A simple **load generator** continuously hits Service A so you immediately see traces + metrics.

## What to explore
1. **Traces**: open Jaeger → search for `service-a` → drill into a trace → see spans crossing service boundaries.
2. **Metrics** (Prometheus/Grafana):
   - Prometheus query ideas: `http_server_duration_bucket`, `http_server_duration_sum`, `http_server_request_unified_count`, `rpc_client_duration_sum` (metric names may vary by SDK version).
   - Grafana dashboard (Provisioned): *OpenTelemetry Starter* – latency, error rate, RPS.
3. **Correlated logs**: both services log with `trace_id` and `span_id` to stdout (view with `docker compose logs`).

## Tear down
```bash
docker compose down -v
```

## Repo layout
```
otel-observability-starter/
├─ docker-compose.yml
├─ README.md
├─ otel/otel-collector-config.yaml
├─ prometheus/prometheus.yml
├─ grafana/
│  ├─ provisioning/
│  │  ├─ datasources/datasource.yml
│  │  └─ dashboards/dashboards.yml
│  └─ dashboards/opentelemetry-starter.json
├─ services/
│  ├─ service-a/ (FastAPI)
│  └─ service-b/ (FastAPI)
└─ loadgen/ (simple traffic generator)
```

## Notes
- This is a minimal, batteries-included starter. Use it as a base to add logs to Loki, traces to Tempo, etc.
- OpenTelemetry SDK & metric names change over time; dashboard queries are generic and may need tweaks.
