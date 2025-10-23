import os
import random
import time
import logging
from fastapi import FastAPI, HTTPException
from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry import metrics

OTLP_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://otel-collector:4317")

app = FastAPI(title="service-b")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("service-b")

resource = Resource.create({"service.name": os.getenv("OTEL_SERVICE_NAME", "service-b")})
trace.set_tracer_provider(TracerProvider(resource=resource))
tracer = trace.get_tracer(__name__)
span_exporter = OTLPSpanExporter(endpoint=OTLP_ENDPOINT, insecure=True)
trace.get_tracer_provider().add_span_processor(BatchSpanProcessor(span_exporter))

metric_exporter = OTLPMetricExporter(endpoint=OTLP_ENDPOINT, insecure=True)
reader = PeriodicExportingMetricReader(metric_exporter, export_interval_millis=5000)
meter_provider = MeterProvider(resource=resource, metric_readers=[reader])
metrics.set_meter_provider(meter_provider)
meter = metrics.get_meter("service-b.meter")
work_time_hist = meter.create_histogram("work_time_seconds", description="Simulated work latency")

def log_with_context(msg: str):
    span = trace.get_current_span()
    span_ctx = span.get_span_context()
    logger.info(f"{msg} trace_id={span_ctx.trace_id:032x} span_id={span_ctx.span_id:016x}")

@app.get("/work")
def work():
    with tracer.start_as_current_span("simulate_work"):
        t = random.uniform(0.05, 0.5)
        time.sleep(t)
        work_time_hist.record(t)
        # 10% error rate to make things interesting
        if random.random() < 0.1:
            log_with_context("Simulated error")
            raise HTTPException(status_code=500, detail="simulated failure")
        log_with_context(f"Did work in {t:.3f}s")
        return {"service": "b", "latency": t}

@app.get("/health")
def health():
    return {"status": "ok"}
