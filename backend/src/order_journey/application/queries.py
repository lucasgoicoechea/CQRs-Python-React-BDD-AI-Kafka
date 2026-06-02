"""Read-side input messages."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GetOrderJourney:
    order_id: str


@dataclass(frozen=True, slots=True)
class ListDelayedOrders:
    pass


@dataclass(frozen=True, slots=True)
class SummarizeDelayedOrders:
    pass

