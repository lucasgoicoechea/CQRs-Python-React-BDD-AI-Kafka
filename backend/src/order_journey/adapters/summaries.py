"""Optional incident-summary provider with a safe deterministic fallback."""

from __future__ import annotations

from order_journey.adapters.contracts import IncidentSummaryProvider
from order_journey.application.dto import DelayedOrderView


class DeterministicIncidentSummary:
    def summarize(self, delayed_orders: tuple[DelayedOrderView, ...]) -> str:
        if not delayed_orders:
            return "No delayed orders."
        order_ids = ", ".join(sorted(order.order_id for order in delayed_orders))
        return f"{len(delayed_orders)} delayed order(s): {order_ids}."


class ResilientIncidentSummary:
    def __init__(
        self,
        provider: IncidentSummaryProvider | None,
        *,
        fallback: IncidentSummaryProvider | None = None,
    ) -> None:
        self._provider = provider
        self._fallback = fallback or DeterministicIncidentSummary()

    def summarize(self, delayed_orders: tuple[DelayedOrderView, ...]) -> str:
        if self._provider is not None:
            try:
                summary = self._provider.summarize(delayed_orders).strip()
                if summary:
                    return summary
            except Exception:
                pass
        return self._fallback.summarize(delayed_orders)
