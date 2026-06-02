"""Integration-test source examples; requires a real PostgreSQL fixture later."""

from datetime import datetime, timezone

from order_journey.domain import Order


def test_uow_contract_commits_aggregate_and_outbox_together(postgres_uow, order: Order) -> None:
    with postgres_uow as uow:
        uow.orders.add(order)
        events = order.pull_pending_events()
        uow.outbox.append(events)
        uow.commit()

    assert postgres_uow.fetch_order(order.order_id)["status"] == "created"
    assert postgres_uow.fetch_outbox(events[0].event_id)["published_at"] is None


def test_uow_contract_rolls_back_both_writes_when_outbox_fails(failing_postgres_uow, order: Order) -> None:
    try:
        with failing_postgres_uow as uow:
            uow.orders.add(order)
            events = order.pull_pending_events()
            uow.outbox.append(events)
            uow.commit()
    except Exception:
        pass

    assert failing_postgres_uow.fetch_order(order.order_id) is None
    assert failing_postgres_uow.fetch_outbox(events[0].event_id) is None


def test_duplicate_projection_does_not_duplicate_timeline(projector, envelope, journey_reader) -> None:
    projector.project(envelope)
    projector.project(envelope)

    journey = journey_reader.get_journey(envelope.aggregate_id)

    assert len(journey.timeline) == 1


def test_external_scheduler_can_mark_and_clear_delayed_projection(projector, envelope, journey_reader) -> None:
    projector.project(envelope)
    projector.mark_delayed(envelope.aggregate_id, delayed_since=datetime.now(timezone.utc))

    assert journey_reader.list_delayed_orders()[0].order_id == envelope.aggregate_id

    projector.clear_delay(envelope.aggregate_id)

    assert journey_reader.list_delayed_orders() == ()


def test_delayed_reader_filters_non_delayed_orders(journey_reader) -> None:
    delayed = journey_reader.list_delayed_orders()

    assert all(order.delayed_since is not None for order in delayed)
