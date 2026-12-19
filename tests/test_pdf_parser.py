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


def test_auto_map_prefers_real_dates_over_keywords_in_titles():
    # UFRA layout: titles contain "Período" and start/end are side by side
    rows = [
        ["ANEXO I – CRONOGRAMA PREVISTO", None, None],
        ["ETAPA", "INÍCIO", "TÉRMINO"],
        ["Publicação do Edital (DOU)", "19/11/2026", None],
        ["Período de impugnação de itens do Edital", "19/11/2026", "20/11/2026"],
        ["Período de Inscrição", "09/12/2026", "23/12/2026"],
    ]
    from script_calendar.services.pdf_parser import auto_map_from_rows

    mapping = auto_map_from_rows(rows)
    assert mapping == {"title": 0, "date": 1, "date_end": 2}
    events = extract_events(rows, profile={"mappings": mapping, "date_parsing": {}, "options": {}})
    assert [(e.title, e.start.date().isoformat(), e.end.date().isoformat()) for e in events] == [
        ("Publicação do Edital (DOU)", "2026-11-19", "2026-11-19"),
        ("Período de impugnação de itens do Edital", "2026-11-19", "2026-11-20"),
        ("Período de Inscrição", "2026-12-09", "2026-12-23"),
    ]


def test_extract_events_with_time_single():
    rows = [make_row("Reunião", "01/03/2025 08:30")]
    profile = {"mappings": {"title": 0, "date": 1},
               "date_parsing": {}, "options": {}}
    events = extract_events(rows, profile=profile)
    assert len(events) == 1
    assert events[0].start == datetime(2025, 3, 1, 8, 30)
    # default duration 1 hour
    assert events[0].end == datetime(2025, 3, 1, 9, 30)


def test_extract_events_with_time_range():
    rows = [make_row("Aula", "10/04/2025 08:30-10:00")]
    profile = {"mappings": {"title": 0, "date": 1},
               "date_parsing": {"interval_patterns": ["(?P<start>\\d{1,2}/\\d{1,2}/\\d{4})\\s*(?:a|e|até|-)\\s*(?P<end>\\d{1,2}/\\d{1,2}/\\d{4})"]}, "options": {}}
    events = extract_events(rows, profile=profile)
    assert len(events) == 1
    assert events[0].start == datetime(2025, 4, 10, 8, 30)
    assert events[0].end == datetime(2025, 4, 10, 10, 0)


def test_extract_events_with_h_format():
    rows = [make_row("Sessão", "05/05/2025 8h30")]
    profile = {"mappings": {"title": 0, "date": 1},
               "date_parsing": {}, "options": {}}
    events = extract_events(rows, profile=profile)
    assert len(events) == 1
    assert events[0].start == datetime(2025, 5, 5, 8, 30)
    assert events[0].end == datetime(2025, 5, 5, 9, 30)


def test_extract_events_with_hour_only_single():
    rows = [make_row("Palestra", "12/06/2025 15h")]
    profile = {"mappings": {"title": 0, "date": 1},
               "date_parsing": {}, "options": {}}
    events = extract_events(rows, profile=profile)
    assert len(events) == 1
    assert events[0].start == datetime(2025, 6, 12, 15, 0)
    assert events[0].end == datetime(2025, 6, 12, 16, 0)


def test_extract_events_with_hour_only_range():
    rows = [make_row("Oficina", "20/07/2025 8h-10h")]
    profile = {"mappings": {"title": 0, "date": 1},
               "date_parsing": {}, "options": {}}
    events = extract_events(rows, profile=profile)
    assert len(events) == 1
    assert events[0].start == datetime(2025, 7, 20, 8, 0)
    assert events[0].end == datetime(2025, 7, 20, 10, 0)
