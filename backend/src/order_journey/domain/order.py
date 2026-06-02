"""Order aggregate and its state-transition invariants."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum

from .errors import InvalidOrderTransition
from .events import OrderCreated, OrderEvent, OrderShipped, PaymentApproved


class OrderStatus(StrEnum):
    CREATED = "created"
    PAYMENT_APPROVED = "payment_approved"
    SHIPPED = "shipped"


@dataclass(slots=True)
class Order:
    order_id: str
    customer_id: str
    status: OrderStatus
    _pending_events: list[OrderEvent] = field(default_factory=list, repr=False)

    @classmethod
    def create(
        cls,
        *,
        order_id: str,
        customer_id: str,
        event_id: str,
        occurred_at: datetime,
        correlation_id: str,
    ) -> "Order":
        order = cls(order_id=order_id, customer_id=customer_id, status=OrderStatus.CREATED)
        order._pending_events.append(
            OrderCreated(
                event_id=event_id,
                order_id=order_id,
                customer_id=customer_id,
                occurred_at=occurred_at,
                correlation_id=correlation_id,
            )
        )
        return order

    def approve_payment(
        self, *, event_id: str, occurred_at: datetime, correlation_id: str
    ) -> None:
        if self.status is not OrderStatus.CREATED:
            raise InvalidOrderTransition("Payment can only be approved for a created order.")
        self.status = OrderStatus.PAYMENT_APPROVED
        self._pending_events.append(
            PaymentApproved(
                event_id=event_id,
                order_id=self.order_id,
                occurred_at=occurred_at,
                correlation_id=correlation_id,
            )
        )

    def ship(self, *, event_id: str, occurred_at: datetime, correlation_id: str) -> None:
        if self.status is not OrderStatus.PAYMENT_APPROVED:
            raise InvalidOrderTransition("An order must be paid before it can be shipped.")
        self.status = OrderStatus.SHIPPED
        self._pending_events.append(
            OrderShipped(
                event_id=event_id,
                order_id=self.order_id,
                occurred_at=occurred_at,
                correlation_id=correlation_id,
            )
        )

    def pull_pending_events(self) -> tuple[OrderEvent, ...]:
        events = tuple(self._pending_events)
        self._pending_events.clear()
        return events

