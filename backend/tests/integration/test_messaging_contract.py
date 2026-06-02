"""Integration-test source examples for retry-safe asynchronous boundaries."""

from order_journey.adapters.messaging.kafka import KafkaJourneyConsumer, KafkaOutboxRelay


def test_relay_preserves_correlation_headers(outbox, producer) -> None:
    relay = KafkaOutboxRelay(outbox, producer, topic="order-events")
    relay.publish_pending()

    assert producer.last_headers["x-correlation-id"] == outbox.event.metadata["x-correlation-id"]
    assert producer.last_headers["traceparent"] == outbox.event.metadata["traceparent"]
    assert producer.delivery_acknowledged
    assert outbox.publication_committed


def test_projector_is_idempotent(projector, encoded_event, kafka_headers) -> None:
    consumer = KafkaJourneyConsumer(projector)
    consumer.consume(encoded_event, kafka_headers)
    consumer.consume(encoded_event, kafka_headers)

    assert projector.timeline_entry_count == 1
