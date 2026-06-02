"""Domain-specific failures."""


class InvalidOrderTransition(ValueError):
    """Raised when a requested order status change violates an invariant."""

