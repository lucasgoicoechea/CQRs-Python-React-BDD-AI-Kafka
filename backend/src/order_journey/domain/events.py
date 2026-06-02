"""Immutable domain events emitted by accepted order transitions."""

from dataclasses import dataclass
from datetime import datetime
from typing import TypeAlias


@dataclass(frozen=True, slots=True)
class OrderCreated:
    event_id: str
    order_id: str
    customer_id: str
    occurred_at: datetime
    correlation_id: str


@dataclass(frozen=True, slots=True)
class PaymentApproved:
    event_id: str
    order_id: str
    occurred_at: datetime
    correlation_id: str


@dataclass(frozen=True, slots=True)
class OrderShipped:
    event_id: str
    order_id: str
    occurred_at: datetime
    correlation_id: str


OrderEvent: TypeAlias = OrderCreated | PaymentApproved | OrderShipped

