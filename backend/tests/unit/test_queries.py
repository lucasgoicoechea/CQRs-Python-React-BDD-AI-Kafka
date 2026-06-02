from datetime import UTC, datetime

from order_journey.application.dto import DelayedOrderView, OrderJourneyView, TimelineEntry
from order_journey.application.handlers import GetOrderJourneyHandler
from order_journey.application.queries import GetOrderJourney

NOW = datetime(2026, 6, 2, tzinfo=UTC)


class SpyReader:
    def __init__(self) -> None:
        self.requested_order_ids: list[str] = []

    def get_journey(self, order_id: str) -> OrderJourneyView:
        self.requested_order_ids.append(order_id)
        return OrderJourneyView(
            order_id=order_id,
            customer_id="customer-1",
            status="created",
            timeline=(TimelineEntry("event-1", "Order created", NOW),),
            is_delayed=False,
        )

    def list_delayed_orders(self) -> tuple[DelayedOrderView, ...]:
        return ()


def test_journey_query_reads_projection_without_loading_an_aggregate() -> None:
    reader = SpyReader()

    result = GetOrderJourneyHandler(reader)(GetOrderJourney(order_id="order-1"))

    assert result.order_id == "order-1"
    assert reader.requested_order_ids == ["order-1"]
