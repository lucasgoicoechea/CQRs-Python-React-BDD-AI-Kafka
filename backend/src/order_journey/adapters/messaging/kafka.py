"""Local Kafka relay and projector adapters."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import asdict
from datetime import datetime
from typing import Any, Protocol

from order_journey.adapters.contracts import EventEnvelope, JourneyProjector, OutboxReader
from order_journey.adapters.observability import CORRELATION_HEADER, TRACEPARENT_HEADER, CorrelationContext


class KafkaProducer(Protocol):
    def send(self, topic: str, *, key: bytes, value: bytes, headers: list[tuple[str, bytes]]) -> Any: ...


class KafkaOutboxRelay:
    def __init__(self, outbox: OutboxReader, producer: KafkaProducer, *, topic: str) -> None:
        self._outbox = outbox
        self._producer = producer
        self._topic = topic

    def publish_pending(self, *, limit: int = 100) -> int:
        published = 0
        try:
            for _ in range(limit):
                event = next(iter(self._outbox.pending(limit=1)), None)
                if event is None:
                    break
                delivery = self._producer.send(
                    self._topic,
                    key=event.aggregate_id.encode(),
                    value=json.dumps(asdict(event), default=str).encode(),
                    headers=_headers(event.metadata),
                )
                _await_delivery_ack(delivery)
                self._outbox.mark_published(event.event_id)
                self._outbox.commit()
                published += 1
        except Exception:
            self._outbox.rollback()
            raise
        return published


class KafkaJourneyConsumer:
    def __init__(self, projector: JourneyProjector) -> None:
        self._projector = projector

    def consume(self, payload: bytes, headers: list[tuple[str, bytes]]) -> None:
        data = json.loads(payload)
        metadata = {key: value.decode() for key, value in headers}
        CorrelationContext.from_headers(metadata).bind()
        self._projector.project(
            EventEnvelope(
                event_id=data["event_id"],
                event_type=data["event_type"],
                aggregate_id=data["aggregate_id"],
                occurred_at=datetime.fromisoformat(data["occurred_at"]),
                payload=data["payload"],
                metadata={**data.get("metadata", {}), **metadata},
            )
        )


def _headers(metadata: Mapping[str, str]) -> list[tuple[str, bytes]]:
    return [
        (key, metadata[key].encode())
        for key in (CORRELATION_HEADER, TRACEPARENT_HEADER)
        if metadata.get(key)
    ]


def _await_delivery_ack(delivery: Any) -> None:
    """Kafka clients return a future-like delivery result from send()."""
    get = getattr(delivery, "get", None)
    if not callable(get):
        raise TypeError("Kafka producer send() must return an acknowledgement future.")
    get(timeout=10)
