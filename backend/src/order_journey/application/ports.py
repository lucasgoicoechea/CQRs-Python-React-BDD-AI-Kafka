"""Replaceable boundaries required by the application core."""

from datetime import datetime
from typing import Protocol

from order_journey.domain import Order, OrderEvent

from .dto import DelayedOrderView, OrderJourneyView


class Clock(Protocol):
    def now(self) -> datetime: ...


class IdGenerator(Protocol):
    def new_id(self) -> str: ...


class OrderRepository(Protocol):
    def add(self, order: Order) -> None: ...

    def get(self, order_id: str) -> Order: ...

    def save(self, order: Order) -> None: ...


class OutboxRepository(Protocol):
    def append(self, events: tuple[OrderEvent, ...]) -> None: ...


class UnitOfWork(Protocol):
    orders: OrderRepository
    outbox: OutboxRepository

    def __enter__(self) -> "UnitOfWork": ...

    def __exit__(self, exc_type: object, exc_value: object, traceback: object) -> None: ...

    def commit(self) -> None: ...


class OrderJourneyReader(Protocol):
    def get_journey(self, order_id: str) -> OrderJourneyView: ...

    def list_delayed_orders(self) -> tuple[DelayedOrderView, ...]: ...


class IncidentSummaryProvider(Protocol):
    def summarize(self, delayed_orders: tuple[DelayedOrderView, ...]) -> str: ...


class Telemetry(Protocol):
    def record_command(self, command_name: str, correlation_id: str) -> None: ...

    def record_invalid_transition(self, command_name: str, correlation_id: str) -> None: ...
