import os

import pytest

from script_calendar.cli.__main__ import load_env_file, main
from script_calendar.services import ai_extractor
from script_calendar.services.ai_extractor import AiExtractionError


class FakeAi:
    def __init__(self):
        self.rows = []
        self.error = None
        self.calls = 0


@pytest.fixture
def fake_ai(monkeypatch, tmp_path):
    fake = FakeAi()

    def extract(pdf_path, config):
        fake.calls += 1
        if fake.error:
            raise fake.error
        return fake.rows

    monkeypatch.setattr(ai_extractor, "extract_rows_with_ai", extract)
    monkeypatch.setattr(ai_extractor, "load_llm_config", lambda path="configs/llm.yaml": {})
    monkeypatch.chdir(tmp_path)  # keeps the real .env out of the test
    return fake


def make_pdf(tmp_path, name="c.pdf"):
    pdf = tmp_path / name
    pdf.write_bytes(b"%PDF")
    return pdf


def test_ai_writes_csv_next_to_pdf_with_spaces(tmp_path, fake_ai, capsys):
    pdf = make_pdf(tmp_path, "cronograma ufopa.pdf")
    fake_ai.rows = [{"title": "A", "start": "2026-01-12", "end": "", "description": "Pelo site"}]
    assert main([str(pdf), "--ai"]) == 0
    csv_path = tmp_path / "cronograma ufopa.csv"
    assert "Pelo site" in csv_path.read_text(encoding="utf-8")
    assert f'"{csv_path}"' in capsys.readouterr().out


def test_ai_aborts_before_api_when_csv_exists(tmp_path, fake_ai):
    pdf = make_pdf(tmp_path)
    (tmp_path / "c.csv").write_text("revisado", encoding="utf-8")
    assert main([str(pdf), "--ai"]) == 8
    assert fake_ai.calls == 0
    assert (tmp_path / "c.csv").read_text(encoding="utf-8") == "revisado"


def test_ai_error_returns_9_and_writes_nothing(tmp_path, fake_ai):
    pdf = make_pdf(tmp_path)
    fake_ai.error = AiExtractionError("GEMINI_API_KEY not set")
    assert main([str(pdf), "--ai"]) == 9
    assert not (tmp_path / "c.csv").exists()


def test_ai_lists_skipped_rows(tmp_path, fake_ai, capsys):
    pdf = make_pdf(tmp_path)
    fake_ai.rows = [{"title": "Ok", "start": "2026-01-12", "end": "", "description": ""},
                    {"title": "Ruim", "start": "2026-02-30", "end": "", "description": ""}]
    assert main([str(pdf), "--ai"]) == 0
    assert "Ruim" in capsys.readouterr().out
    assert "Ruim" not in (tmp_path / "c.csv").read_text(encoding="utf-8")


def test_load_env_file_reads_quotes_comments_and_keeps_existing(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text('# chave\nGEMINI_API_KEY="abc"\nOTHER=1\n\n')
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("OTHER", "do-ambiente")
    load_env_file(str(env))
    assert os.environ["GEMINI_API_KEY"] == "abc"
    assert os.environ["OTHER"] == "do-ambiente"
    monkeypatch.delenv("GEMINI_API_KEY")  # load_env_file sets it outside monkeypatch


def test_google_settings_come_from_env_file_and_flags_win(tmp_path, monkeypatch):
    for key in ("GOOGLE_CREDENTIALS", "GOOGLE_CALENDAR_ID", "TIMEZONE"):
        monkeypatch.setenv(key, "")
        monkeypatch.delenv(key)  # restores "unset" at teardown, since load_env_file writes os.environ
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text(
        "GOOGLE_CREDENTIALS=cred.json\nGOOGLE_CALENDAR_ID=primary\nTIMEZONE=America/Belem\n")
    (tmp_path / "c.csv").write_text("title,start,end\nA,2026-01-12,\n", encoding="utf-8")
    used = {}

    class FakeAdapter:
        def __init__(self, **kwargs):
            used.update(kwargs)

        def test_connection(self):
            pass

    monkeypatch.setattr("script_calendar.adapters.google_calendar.GoogleCalendarAdapter", FakeAdapter)
    assert main(["c.csv", "--test-connection", "--timezone", "UTC"]) == 0
    assert used == {"calendar_id": "primary", "credentials_file": "cred.json", "timezone": "UTC"}


def test_confirm_hides_preview_list(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "c.csv").write_text("title,start,end\nEvento A,2026-01-12,\n", encoding="utf-8")
    assert main(["c.csv", "--confirm"]) == 0  # no credentials: lists nothing, sends nothing
    assert "- Evento A" not in capsys.readouterr().out
    assert main(["c.csv"]) == 0
    assert "- Evento A" in capsys.readouterr().out


def test_load_env_file_missing_is_noop(tmp_path):
    load_env_file(str(tmp_path / "nao-existe"))


def test_ai_never_sends_even_with_confirm(tmp_path, fake_ai, monkeypatch):
    pdf = make_pdf(tmp_path)
    fake_ai.rows = [{"title": "A", "start": "2026-01-12", "end": "", "description": ""}]
    monkeypatch.setattr("script_calendar.adapters.google_calendar.GoogleCalendarAdapter",
                        lambda *a, **k: pytest.fail("must not send"))
    assert main([str(pdf), "--ai", "--confirm", "--credentials", "x.json", "--calendar-id", "id"]) == 0


def test_pdf_without_ai_is_refused_and_never_sends(tmp_path, monkeypatch, capsys):
    pdf = make_pdf(tmp_path)
    monkeypatch.setattr("script_calendar.adapters.google_calendar.GoogleCalendarAdapter",
                        lambda *a, **k: pytest.fail("must not send"))
    assert main([str(pdf), "--confirm", "--credentials", "x.json", "--calendar-id", "id"]) == 2
    assert f'agenda "{pdf}" --ai' in capsys.readouterr().out


def test_test_connection_needs_no_file(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    used = []

    class FakeAdapter:
        def __init__(self, **kwargs):
            used.append(kwargs)

        def test_connection(self):
            pass

    monkeypatch.setattr("script_calendar.adapters.google_calendar.GoogleCalendarAdapter", FakeAdapter)
    assert main(["--test-connection", "--credentials", "x.json", "--calendar-id", "id"]) == 0
    assert used


@pytest.mark.parametrize("argv", [[], ["--ai"]])
def test_missing_file_is_an_error(argv, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit):
        main(argv)
