from datetime import UTC, datetime

import pytest

from order_journey.domain import InvalidOrderTransition, Order, OrderStatus

NOW = datetime(2026, 6, 2, tzinfo=UTC)


def test_order_records_the_valid_customer_journey() -> None:
    order = Order.create(
        order_id="order-1",
        customer_id="customer-1",
        event_id="event-1",
        occurred_at=NOW,
        correlation_id="trace-1",
    )
    order.approve_payment(event_id="event-2", occurred_at=NOW, correlation_id="trace-1")
    order.ship(event_id="event-3", occurred_at=NOW, correlation_id="trace-1")

    events = order.pull_pending_events()

    assert order.status is OrderStatus.SHIPPED
    assert [type(event).__name__ for event in events] == [
        "OrderCreated",
        "PaymentApproved",
        "OrderShipped",
    ]
    assert {event.correlation_id for event in events} == {"trace-1"}


def test_order_rejects_shipping_before_payment_without_mutating_state() -> None:
    order = Order.create(
        order_id="order-1",
        customer_id="customer-1",
        event_id="event-1",
        occurred_at=NOW,
        correlation_id="trace-1",
    )
    order.pull_pending_events()

    with pytest.raises(InvalidOrderTransition):
        order.ship(event_id="event-2", occurred_at=NOW, correlation_id="trace-1")

    assert order.status is OrderStatus.CREATED
    assert order.pull_pending_events() == ()

