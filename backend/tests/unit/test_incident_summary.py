from datetime import UTC, datetime

from order_journey.application.dto import DelayedOrderView
from order_journey.application.incident_summary import IncidentSummaryService

NOW = datetime(2026, 6, 2, tzinfo=UTC)


class UnavailableProvider:
    def summarize(self, delayed_orders: tuple[DelayedOrderView, ...]) -> str:
        raise RuntimeError("provider unavailable")


def test_incident_summary_degrades_to_a_deterministic_fallback() -> None:
    orders = (
        DelayedOrderView("order-b", "created", NOW),
        DelayedOrderView("order-a", "payment_approved", NOW),
    )

    summary = IncidentSummaryService(UnavailableProvider()).summarize(orders)

    assert summary == "2 delayed orders: order-a, order-b."

