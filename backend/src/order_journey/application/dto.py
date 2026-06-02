"""Read-side DTOs. These are deliberately separate from domain aggregates."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class TimelineEntry:
    event_id: str
    label: str
    occurred_at: datetime


@dataclass(frozen=True, slots=True)
class OrderJourneyView:
    order_id: str
    customer_id: str
    status: str
    timeline: tuple[TimelineEntry, ...]
    is_delayed: bool


@dataclass(frozen=True, slots=True)
class DelayedOrderView:
    order_id: str
    status: str
    delayed_since: datetime

