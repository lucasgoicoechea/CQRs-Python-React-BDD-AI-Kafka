"""Contract-test source examples for the explicit AWS event route."""

from order_journey.adapters.messaging.eventbridge import EventBridgePublisher


def test_eventbridge_uses_configured_bus_and_portfolio_source(client, envelope) -> None:
    publisher = EventBridgePublisher(client, event_bus_name="portfolio-orders")

    publisher.publish(envelope)

    entry = client.last_entries[0]
    assert entry["EventBusName"] == "portfolio-orders"
    assert entry["Source"] == "portfolio.orders"
