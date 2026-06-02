from dataclasses import dataclass, field
from datetime import UTC, datetime

import pytest

from order_journey.application.commands import CreateOrder, ShipOrder
from order_journey.application.handlers import CreateOrderHandler, ShipOrderHandler
from order_journey.application.ports import UnitOfWork
from order_journey.domain import InvalidOrderTransition, Order, OrderEvent, OrderStatus

NOW = datetime(2026, 6, 2, tzinfo=UTC)


@dataclass
class FakeOrders:
    values: dict[str, Order] = field(default_factory=dict)

    def add(self, order: Order) -> None:
        self.values[order.order_id] = order

    def get(self, order_id: str) -> Order:
        return self.values[order_id]

    def save(self, order: Order) -> None:
        self.values[order.order_id] = order


@dataclass
class FakeOutbox:
    events: list[OrderEvent] = field(default_factory=list)

    def append(self, events: tuple[OrderEvent, ...]) -> None:
        self.events.extend(events)


class FakeUnitOfWork:
    def __init__(self) -> None:
        self.orders = FakeOrders()
        self.outbox = FakeOutbox()
        self.committed = False

    def __enter__(self) -> "FakeUnitOfWork":
        return self

    def __exit__(self, exc_type: object, exc_value: object, traceback: object) -> None:
        return None

    def commit(self) -> None:
        self.committed = True


class StubClock:
    def now(self) -> datetime:
        return NOW


class StubIds:
    def __init__(self) -> None:
        self._current = 0

    def new_id(self) -> str:
        self._current += 1
        return f"id-{self._current}"


@dataclass
class SpyTelemetry:
    accepted: list[tuple[str, str]] = field(default_factory=list)
    rejected: list[tuple[str, str]] = field(default_factory=list)

    def record_command(self, command_name: str, correlation_id: str) -> None:
        self.accepted.append((command_name, correlation_id))

    def record_invalid_transition(self, command_name: str, correlation_id: str) -> None:
        self.rejected.append((command_name, correlation_id))


def test_create_order_stages_event_and_aggregate_before_one_commit() -> None:
    uow = FakeUnitOfWork()
    handler = CreateOrderHandler(
        unit_of_work=lambda: uow, clock=StubClock(), ids=StubIds(), telemetry=SpyTelemetry()
    )

    receipt = handler(CreateOrder(customer_id="customer-1", correlation_id="trace-1"))

    assert receipt.status is OrderStatus.CREATED
    assert uow.committed is True
    assert list(uow.orders.values) == [receipt.order_id]
    assert [type(event).__name__ for event in uow.outbox.events] == ["OrderCreated"]


def test_invalid_shipment_never_commits_or_appends_an_event() -> None:
    uow = FakeUnitOfWork()
    uow.orders.add(
        Order.create(
            order_id="order-1",
            customer_id="customer-1",
            event_id="event-1",
            occurred_at=NOW,
            correlation_id="trace-1",
        )
    )
    uow.orders.get("order-1").pull_pending_events()
    telemetry = SpyTelemetry()
    handler = ShipOrderHandler(
        unit_of_work=lambda: uow, clock=StubClock(), ids=StubIds(), telemetry=telemetry
    )

    with pytest.raises(InvalidOrderTransition):
        handler(ShipOrder(order_id="order-1", correlation_id="trace-2"))

    assert uow.committed is False
    assert uow.outbox.events == []
    assert telemetry.rejected == [("ShipOrder", "trace-2")]


def accepts_unit_of_work_contract(unit_of_work: UnitOfWork) -> UnitOfWork:
    """Static typing example: adapter fakes and production UoWs satisfy the same port."""
    return unit_of_work
