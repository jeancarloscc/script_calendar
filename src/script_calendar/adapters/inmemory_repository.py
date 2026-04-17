from __future__ import annotations

from typing import List, Iterable, Optional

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

    def find_by_title(self, title: str) -> Optional[Event]:
        """Find an event by its title. Returns None if not found."""
        for event in self._events:
            if event.title == title:
                return event
        return None

    def update(self, event: Event) -> None:
        """Update an existing event. Finds by event.id and replaces it."""
        for i, existing_event in enumerate(self._events):
            if existing_event.id == event.id:
                self._events[i] = event
                return
        raise ValueError(f"Event with id '{event.id}' not found")
