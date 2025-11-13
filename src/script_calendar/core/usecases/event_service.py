from __future__ import annotations

from typing import List

from script_calendar.core.entities.event import Event
from script_calendar.ports.repository import EventRepository


class EventService:
    """Use-case layer: business logic for managing events.

    This class depends on the abstract EventRepository port rather than a
    concrete implementation.
    """

    def __init__(self, repository: EventRepository):
        self._repo = repository

    def add_event(self, event: Event) -> None:
        # simple validation example
        if not event.id or not event.title:
            raise ValueError("Event id and title are required")
        self._repo.add(event)

    def list_events(self) -> List[Event]:
        return list(self._repo.list())
