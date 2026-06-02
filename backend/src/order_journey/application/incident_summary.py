"""Optional AI-assisted summaries with deterministic degradation."""

from .dto import DelayedOrderView
from .ports import IncidentSummaryProvider


class IncidentSummaryService:
    def __init__(self, provider: IncidentSummaryProvider | None = None) -> None:
        self._provider = provider

    def summarize(self, delayed_orders: tuple[DelayedOrderView, ...]) -> str:
        if self._provider is not None:
            try:
                summary = self._provider.summarize(delayed_orders).strip()
                if summary:
                    return summary
            except Exception:
                # An optional provider must never affect order operations.
                pass
        return self._fallback(delayed_orders)

    @staticmethod
    def _fallback(delayed_orders: tuple[DelayedOrderView, ...]) -> str:
        count = len(delayed_orders)
        if count == 0:
            return "No delayed orders."
        noun = "order" if count == 1 else "orders"
        identifiers = ", ".join(sorted(order.order_id for order in delayed_orders))
        return f"{count} delayed {noun}: {identifiers}."

