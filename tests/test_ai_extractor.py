from datetime import datetime
from types import SimpleNamespace

import pytest

from script_calendar.adapters.google_calendar import GoogleCalendarAdapter
from script_calendar.core.entities.event import Event
from script_calendar.services import ai_extractor
from script_calendar.services.ai_extractor import (
    AiExtractionError,
    extract_rows_with_ai,
    load_llm_config,
    split_valid_rows,
    write_event_csv,
)
from script_calendar.services.csv_reader import extract_events_from_csv

CONFIG = {"model": "m", "temperature": 0.1, "thinking_level": "low", "prompt": "p"}


class FakeGemini:
    def __init__(self):
        self.text = "[]"
        self.error = None
        self.models = self  # client.models.generate_content(...)

    def generate_content(self, **kwargs):
        if self.error:
            raise self.error
        return SimpleNamespace(text=self.text)


@pytest.fixture
def fake_gemini(monkeypatch):
    fake = FakeGemini()
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(ai_extractor.genai, "Client", lambda **kwargs: fake)
    return fake


def make_pdf(tmp_path):
    pdf = tmp_path / "c.pdf"
    pdf.write_bytes(b"%PDF-1.4 fake")
    return pdf


def test_load_llm_config_reads_yaml_and_prompt_md(tmp_path):
    (tmp_path / "prompt").mkdir()
    (tmp_path / "prompt" / "cronograma.md").write_text("Leia o cronograma.", encoding="utf-8")
    config = tmp_path / "llm.yaml"
    config.write_text(f'model: m\ntemperature: 0.1\nthinking_level: low\nprompt_file: "{(tmp_path / "prompt" / "cronograma.md").as_posix()}"\n')
    assert load_llm_config(str(config)) == {"model": "m", "temperature": 0.1, "thinking_level": "low", "prompt": "Leia o cronograma."}


@pytest.mark.parametrize("content", ["model: m\n", "model: [aberto", "apenas um texto"])
def test_load_llm_config_rejects_incomplete_or_invalid(tmp_path, content):
    config = tmp_path / "llm.yaml"
    config.write_text(content)
    with pytest.raises(AiExtractionError, match="llm.yaml"):
        load_llm_config(str(config))


def test_load_llm_config_missing_file(tmp_path):
    with pytest.raises(AiExtractionError):
        load_llm_config(str(tmp_path / "nao-existe.yaml"))


def test_extract_rows_requires_api_key(monkeypatch, tmp_path):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(AiExtractionError, match="GEMINI_API_KEY"):
        extract_rows_with_ai(str(make_pdf(tmp_path)), CONFIG)


def test_extract_rows_parses_model_json(fake_gemini, tmp_path):
    fake_gemini.text = ('[{"title": "Prova", "start": "2026-02-15T08:30", "end": null, "description": " No campus "},'
                        ' {"title": "Resultado", "start": "2026-03-01", "end": null, "description": null}]')
    assert extract_rows_with_ai(str(make_pdf(tmp_path)), CONFIG) == [
        {"title": "Prova", "start": "2026-02-15T08:30", "end": "", "description": "No campus"},
        {"title": "Resultado", "start": "2026-03-01", "end": "", "description": ""}]


@pytest.mark.parametrize("text", ["", "[]", "não é json", '{"title": "x"}'])
def test_extract_rows_rejects_bad_responses(fake_gemini, tmp_path, text):
    fake_gemini.text = text
    with pytest.raises(AiExtractionError):
        extract_rows_with_ai(str(make_pdf(tmp_path)), CONFIG)


def test_extract_rows_wraps_api_errors(fake_gemini, tmp_path):
    fake_gemini.error = RuntimeError("429 quota")
    with pytest.raises(AiExtractionError):
        extract_rows_with_ai(str(make_pdf(tmp_path)), CONFIG)


def test_split_valid_rows():
    ok = {"title": "A", "start": "2026-01-12", "end": "2026-01-20"}
    bad = [{"title": "", "start": "2026-01-12", "end": ""},
           {"title": "B", "start": "2026-02-30", "end": ""},
           {"title": "C", "start": "2026-01-12", "end": "2026-01-10"}]
    assert split_valid_rows([ok, *bad]) == ([ok], bad)


def test_write_event_csv_roundtrips_through_csv_reader(tmp_path):
    path = tmp_path / "c.csv"
    write_event_csv([{"title": 'Prova, "objetiva"', "start": "2026-02-15T08:30", "end": "",
                      "description": "Levar caneta, documento"}], str(path))
    events = extract_events_from_csv(str(path))
    assert events[0].title == 'Prova, "objetiva"'
    assert events[0].start == datetime(2026, 2, 15, 8, 30)
    assert events[0].description == "Levar caneta, documento"


def test_csv_without_description_column_still_reads(tmp_path):
    path = tmp_path / "antigo.csv"
    path.write_text("title,start,end\nA,2026-01-12,\n", encoding="utf-8")
    assert extract_events_from_csv(str(path))[0].description == ""


@pytest.mark.parametrize("start", [datetime(2026, 1, 12), datetime(2026, 1, 12, 8, 30)])
def test_google_body_sends_description(start):
    adapter = GoogleCalendarAdapter.__new__(GoogleCalendarAdapter)  # skips OAuth
    adapter.timezone = "America/Sao_Paulo"
    body = adapter._build_body(Event(id="1", title="A", start=start, description="No campus"))
    assert body["description"] == "No campus"


def test_write_event_csv_never_overwrites(tmp_path):
    path = tmp_path / "c.csv"
    path.write_text("revisado à mão")
    with pytest.raises(FileExistsError):
        write_event_csv([], str(path))
    assert path.read_text() == "revisado à mão"
