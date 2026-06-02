"""Thin FastAPI command/query boundary."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

from order_journey.adapters.contracts import CommandBus, QueryBus
from order_journey.adapters.observability import CORRELATION_HEADER, TRACEPARENT_HEADER, CorrelationContext
from order_journey.application.commands import ApprovePayment, CommandReceipt, CreateOrder, ShipOrder
from order_journey.application.queries import GetOrderJourney, ListDelayedOrders


def create_app(command_bus: CommandBus, query_bus: QueryBus) -> Any:
    from fastapi import FastAPI, Header, Response

    app = FastAPI(title="Order Journey API")

    @app.post("/orders", status_code=202)
    def create_order(payload: dict[str, Any], response: Response, x_correlation_id: str | None = Header(default=None), traceparent: str | None = Header(default=None)) -> dict[str, str]:
        return _dispatch(command_bus, CreateOrder(customer_id=payload["customer_id"], correlation_id=x_correlation_id), response, traceparent)

    @app.post("/orders/{order_id}/payment", status_code=202)
    def approve_payment(order_id: str, response: Response, x_correlation_id: str | None = Header(default=None), traceparent: str | None = Header(default=None)) -> dict[str, str]:
        return _dispatch(command_bus, ApprovePayment(order_id=order_id, correlation_id=x_correlation_id), response, traceparent)

    @app.post("/orders/{order_id}/shipment", status_code=202)
    def ship_order(order_id: str, response: Response, x_correlation_id: str | None = Header(default=None), traceparent: str | None = Header(default=None)) -> dict[str, str]:
        return _dispatch(command_bus, ShipOrder(order_id=order_id, correlation_id=x_correlation_id), response, traceparent)

    @app.get("/orders/{order_id}")
    def get_order(order_id: str) -> Any:
        return query_bus.ask(GetOrderJourney(order_id=order_id))

    @app.get("/orders")
    def list_delayed(delayed: bool = False) -> Any:
        return query_bus.ask(ListDelayedOrders()) if delayed else ()

    return app


def _dispatch(command_bus: CommandBus, command: object, response: Any, traceparent: str | None = None) -> dict[str, str]:
    correlation_id = getattr(command, "correlation_id", None)
    headers = {CORRELATION_HEADER: correlation_id} if correlation_id else {}
    if traceparent:
        headers[TRACEPARENT_HEADER] = traceparent
    context = CorrelationContext.from_headers(headers)
    context.bind()
    receipt = command_bus.dispatch(replace(command, correlation_id=context.correlation_id))
    if not isinstance(receipt, CommandReceipt):
        raise TypeError("Command handlers must return CommandReceipt.")
    response.headers[CORRELATION_HEADER] = context.correlation_id
    if context.traceparent:
        response.headers[TRACEPARENT_HEADER] = context.traceparent
    return {"order_id": receipt.order_id, "status": receipt.status.value}
