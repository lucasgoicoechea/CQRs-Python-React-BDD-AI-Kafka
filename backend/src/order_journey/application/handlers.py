"""Command and query handlers with explicit write/read separation."""

from collections.abc import Callable

from order_journey.domain import InvalidOrderTransition, Order

from .commands import ApprovePayment, CommandReceipt, CreateOrder, ShipOrder
from .dto import DelayedOrderView, OrderJourneyView
from .ports import Clock, IdGenerator, OrderJourneyReader, Telemetry, UnitOfWork
from .queries import GetOrderJourney, ListDelayedOrders


class CreateOrderHandler:
    def __init__(
        self,
        *,
        unit_of_work: Callable[[], UnitOfWork],
        clock: Clock,
        ids: IdGenerator,
        telemetry: Telemetry,
    ) -> None:
        self._unit_of_work = unit_of_work
        self._clock = clock
        self._ids = ids
        self._telemetry = telemetry

    def __call__(self, command: CreateOrder) -> CommandReceipt:
        correlation_id = command.correlation_id or self._ids.new_id()
        order = Order.create(
            order_id=self._ids.new_id(),
            customer_id=command.customer_id,
            event_id=self._ids.new_id(),
            occurred_at=self._clock.now(),
            correlation_id=correlation_id,
        )
        with self._unit_of_work() as uow:
            uow.orders.add(order)
            uow.outbox.append(order.pull_pending_events())
            uow.commit()
        self._telemetry.record_command(type(command).__name__, correlation_id)
        return CommandReceipt(order.order_id, order.status, correlation_id)


class ApprovePaymentHandler:
    def __init__(
        self,
        *,
        unit_of_work: Callable[[], UnitOfWork],
        clock: Clock,
        ids: IdGenerator,
        telemetry: Telemetry,
    ) -> None:
        self._unit_of_work = unit_of_work
        self._clock = clock
        self._ids = ids
        self._telemetry = telemetry

    def __call__(self, command: ApprovePayment) -> CommandReceipt:
        correlation_id = command.correlation_id or self._ids.new_id()
        with self._unit_of_work() as uow:
            order = uow.orders.get(command.order_id)
            try:
                order.approve_payment(
                    event_id=self._ids.new_id(),
                    occurred_at=self._clock.now(),
                    correlation_id=correlation_id,
                )
            except InvalidOrderTransition:
                self._telemetry.record_invalid_transition(type(command).__name__, correlation_id)
                raise
            uow.orders.save(order)
            uow.outbox.append(order.pull_pending_events())
            uow.commit()
        self._telemetry.record_command(type(command).__name__, correlation_id)
        return CommandReceipt(order.order_id, order.status, correlation_id)


class ShipOrderHandler:
    def __init__(
        self,
        *,
        unit_of_work: Callable[[], UnitOfWork],
        clock: Clock,
        ids: IdGenerator,
        telemetry: Telemetry,
    ) -> None:
        self._unit_of_work = unit_of_work
        self._clock = clock
        self._ids = ids
        self._telemetry = telemetry

    def __call__(self, command: ShipOrder) -> CommandReceipt:
        correlation_id = command.correlation_id or self._ids.new_id()
        with self._unit_of_work() as uow:
            order = uow.orders.get(command.order_id)
            try:
                order.ship(
                    event_id=self._ids.new_id(),
                    occurred_at=self._clock.now(),
                    correlation_id=correlation_id,
                )
            except InvalidOrderTransition:
                self._telemetry.record_invalid_transition(type(command).__name__, correlation_id)
                raise
            uow.orders.save(order)
            uow.outbox.append(order.pull_pending_events())
            uow.commit()
        self._telemetry.record_command(type(command).__name__, correlation_id)
        return CommandReceipt(order.order_id, order.status, correlation_id)


class GetOrderJourneyHandler:
    def __init__(self, reader: OrderJourneyReader) -> None:
        self._reader = reader

    def __call__(self, query: GetOrderJourney) -> OrderJourneyView:
        return self._reader.get_journey(query.order_id)


class ListDelayedOrdersHandler:
    def __init__(self, reader: OrderJourneyReader) -> None:
        self._reader = reader

    def __call__(self, query: ListDelayedOrders) -> tuple[DelayedOrderView, ...]:
        return self._reader.list_delayed_orders()
