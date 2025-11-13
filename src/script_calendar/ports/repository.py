from __future__ import annotations

from typing import Protocol, Iterable

from script_calendar.core.entities.event import Event


class EventRepository(Protocol):
    """Port (interface) for event storage operations.

    This is a small abstraction used by the use-case layer so the
    infrastructure/adapters can be swapped easily (in-memory, file, DB).
    """

    def add(self, event: Event) -> None:
        ...

    def list(self) -> Iterable[Event]:
        ...
