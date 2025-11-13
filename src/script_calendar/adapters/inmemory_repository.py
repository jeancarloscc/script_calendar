from __future__ import annotations

from typing import List, Iterable

from script_calendar.core.entities.event import Event
from script_calendar.ports.repository import EventRepository


class InMemoryEventRepository:
    """A tiny in-memory repository for development and tests.

    Not thread-safe by design; intended as an example adapter.
    """

    def __init__(self) -> None:
        self._events: List[Event] = []

    def add(self, event: Event) -> None:
        self._events.append(event)

    def list(self) -> Iterable[Event]:
        # return a copy to avoid accidental external mutation
        return list(self._events)
