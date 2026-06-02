"""Integration-test source examples for retry-safe asynchronous boundaries."""

from datetime import UTC, datetime

import pytest

from order_journey.adapters.contracts import EventEnvelope
from order_journey.adapters.messaging.eventbridge import EventBridgePublisher
from order_journey.adapters.messaging.kafka import KafkaJourneyConsumer, KafkaOutboxRelay


class PartialFailureEventBridgeClient:
    def put_events(self, *, Entries):
        self.last_entries = Entries
        return {
            "FailedEntryCount": 1,
            "Entries": [{"ErrorCode": "InternalFailure", "ErrorMessage": "retry later"}],
        }


def test_eventbridge_partial_failure_is_visible_for_retry() -> None:
    client = PartialFailureEventBridgeClient()
    publisher = EventBridgePublisher(client, event_bus_name="portfolio-orders", source="portfolio.orders")
    event = EventEnvelope(
        event_id="event-1",
        event_type="OrderCreated",
        aggregate_id="order-1",
        occurred_at=datetime(2026, 1, 1, tzinfo=UTC),
        payload={"customer_id": "customer-1"},
        metadata={"x-correlation-id": "correlation-1"},
    )

    with pytest.raises(RuntimeError, match="EventBridge publication failed"):
        publisher.publish(event)

    assert client.last_entries[0]["EventBusName"] == "portfolio-orders"
    assert client.last_entries[0]["Source"] == "portfolio.orders"


def test_relay_preserves_correlation_headers(outbox, producer) -> None:
    relay = KafkaOutboxRelay(outbox, producer, topic="order-events")
    relay.publish_pending()

    assert producer.last_headers["x-correlation-id"] == outbox.event.metadata["x-correlation-id"]
    assert producer.last_headers["traceparent"] == outbox.event.metadata["traceparent"]
    assert producer.delivery_acknowledged
    assert outbox.publication_committed


def test_relay_claims_one_locked_event_per_transaction(outbox, producer) -> None:
    relay = KafkaOutboxRelay(outbox, producer, topic="order-events")

    relay.publish_pending(limit=3)

    assert outbox.requested_limits == [1, 1, 1]


def test_projector_is_idempotent(projector, encoded_event, kafka_headers) -> None:
    consumer = KafkaJourneyConsumer(projector)
    consumer.consume(encoded_event, kafka_headers)
    consumer.consume(encoded_event, kafka_headers)

    assert projector.timeline_entry_count == 1
