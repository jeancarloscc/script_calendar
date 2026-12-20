"""Read events from a CSV file with the columns `title`, `start`, `end` and `description`.

`start`/`end` use ISO format: `YYYY-MM-DD` for all-day events or
`YYYY-MM-DDTHH:MM` for timed events. `end` and `description` are optional; extra columns are ignored.
"""
from __future__ import annotations

import csv
import uuid
from datetime import datetime, timedelta
from typing import List

from script_calendar.core.entities.event import Event


def extract_events_from_csv(path: str) -> List[Event]:
    events = []
    # utf-8-sig also accepts CSVs saved by Excel, which start with a BOM
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            start = datetime.fromisoformat(row["start"])
            if row.get("end"):
                end = datetime.fromisoformat(row["end"])
            elif start.hour or start.minute:
                # same rule as the PDF parser: timed event without end lasts 1 hour
                end = start + timedelta(hours=1)
            else:
                end = start
            events.append(Event(id=str(uuid.uuid4()),
                          title=row["title"].strip(), start=start, end=end,
                          description=(row.get("description") or "").strip()))
    return events
