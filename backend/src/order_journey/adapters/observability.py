"""Correlation propagation and telemetry seams.

OpenTelemetry objects are injected instead of imported here so observability
remains optional for local review and replaceable in deployed compositions.
"""

from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass
from typing import Any, Mapping, Protocol
from uuid import uuid4

CORRELATION_HEADER = "x-correlation-id"
TRACEPARENT_HEADER = "traceparent"
_correlation_id: ContextVar[str | None] = ContextVar("correlation_id", default=None)
_traceparent: ContextVar[str | None] = ContextVar("traceparent", default=None)


class StructuredLogger(Protocol):
    def info(self, event: str, **fields: Any) -> None: ...

    def error(self, event: str, **fields: Any) -> None: ...


class Metrics(Protocol):
    def increment(self, name: str, *, tags: Mapping[str, str] | None = None) -> None: ...

    def observe(self, name: str, value: float, *, tags: Mapping[str, str] | None = None) -> None: ...


@dataclass(frozen=True, slots=True)
class CorrelationContext:
    correlation_id: str
    traceparent: str | None = None

    @classmethod
    def from_headers(cls, headers: Mapping[str, str]) -> "CorrelationContext":
        normalized = {key.lower(): value for key, value in headers.items()}
        return cls(
            correlation_id=normalized.get(CORRELATION_HEADER) or str(uuid4()),
            traceparent=normalized.get(TRACEPARENT_HEADER),
        )

    def as_headers(self) -> dict[str, str]:
        headers = {CORRELATION_HEADER: self.correlation_id}
        if self.traceparent:
            headers[TRACEPARENT_HEADER] = self.traceparent
        return headers

    def bind(self) -> None:
        _correlation_id.set(self.correlation_id)
        _traceparent.set(self.traceparent)


def current_correlation_id() -> str:
    correlation_id = _correlation_id.get()
    if correlation_id is None:
        correlation_id = str(uuid4())
        _correlation_id.set(correlation_id)
    return correlation_id


def current_trace_headers() -> dict[str, str]:
    """Return bound transport metadata without coupling the core to tracing."""
    headers = {CORRELATION_HEADER: current_correlation_id()}
    traceparent = _traceparent.get()
    if traceparent:
        headers[TRACEPARENT_HEADER] = traceparent
    return headers
