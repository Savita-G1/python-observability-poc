import logging
import time, random
from opentelemetry.exporter.prometheus import PrometheusMetricReader
from prometheus_client import start_http_server
from fastapi import FastAPI, HTTPException
from opentelemetry import trace, metrics
from opentelemetry._logs import set_logger_provider
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk._logs import LoggerProvider, LoggingHandler
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.otlp.proto.grpc._log_exporter import OTLPLogExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

resource = Resource.create({"service.name": "fastapi-poc"})

tp = TracerProvider(resource=resource)
tp.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(insecure=True)))
trace.set_tracer_provider(tp)

reader = PeriodicExportingMetricReader(OTLPMetricExporter(insecure=True), export_interval_millis=5000)
start_http_server(port=8001, addr="0.0.0.0")
metrics.set_meter_provider(MeterProvider(resource=resource, metric_readers=[reader, PrometheusMetricReader()]))
meter = metrics.get_meter("fastapi-poc")
request_counter = meter.create_counter("app_requests_total", description="Requests per endpoint")

lp = LoggerProvider(resource=resource)
lp.add_log_record_processor(BatchLogRecordProcessor(OTLPLogExporter(insecure=True)))
set_logger_provider(lp)
logging.getLogger().addHandler(LoggingHandler(level=logging.INFO, logger_provider=lp))
logging.getLogger().setLevel(logging.INFO)
log = logging.getLogger("app")

app = FastAPI()
FastAPIInstrumentor.instrument_app(app)

@app.get("/hi/")
def hi():
    request_counter.add(1, {"endpoint": "/hi", "status": "200"})
    log.info("hi endpoint called")
    return {"message": "hi"}

@app.get("/error-test")
def error_test():
    request_counter.add(1, {"endpoint": "/error-test", "status": "500"})
    log.error("error-test endpoint triggered a failure")
    raise HTTPException(status_code=500, detail="Intentional error")

@app.get("/health")
def health():
    return {"healthy": True}

@app.get("/slow")
def slow():
    time.sleep(random.uniform(0.5, 2))
    request_counter.add(1, {"endpoint": "/slow", "status": "200"})
    log.info("slow endpoint called")
    return {"message": "slow"}
