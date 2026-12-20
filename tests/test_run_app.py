import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))  # run_app.py lives at the repo root, outside the package
import run_app

ENV_KEYS = ("GOOGLE_CREDENTIALS", "GOOGLE_CALENDAR_ID", "TIMEZONE")


class FakeAdapter:
    instances = []

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.added = []
        FakeAdapter.instances.append(self)

    def test_connection(self):
        return True

    def find_by_summary(self, summary):
        return []

    def add(self, event):
        self.added.append(event)


@pytest.fixture
def workdir(tmp_path, monkeypatch):
    for key in ENV_KEYS:
        monkeypatch.setenv(key, "")
        monkeypatch.delenv(key)  # restores "unset" at teardown, since load_env_file writes os.environ
    monkeypatch.chdir(tmp_path)
    (tmp_path / "c.csv").write_text("title,start,end,description\nProva,2026-01-12,,No campus\n", encoding="utf-8")
    (tmp_path / "cred.json").write_text("{}")
    FakeAdapter.instances = []
    monkeypatch.setattr("script_calendar.adapters.google_calendar.GoogleCalendarAdapter", FakeAdapter)
    return tmp_path


def run(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["run_app.py", "--pdf", "c.csv", *args])
    return run_app.main()


def test_uses_env_file_defaults(workdir, monkeypatch):
    (workdir / ".env").write_text("GOOGLE_CREDENTIALS=cred.json\nGOOGLE_CALENDAR_ID=cal-env\nTIMEZONE=America/Manaus\n")
    assert run(monkeypatch) == 0
    [adapter] = FakeAdapter.instances
    assert adapter.kwargs == {"calendar_id": "cal-env", "credentials_file": "cred.json", "timezone": "America/Manaus"}
    assert [e.description for e in adapter.added] == ["No campus"]


def test_flags_win_over_env_file(workdir, monkeypatch):
    (workdir / ".env").write_text("GOOGLE_CREDENTIALS=outra.json\nGOOGLE_CALENDAR_ID=cal-env\nTIMEZONE=America/Manaus\n")
    assert run(monkeypatch, "--credentials", "cred.json", "--calendar-id", "cal-flag", "--timezone", "UTC") == 0
    assert FakeAdapter.instances[0].kwargs == {"calendar_id": "cal-flag", "credentials_file": "cred.json", "timezone": "UTC"}


def test_timezone_defaults_to_belem(workdir, monkeypatch):
    (workdir / ".env").write_text("GOOGLE_CREDENTIALS=cred.json\nGOOGLE_CALENDAR_ID=cal-env\n")
    assert run(monkeypatch) == 0
    assert FakeAdapter.instances[0].kwargs["timezone"] == "America/Belem"


@pytest.mark.parametrize("env", ["GOOGLE_CALENDAR_ID=cal-env\n", "GOOGLE_CREDENTIALS=cred.json\n", ""])
def test_missing_credentials_or_calendar_stops_before_sending(workdir, monkeypatch, capsys, env):
    (workdir / ".env").write_text(env)
    assert run(monkeypatch) == 1
    assert "defina GOOGLE_CREDENTIALS e GOOGLE_CALENDAR_ID" in capsys.readouterr().out
    assert FakeAdapter.instances == []


def test_pdf_is_refused_before_sending(workdir, monkeypatch, capsys):
    (workdir / ".env").write_text("GOOGLE_CREDENTIALS=cred.json\nGOOGLE_CALENDAR_ID=cal-env\n")
    (workdir / "c.pdf").write_bytes(b"%PDF")
    monkeypatch.setattr(sys, "argv", ["run_app.py", "--pdf", "c.pdf"])
    assert run_app.main() == 1
    assert 'agenda "c.pdf" --ai' in capsys.readouterr().out
    assert FakeAdapter.instances == []
