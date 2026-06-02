"""Thin API Gateway/Lambda adapters delegating to the same application buses."""

from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from typing import Any

from order_journey.adapters.contracts import CommandBus, QueryBus
from order_journey.adapters.observability import CorrelationContext
from order_journey.application.commands import ApprovePayment, CommandReceipt, CreateOrder, ShipOrder
from order_journey.application.queries import GetOrderJourney, ListDelayedOrders

_command_bus: CommandBus | None = None
_query_bus: QueryBus | None = None


def configure(*, command_bus: CommandBus, query_bus: QueryBus) -> None:
    """Composition roots call this once while AWS keeps two-argument handlers."""
    global _command_bus, _query_bus
    _command_bus = command_bus
    _query_bus = query_bus


def handle_command(event: dict[str, Any], _context: Any) -> dict[str, Any]:
    return dispatch_command(event, _context, command_bus=_require(_command_bus, "command"))


def dispatch_command(event: dict[str, Any], _context: Any, *, command_bus: CommandBus) -> dict[str, Any]:
    correlation = CorrelationContext.from_headers(event.get("headers") or {})
    correlation.bind()
    payload = json.loads(event.get("body") or "{}")
    receipt = command_bus.dispatch(_command_from_event(event, payload, correlation.correlation_id))
    if not isinstance(receipt, CommandReceipt):
        raise TypeError("Command handlers must return CommandReceipt.")
    return {
        "statusCode": 202,
        "headers": correlation.as_headers(),
        "body": json.dumps({"order_id": receipt.order_id, "status": receipt.status.value}),
    }


def handle_query(event: dict[str, Any], _context: Any) -> dict[str, Any]:
    return dispatch_query(event, _context, query_bus=_require(_query_bus, "query"))


def dispatch_query(event: dict[str, Any], _context: Any, *, query_bus: QueryBus) -> dict[str, Any]:
    correlation = CorrelationContext.from_headers(event.get("headers") or {})
    correlation.bind()
    query = _query_from_event(event)
    result = query_bus.ask(query)
    return {"statusCode": 200, "headers": correlation.as_headers(), "body": json.dumps(_jsonable(result), default=str)}


def _command_from_event(event: dict[str, Any], payload: dict[str, Any], correlation_id: str) -> object:
    method, path = _http_route(event)
    order_id = (event.get("pathParameters") or {}).get("order_id")
    if method == "POST" and path == "/orders":
        return CreateOrder(customer_id=payload["customer_id"], correlation_id=correlation_id)
    if method == "POST" and path.endswith("/payment") and order_id:
        return ApprovePayment(order_id=order_id, correlation_id=correlation_id)
    if method == "POST" and path.endswith("/shipment") and order_id:
        return ShipOrder(order_id=order_id, correlation_id=correlation_id)
    return _command_from_payload(payload, correlation_id)


def _command_from_payload(payload: dict[str, Any], correlation_id: str) -> object:
    """Retain an explicit internal dispatch seam for non-HTTP compositions."""
    command_type = payload.get("type")
    if command_type == "CreateOrder":
        return CreateOrder(customer_id=payload["customer_id"], correlation_id=correlation_id)
    if command_type == "ApprovePayment":
        return ApprovePayment(order_id=payload["order_id"], correlation_id=correlation_id)
    if command_type == "ShipOrder":
        return ShipOrder(order_id=payload["order_id"], correlation_id=correlation_id)
    raise ValueError(f"Unsupported command type: {command_type}")


def _query_from_event(event: dict[str, Any]) -> object:
    method, path = _http_route(event)
    parameters = event.get("queryStringParameters") or {}
    order_id = (event.get("pathParameters") or {}).get("order_id")
    if method == "GET" and path == "/orders" and parameters.get("delayed", "").lower() == "true":
        return ListDelayedOrders()
    if method == "GET" and order_id:
        return GetOrderJourney(order_id=order_id)
    query_type = parameters.get("type")
    if query_type == "GetOrderJourney":
        return GetOrderJourney(order_id=parameters["order_id"])
    if query_type == "ListDelayedOrders":
        return ListDelayedOrders()
    raise ValueError(f"Unsupported query type: {query_type}")


def _http_route(event: dict[str, Any]) -> tuple[str, str]:
    context = event.get("requestContext") or {}
    http = context.get("http") or {}
    return str(http.get("method", "")).upper(), str(event.get("rawPath", ""))


def _jsonable(value: Any) -> Any:
    if is_dataclass(value):
        return asdict(value)
    if isinstance(value, tuple):
        return [_jsonable(item) for item in value]
    return value


def _require(bus: Any, kind: str) -> Any:
    if bus is None:
        raise RuntimeError(f"Lambda {kind} bus was not configured by the composition root.")
    return bus
