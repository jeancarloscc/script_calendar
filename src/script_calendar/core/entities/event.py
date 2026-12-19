from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class Event:
    """Represents a calendar event.

    Fields are intentionally small and explicit to keep the domain model tiny
    and easy to reason about for this example project.
    """

    id: str
    title: str
    start: datetime
    end: Optional[datetime] = None
    description: str = ""

    def duration_minutes(self) -> Optional[int]:
        if self.end is None:
            return None
        delta = self.end - self.start
        return int(delta.total_seconds() // 60)
