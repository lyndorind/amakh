import logging
import os

from fastapi import FastAPI
from opentelemetry import _logs, metrics, trace
from opentelemetry.exporter.otlp.proto.grpc._log_exporter import OTLPLogExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk._logs import LoggerProvider
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

logger = logging.getLogger(__name__)

tracer = trace.get_tracer(__name__)
meter = metrics.get_meter(__name__)
request_counter = meter.create_counter(
    name="http_requests_total",
    description="Total number of HTTP requests",
    unit="1",
)


class OTelLoggingHandler(logging.Handler):
    def __init__(
        self, logger_provider: LoggerProvider, level: int = logging.INFO
    ) -> None:
        super().__init__(level)
        self._otel_logger = logger_provider.get_logger(__name__)

    def emit(self, record: logging.LogRecord) -> None:
        severity_map = {
            logging.DEBUG: _logs.SeverityNumber.DEBUG,
            logging.INFO: _logs.SeverityNumber.INFO,
            logging.WARNING: _logs.SeverityNumber.WARN,
            logging.ERROR: _logs.SeverityNumber.ERROR,
            logging.CRITICAL: _logs.SeverityNumber.FATAL,
        }
        self._otel_logger.emit(
            _logs.LogRecord(
                timestamp=int(record.created * 1_000_000_000),
                severity_text=record.levelname,
                severity_number=severity_map.get(
                    record.levelno, _logs.SeverityNumber.INFO
                ),
                body=self.format(record),
                attributes={"logger.name": record.name},
            )
        )


def setup_telemetry(app: FastAPI) -> None:
    service_name = os.getenv("OTEL_SERVICE_NAME", "my-rest-api")
    otlp_endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
    insecure = os.getenv("OTEL_EXPORTER_OTLP_INSECURE", "true").lower() in {
        "1",
        "true",
        "yes",
    }

    resource = Resource.create({"service.name": service_name})

    tracer_provider = TracerProvider(resource=resource)
    span_exporter = OTLPSpanExporter(endpoint=otlp_endpoint, insecure=insecure)
    tracer_provider.add_span_processor(BatchSpanProcessor(span_exporter))
    trace.set_tracer_provider(tracer_provider)

    metric_exporter = OTLPMetricExporter(endpoint=otlp_endpoint, insecure=insecure)
    metric_reader = PeriodicExportingMetricReader(metric_exporter)
    meter_provider = MeterProvider(resource=resource, metric_readers=[metric_reader])
    metrics.set_meter_provider(meter_provider)

    logger_provider = LoggerProvider(resource=resource)
    log_exporter = OTLPLogExporter(endpoint=otlp_endpoint, insecure=insecure)
    logger_provider.add_log_record_processor(BatchLogRecordProcessor(log_exporter))
    _logs.set_logger_provider(logger_provider)

    otel_handler = OTelLoggingHandler(
        logger_provider=logger_provider, level=logging.INFO
    )
    logging.getLogger().addHandler(otel_handler)
    logging.getLogger().setLevel(logging.INFO)

    FastAPIInstrumentor.instrument_app(app)
    logger.info("Telemetry initialized for service '%s'", service_name)
