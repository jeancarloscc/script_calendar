from __future__ import annotations

from datetime import datetime
import uuid

from script_calendar.adapters.inmemory_repository import InMemoryEventRepository
from script_calendar.core.entities.event import Event
from script_calendar.core.usecases.event_service import EventService


def test_add_and_list_event():
    repo = InMemoryEventRepository()
    svc = EventService(repo)

    now = datetime.utcnow()
    evt = Event(id=str(uuid.uuid4()), title="Test", start=now)
    svc.add_event(evt)

    items = svc.list_events()
    assert len(items) == 1
    assert items[0].id == evt.id
    assert items[0].title == "Test"


def test_validation_missing_fields():
    repo = InMemoryEventRepository()
    svc = EventService(repo)

    now = datetime.utcnow()
    # missing id
    try:
        evt = Event(id="", title="x", start=now)
        svc.add_event(evt)
        assert False, "Expected ValueError for missing id"
    except ValueError:
        pass
