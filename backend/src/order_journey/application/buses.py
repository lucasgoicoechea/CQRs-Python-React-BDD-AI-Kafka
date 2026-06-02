"""Small in-process buses. Composition roots register concrete handlers."""

from collections.abc import Callable
from typing import Any


class HandlerNotRegistered(LookupError):
    """Raised when a composition root omitted a message handler."""


class CommandBus:
    def __init__(self, handlers: dict[type[object], Callable[[Any], object]]) -> None:
        self._handlers = handlers

    def dispatch(self, command: object) -> object:
        try:
            handler = self._handlers[type(command)]
        except KeyError as error:
            raise HandlerNotRegistered(type(command).__name__) from error
        return handler(command)


class QueryBus:
    def __init__(self, handlers: dict[type[object], Callable[[Any], object]]) -> None:
        self._handlers = handlers

    def ask(self, query: object) -> object:
        try:
            handler = self._handlers[type(query)]
        except KeyError as error:
            raise HandlerNotRegistered(type(query).__name__) from error
        return handler(query)

