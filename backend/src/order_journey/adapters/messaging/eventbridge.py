"""Optional AWS EventBridge publisher.

This is a cloud event-routing alternative, not a Kafka compatibility layer.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from typing import Any, Protocol

from order_journey.adapters.contracts import EventEnvelope


class EventBridgeClient(Protocol):
    def put_events(self, *, Entries: list[dict[str, Any]]) -> Any: ...


class EventBridgePublisher:
    def __init__(self, client: EventBridgeClient, *, event_bus_name: str, source: str = "portfolio.orders") -> None:
        self._client = client
        self._event_bus_name = event_bus_name
        self._source = source

    def publish(self, event: EventEnvelope) -> None:
        response = self._client.put_events(
            Entries=[
                {
                    "Source": self._source,
                    "DetailType": event.event_type,
                    "Detail": json.dumps(asdict(event), default=str),
                    "EventBusName": self._event_bus_name,
                }
            ]
        )
        failed_entry_count = response.get("FailedEntryCount", 0)
        if failed_entry_count:
            failed_entries = [
                entry
                for entry in response.get("Entries", [])
                if entry.get("ErrorCode") or entry.get("ErrorMessage")
            ]
            raise RuntimeError(
                "EventBridge publication failed "
                f"for {failed_entry_count} event(s): {failed_entries}"
            )
