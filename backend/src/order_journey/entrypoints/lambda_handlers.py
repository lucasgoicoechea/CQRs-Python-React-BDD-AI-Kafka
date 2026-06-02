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
    receipt = command_bus.dispatch(_command_from_payload(payload, correlation.correlation_id))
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


def _command_from_payload(payload: dict[str, Any], correlation_id: str) -> object:
    command_type = payload["type"]
    if command_type == "CreateOrder":
        return CreateOrder(customer_id=payload["customer_id"], correlation_id=correlation_id)
    if command_type == "ApprovePayment":
        return ApprovePayment(order_id=payload["order_id"], correlation_id=correlation_id)
    if command_type == "ShipOrder":
        return ShipOrder(order_id=payload["order_id"], correlation_id=correlation_id)
    raise ValueError(f"Unsupported command type: {command_type}")


def _query_from_event(event: dict[str, Any]) -> object:
    parameters = event.get("queryStringParameters") or {}
    query_type = parameters.get("type")
    if query_type == "GetOrderJourney":
        return GetOrderJourney(order_id=parameters["order_id"])
    if query_type == "ListDelayedOrders":
        return ListDelayedOrders()
    raise ValueError(f"Unsupported query type: {query_type}")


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
