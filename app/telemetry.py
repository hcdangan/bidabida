"""OpenTelemetry and LangSmith setup."""

from __future__ import annotations

import os

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

from app.config import Settings
from app.logging import get_logger

logger = get_logger(__name__)
_initialized = False


def init_telemetry(settings: Settings) -> None:
    """Initialize tracing and LangSmith environment variables."""
    global _initialized
    if _initialized:
        return

    if settings.langsmith_api_key is not None:
        os.environ.setdefault("LANGSMITH_API_KEY", settings.langsmith_api_key.get_secret_value())
    os.environ.setdefault("LANGSMITH_PROJECT", settings.langsmith_project)
    os.environ.setdefault("LANGSMITH_TRACING", "true" if settings.langsmith_tracing else "false")

    if settings.otel_exporter_otlp_endpoint:
        provider = TracerProvider()
        exporter = OTLPSpanExporter(
            endpoint=settings.otel_exporter_otlp_endpoint,
            headers=settings.otel_exporter_otlp_headers,
        )
        provider.add_span_processor(BatchSpanProcessor(exporter))
        trace.set_tracer_provider(provider)
        logger.info("telemetry.enabled", endpoint=settings.otel_exporter_otlp_endpoint)
    else:
        logger.info("telemetry.disabled", reason="no OTLP endpoint")

    _initialized = True


def get_tracer(name: str):
    """Return an OpenTelemetry tracer."""
    return trace.get_tracer(name)
