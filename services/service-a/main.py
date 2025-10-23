import os
import time
import logging
import requests
from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader

DOWNSTREAM_URL = os.getenv("DOWNSTREAM_URL", "http://service-b:8001/work")
OTLP_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://otel-collector:4317")

app = FastAPI(title="service-a")

# Logging with trace context
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("service-a")

# Traces
resource = Resource.create({"service.name": os.getenv("OTEL_SERVICE_NAME", "service-a")})
trace.set_tracer_provider(TracerProvider(resource=resource))
tracer = trace.get_tracer(__name__)
span_exporter = OTLPSpanExporter(endpoint=OTLP_ENDPOINT, insecure=True)
trace.get_tracer_provider().add_span_processor(BatchSpanProcessor(span_exporter))

# Metrics
metric_exporter = OTLPMetricExporter(endpoint=OTLP_ENDPOINT, insecure=True)
reader = PeriodicExportingMetricReader(metric_exporter, export_interval_millis=5000)
meter_provider = MeterProvider(resource=resource, metric_readers=[reader])
from opentelemetry import metrics
metrics.set_meter_provider(meter_provider)
meter = metrics.get_meter("service-a.meter")
request_counter = meter.create_counter("requests_total", description="Total /hello requests")

# Instrument frameworks/libs
FastAPIInstrumentor.instrument_app(app)
RequestsInstrumentor().instrument()

def log_with_context(msg: str):
    span = trace.get_current_span()
    span_ctx = span.get_span_context()
    logger.info(f"{msg} trace_id={span_ctx.trace_id:032x} span_id={span_ctx.span_id:016x}")

@app.get("/hello")
def hello():
    request_counter.add(1)
    with tracer.start_as_current_span("call_service_b"):
        log_with_context("Calling service-b")
        r = requests.get(DOWNSTREAM_URL, timeout=5)
        r.raise_for_status()
        result = r.json()
        return {"service": "a", "downstream": result}

@app.get("/health")
def health():
    return {"status": "ok"}
