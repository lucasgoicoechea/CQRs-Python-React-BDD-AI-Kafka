"""PostgreSQL repository, read model, and transactional outbox sketches.

The connection protocol deliberately mirrors the small subset needed from a
DB-API-compatible driver. A production composition can bind psycopg without
leaking it into the application layer.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable, Mapping
from dataclasses import asdict
from datetime import datetime
from typing import Any, Protocol

from order_journey.adapters.contracts import EventEnvelope
from order_journey.adapters.observability import current_trace_headers
from order_journey.application.dto import DelayedOrderView, OrderJourneyView, TimelineEntry
from order_journey.domain import Order, OrderEvent, OrderStatus


class Cursor(Protocol):
    def execute(self, statement: str, parameters: Mapping[str, Any] | None = None) -> Any: ...

    def fetchall(self) -> Iterable[Mapping[str, Any]]: ...

    def fetchone(self) -> Mapping[str, Any] | None: ...


class Connection(Protocol):
    def cursor(self) -> Cursor: ...

    def commit(self) -> None: ...

    def rollback(self) -> None: ...


class PostgresOrderRepository:
    def __init__(self, connection: Connection) -> None:
        self._cursor = connection.cursor()

    def add(self, order: Order) -> None:
        self._cursor.execute(
            """
            INSERT INTO orders (order_id, customer_id, status)
            VALUES (%(order_id)s, %(customer_id)s, %(status)s)
            """,
            _order_parameters(order),
        )

    def get(self, order_id: str) -> Order:
        self._cursor.execute(
            "SELECT order_id, customer_id, status FROM orders WHERE order_id = %(order_id)s",
            {"order_id": order_id},
        )
        row = self._cursor.fetchone()
        if row is None:
            raise LookupError(f"Order not found: {order_id}")
        return Order(
            order_id=str(row["order_id"]),
            customer_id=str(row["customer_id"]),
            status=OrderStatus(str(row["status"])),
        )

    def save(self, order: Order) -> None:
        self._cursor.execute(
            """
            UPDATE orders
            SET customer_id = %(customer_id)s, status = %(status)s
            WHERE order_id = %(order_id)s
            """,
            _order_parameters(order),
        )


class PostgresOutboxRepository:
    def __init__(self, connection: Connection) -> None:
        self._connection = connection
        self._cursor = connection.cursor()

    def append(self, events: tuple[OrderEvent, ...]) -> None:
        for event in events:
            envelope = _event_to_envelope(event)
            self._cursor.execute(
                """
                INSERT INTO outbox_events
                  (event_id, event_type, aggregate_id, occurred_at, payload, metadata)
                VALUES
                  (%(event_id)s, %(event_type)s, %(aggregate_id)s, %(occurred_at)s,
                   %(payload)s, %(metadata)s)
                """,
                {
                    **asdict(envelope),
                    "payload": json.dumps(envelope.payload, default=str),
                    "metadata": json.dumps(envelope.metadata),
                },
            )

    def pending(self, *, limit: int) -> Iterable[EventEnvelope]:
        self._cursor.execute(
            """
            SELECT event_id, event_type, aggregate_id, occurred_at, payload, metadata
            FROM outbox_events
            WHERE published_at IS NULL
            ORDER BY occurred_at
            FOR UPDATE SKIP LOCKED
            LIMIT %(limit)s
            """,
            {"limit": limit},
        )
        return (_event_from_row(row) for row in self._cursor.fetchall())

    def mark_published(self, event_id: str) -> None:
        self._cursor.execute(
            "UPDATE outbox_events SET published_at = NOW() WHERE event_id = %(event_id)s",
            {"event_id": event_id},
        )

    def commit(self) -> None:
        """Commit relay markers only after the broker acknowledged delivery."""
        self._connection.commit()

    def rollback(self) -> None:
        self._connection.rollback()


class PostgresJourneyProjection:
    """Idempotent read-side projection guarded by event id."""

    def __init__(self, connection: Connection) -> None:
        self._connection = connection
        self._cursor = connection.cursor()

    def project(self, event: EventEnvelope) -> None:
        self._cursor.execute(
            """
            INSERT INTO projected_events
              (event_id, aggregate_id, event_type, occurred_at, payload, metadata)
            VALUES
              (%(event_id)s, %(aggregate_id)s, %(event_type)s, %(occurred_at)s,
               %(payload)s, %(metadata)s)
            ON CONFLICT (event_id) DO NOTHING
            RETURNING event_id
            """,
            {
                **asdict(event),
                "payload": json.dumps(event.payload),
                "metadata": json.dumps(event.metadata),
            },
        )
        if self._cursor.fetchone() is None:
            self._connection.commit()
            return
        self._upsert_journey(event)
        self._connection.commit()

    def mark_delayed(self, order_id: str, *, delayed_since: datetime) -> None:
        """Persist delay classification calculated by an external scheduler."""
        self._cursor.execute(
            """
            UPDATE order_journey_projections
            SET is_delayed = TRUE, delayed_since = %(delayed_since)s
            WHERE order_id = %(order_id)s
            """,
            {"order_id": order_id, "delayed_since": delayed_since},
        )
        self._connection.commit()

    def clear_delay(self, order_id: str) -> None:
        """Clear a delay after a scheduler observes recovery or completion."""
        self._cursor.execute(
            """
            UPDATE order_journey_projections
            SET is_delayed = FALSE, delayed_since = NULL
            WHERE order_id = %(order_id)s
            """,
            {"order_id": order_id},
        )
        self._connection.commit()

    def _upsert_journey(self, event: EventEnvelope) -> None:
        status = _status_for(event.event_type)
        self._cursor.execute(
            """
            INSERT INTO order_journey_projections
              (order_id, customer_id, status, is_delayed, updated_at)
            VALUES
              (%(order_id)s, %(customer_id)s, %(status)s, FALSE, %(occurred_at)s)
            ON CONFLICT (order_id) DO UPDATE
            SET status = EXCLUDED.status, updated_at = EXCLUDED.updated_at
            """,
            {
                "order_id": event.aggregate_id,
                "customer_id": event.payload.get("customer_id"),
                "status": status,
                "occurred_at": event.occurred_at,
            },
        )
        self._cursor.execute(
            """
            INSERT INTO order_journey_timeline (event_id, order_id, label, occurred_at)
            VALUES (%(event_id)s, %(order_id)s, %(label)s, %(occurred_at)s)
            ON CONFLICT (event_id) DO NOTHING
            """,
            {
                "event_id": event.event_id,
                "order_id": event.aggregate_id,
                "label": status,
                "occurred_at": event.occurred_at,
            },
        )


class PostgresOrderJourneyReader:
    """Concrete query-side adapter; it never rebuilds views from aggregates."""

    def __init__(self, connection: Connection) -> None:
        self._cursor = connection.cursor()

    def get_journey(self, order_id: str) -> OrderJourneyView:
        self._cursor.execute(
            """
            SELECT order_id, customer_id, status, is_delayed
            FROM order_journey_projections WHERE order_id = %(order_id)s
            """,
            {"order_id": order_id},
        )
        journey = self._cursor.fetchone()
        if journey is None:
            raise LookupError(f"Order journey not found: {order_id}")
        self._cursor.execute(
            """
            SELECT event_id, label, occurred_at
            FROM order_journey_timeline
            WHERE order_id = %(order_id)s ORDER BY occurred_at
            """,
            {"order_id": order_id},
        )
        return OrderJourneyView(
            order_id=str(journey["order_id"]),
            customer_id=str(journey["customer_id"]),
            status=str(journey["status"]),
            timeline=tuple(
                TimelineEntry(
                    event_id=str(row["event_id"]),
                    label=str(row["label"]),
                    occurred_at=_datetime(row["occurred_at"]),
                )
                for row in self._cursor.fetchall()
            ),
            is_delayed=bool(journey["is_delayed"]),
        )

    def list_delayed_orders(self) -> tuple[DelayedOrderView, ...]:
        self._cursor.execute(
            """
            SELECT order_id, status, delayed_since
            FROM order_journey_projections
            WHERE is_delayed = TRUE ORDER BY delayed_since
            """
        )
        return tuple(
            DelayedOrderView(
                order_id=str(row["order_id"]),
                status=str(row["status"]),
                delayed_since=_datetime(row["delayed_since"]),
            )
            for row in self._cursor.fetchall()
        )


class PostgresUnitOfWork:
    """Commits aggregate and outbox writes through the same connection."""

    def __init__(self, connection_factory: Callable[[], Connection]) -> None:
        self._connection = connection_factory()
        self.orders = PostgresOrderRepository(self._connection)
        self.outbox = PostgresOutboxRepository(self._connection)

    def commit(self) -> None:
        self._connection.commit()

    def rollback(self) -> None:
        self._connection.rollback()

    def __enter__(self) -> "PostgresUnitOfWork":
        return self

    def __exit__(self, exc_type: object, exc: object, traceback: object) -> None:
        if exc_type is not None:
            self.rollback()


def _event_from_row(row: Mapping[str, Any]) -> EventEnvelope:
    return EventEnvelope(
        event_id=str(row["event_id"]),
        event_type=str(row["event_type"]),
        aggregate_id=str(row["aggregate_id"]),
        occurred_at=_datetime(row["occurred_at"]),
        payload=_json_mapping(row["payload"]),
        metadata={str(key): str(value) for key, value in _json_mapping(row["metadata"]).items()},
    )


def _json_mapping(value: Any) -> Mapping[str, Any]:
    return json.loads(value) if isinstance(value, str) else value


def _event_to_envelope(event: OrderEvent) -> EventEnvelope:
    payload = asdict(event)
    return EventEnvelope(
        event_id=event.event_id,
        event_type=type(event).__name__,
        aggregate_id=event.order_id,
        occurred_at=event.occurred_at,
        payload=payload,
        metadata={**current_trace_headers(), "x-correlation-id": event.correlation_id},
    )


def _order_parameters(order: Order) -> dict[str, str]:
    return {
        "order_id": order.order_id,
        "customer_id": order.customer_id,
        "status": order.status.value,
    }


def _datetime(value: Any) -> datetime:
    return value if isinstance(value, datetime) else datetime.fromisoformat(str(value))


def _status_for(event_type: str) -> str:
    return {
        "OrderCreated": "created",
        "PaymentApproved": "payment_approved",
        "OrderShipped": "shipped",
    }[event_type]
