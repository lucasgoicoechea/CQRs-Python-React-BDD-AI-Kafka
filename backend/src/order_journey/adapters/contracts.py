"""Narrow inward-facing contracts used by replaceable adapters.

The application slice can satisfy these protocols without importing any
infrastructure package. Adapters intentionally know only the shape of the
application boundary.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol

from order_journey.application.dto import DelayedOrderView


class CommandBus(Protocol):
    def dispatch(self, command: object) -> object: ...


class QueryBus(Protocol):
    def ask(self, query: object) -> object: ...


@dataclass(frozen=True, slots=True)
class EventEnvelope:
    event_id: str
    event_type: str
    aggregate_id: str
    occurred_at: datetime
    payload: Mapping[str, Any]
    metadata: Mapping[str, str]


class EventPublisher(Protocol):
    def publish(self, event: EventEnvelope) -> None: ...


class JourneyProjector(Protocol):
    def project(self, event: EventEnvelope) -> None: ...


class OutboxReader(Protocol):
    def pending(self, *, limit: int) -> Iterable[EventEnvelope]: ...

    def mark_published(self, event_id: str) -> None: ...

    def commit(self) -> None: ...

    def rollback(self) -> None: ...


class IncidentSummaryProvider(Protocol):
    def summarize(self, delayed_orders: tuple[DelayedOrderView, ...]) -> str: ...
