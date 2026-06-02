"""Write-side input messages and receipts."""

from dataclasses import dataclass

from order_journey.domain import OrderStatus


@dataclass(frozen=True, slots=True)
class CreateOrder:
    customer_id: str
    correlation_id: str | None = None


@dataclass(frozen=True, slots=True)
class ApprovePayment:
    order_id: str
    correlation_id: str | None = None


@dataclass(frozen=True, slots=True)
class ShipOrder:
    order_id: str
    correlation_id: str | None = None


@dataclass(frozen=True, slots=True)
class CommandReceipt:
    order_id: str
    status: OrderStatus
    correlation_id: str

