from __future__ import annotations

from script_calendar.services.pdf_parser import extract_events
from datetime import datetime


def make_row(title: str, date: str):
    return [title, date]


def test_extract_events_with_profile_single_date():
    rows = [make_row("Aula 1", "01/03/2025"), make_row("Aula 2", "05/03/2025")]
    profile = {"mappings": {"title": 0, "date": 1},
               "date_parsing": {}, "options": {}}
    events = extract_events(rows, profile=profile)
    assert len(events) == 2
    assert events[0].title == "Aula 1"
    assert events[0].start == datetime.strptime("01/03/2025", "%d/%m/%Y")


def test_extract_events_with_profile_interval():
    rows = [make_row("Prova", "10/04/2025 a 12/04/2025")]
    profile = {
        "mappings": {"title": 0, "date": 1},
        "date_parsing": {"interval_patterns": ["(?P<start>\\d{1,2}/\\d{1,2}/\\d{4})\\s*(?:a|e|até|-)\\s*(?P<end>\\d{1,2}/\\d{1,2}/\\d{4})"]},
        "options": {}
    }
    events = extract_events(rows, profile=profile)
    assert len(events) == 1
    assert events[0].title == "Prova"
    assert events[0].start == datetime.strptime("10/04/2025", "%d/%m/%Y")
    assert events[0].end == datetime.strptime("12/04/2025", "%d/%m/%Y")


def test_auto_map_from_rows():
    rows = [
        ["ATIVIDADES", "PERÍODO"],
        ["Aula 1", "01/03/2025"],
        ["Aula 2", "05/03/2025"]
    ]
    from script_calendar.services.pdf_parser import auto_map_from_rows

    mapping = auto_map_from_rows(rows)
    assert mapping is not None
    assert "title" in mapping and "date" in mapping
    assert mapping["title"] == 0
    assert mapping["date"] == 1
