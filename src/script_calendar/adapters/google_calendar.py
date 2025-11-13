from __future__ import annotations

from typing import Optional
from datetime import datetime, timedelta

from script_calendar.core.entities.event import Event


class GoogleCalendarAdapter:
    """Adapter to insert events into Google Calendar using a service account.

    This adapter is a thin wrapper around the Google Calendar API. It keeps
    the project free of a hard dependency by raising a clear error if the
    required packages are not installed.
    """

    def __init__(self, calendar_id: str, credentials_file: Optional[str] = None):
        try:
            from google.oauth2 import service_account  # type: ignore
            from googleapiclient.discovery import build  # type: ignore
        except Exception as exc:  # pragma: no cover - optional dependency
            raise RuntimeError(
                "google-api-python-client and google-auth are required to use GoogleCalendarAdapter") from exc

        self.calendar_id = calendar_id
        self.credentials_file = credentials_file
        self._service = None

    def _get_service(self):
        if self._service is not None:
            return self._service

        from google.oauth2 import service_account  # type: ignore
        from googleapiclient.discovery import build  # type: ignore

        if not self.credentials_file:
            raise RuntimeError(
                "credentials_file must be provided to initialize GoogleCalendarAdapter")

        credentials = service_account.Credentials.from_service_account_file(
            self.credentials_file, scopes=["https://www.googleapis.com/auth/calendar"])
        self._service = build("calendar", "v3", credentials=credentials)
        return self._service

    def add(self, event: Event) -> None:
        """Insert a new event into the calendar (no duplicate check)."""
        svc = self._get_service()

        # For all-day events, Calendar API expects 'date' fields (no time)
        start_date = event.start.strftime("%Y-%m-%d")
        end_date = (event.end + timedelta(days=1)).strftime("%Y-%m-%d") if event.end else (
            event.start + timedelta(days=1)).strftime("%Y-%m-%d")

        body = {
            "summary": event.title,
            "start": {"date": start_date},
            "end": {"date": end_date},
        }

        svc.events().insert(calendarId=self.calendar_id, body=body).execute()

    def update(self, event_id: str, event: Event) -> None:
        """Update an existing event by its Google Calendar event ID."""
        svc = self._get_service()

        start_date = event.start.strftime("%Y-%m-%d")
        end_date = (event.end + timedelta(days=1)).strftime("%Y-%m-%d") if event.end else (
            event.start + timedelta(days=1)).strftime("%Y-%m-%d")

        body = {
            "summary": event.title,
            "start": {"date": start_date},
            "end": {"date": end_date},
        }

        svc.events().update(
            calendarId=self.calendar_id,
            eventId=event_id,
            body=body
        ).execute()

    def find_by_summary(self, summary: str):
        """Find events by summary (title). Returns list of matching calendar events."""
        svc = self._get_service()
        # Use iCalUID approach like the notebook (using summary as UID)
        result = svc.events().list(
            calendarId=self.calendar_id,
            iCalUID=summary,
            showDeleted=True
        ).execute()
        return result.get("items", [])

    def list(self):
        svc = self._get_service()
        return svc.events().list(calendarId=self.calendar_id).execute().get("items", [])

    def test_connection(self) -> bool:
        """Quick check to validate credentials can access the target calendar.

        Returns True on success, raises RuntimeError with the underlying error
        message on failure.
        """
        svc = self._get_service()
        try:
            # try to get calendar metadata to verify access
            svc.calendars().get(calendarId=self.calendar_id).execute()
            return True
        except Exception as exc:  # pragma: no cover - requires network
            raise RuntimeError(
                f"Google Calendar access failed: {exc}") from exc
