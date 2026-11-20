# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

Script Calendar extracts events from PDF schedule tables (cronogramas) and syncs them to Google Calendar, inserting new events and updating existing ones. It supports auto-detection of title/date columns via fuzzy matching, plus JSON "profiles" for PDFs whose layout doesn't auto-detect well.

## Commands

```bash
# Install dependencies
poetry install

# Run tests
poetry run pytest -v
poetry run pytest --cov=src/script_calendar --cov-report=html   # with coverage
poetry run python tools/run_tests_simple.py                     # no-pytest fallback runner

# Run a single test
poetry run pytest tests/test_pdf_parser.py::test_extract_events_with_time_range -v

# Dry-run parsing (no Google Calendar contact), auto-detect columns
poetry run python -m script_calendar cronograma.pdf --dry-run

# Dry-run with an explicit profile (use when auto-detect picks wrong columns)
poetry run python -m script_calendar cronograma.pdf --profile configs/profiles/ufopa.json --dry-run

# Interactively map columns and save a new profile
poetry run python -m script_calendar cronograma.pdf --interactive-map --save-profile configs/profiles/novo.json

# Test Google Calendar credentials without sending events
poetry run python -m script_calendar cronograma.pdf --credentials creds.json --calendar-id "primary" --test-connection

# Actually sync events (insert/update)
poetry run python -m script_calendar cronograma.pdf --credentials creds.json --calendar-id "primary" --confirm

# Alternate entrypoint with hardcoded defaults (mirrors the original notebook workflow)
poetry run python run_app.py --pdf cronograma.pdf --calendar-id SEU_CALENDAR_ID
```

There is no lint command configured in this repo (no ruff/flake8/black config present).

## Architecture

Clean Architecture layout under `src/script_calendar/`, dependencies point inward (adapters/services -> ports -> core):

- `core/entities/event.py` — the `Event` dataclass (frozen), the only domain model. `id`, `title`, `start`, optional `end`.
- `core/usecases/event_service.py` — `EventService`: thin business logic (add/list/find/update) over an `EventRepository` port. Depends only on the port, never on a concrete adapter.
- `ports/repository.py` — `EventRepository` Protocol that adapters implement: `add`, `list`, `find_by_title`, `update`.
- `adapters/` — concrete implementations of ports:
  - `inmemory_repository.py` — in-memory repo for tests/dev.
  - `google_calendar.py` — `GoogleCalendarAdapter`, a thin wrapper over `google-api-python-client`. Its `add`/`update`/`find_by_summary`/`test_connection` methods are NOT part of the `EventRepository` Protocol shape (different signatures — `update` here takes `event_id` explicitly, and there's no direct DI into `EventService`); callers (`run_app.py`, `cli/__main__.py`) call this adapter directly rather than through `EventService`. Lazily imports `google.oauth2`/`googleapiclient` so the package doesn't hard-require them.
  - Google Calendar dedup uses `iCalUID` set to the event title, with a text-search (`q=`) fallback for events created before this convention existed.
  - All-day vs timed events: if `event.start` has a non-midnight time component, the adapter sends `dateTime`+`timeZone`; otherwise it sends all-day `date` fields (with Google's exclusive end-date-plus-one-day convention).
- `services/pdf_parser.py` — the core parsing logic, independent of Google/repository concerns:
  - `extract_table_rows_from_pdf` / `extract_events_from_pdf` — pdfplumber-based table extraction (lazy import, raises `RuntimeError` if pdfplumber missing).
  - `extract_events(rows, profile=None)` — the main row→`Event` converter. Without a profile it assumes title in column 0, date in column 1. A profile can override column `mappings`, add regex `date_parsing.interval_patterns`/`single_date_pattern`, and set `options.skip_rows_keywords` / `options.fallback_month_from_end`.
  - Date parsing precedence per row: profile interval regex match → `" a "`/`" e "` delimiter split (legacy behavior, with month/year fallback from the end date) → single-date regex. Time-of-day (`HH:MM`, `HHhMM`, `HHh`, and ranges) is separately extracted from the raw date string and merged into the parsed date; a same-day event with a start time but no end time defaults to a 1-hour duration.
  - `auto_map_from_rows` — fuzzy-matches column headers/content against title/date keyword lists (difflib + regex date-pattern detection) to guess `mappings` when no profile is given. Used by both `run_app.py` and the CLI when `--profile`/`--interactive-map` aren't passed.
- `cli/__main__.py` (invoked via `python -m script_calendar`) — full-featured CLI: profile loading, interactive column mapping + profile saving, auto-detection fallback, JSON preview output, dry-run, and the actual Google Calendar send loop (find-by-summary → update if found, else insert).
- `run_app.py` — a simpler, hardcoded-defaults script mirroring the original `notebooks/script_calender.ipynb` notebook workflow (default input `cronogramas/cronograma_maranhao.csv`, default credentials `secrets/credencial.json`, default timezone `America/Belem`). Prefer the CLI (`python -m script_calendar`) for anything needing flexibility; `run_app.py` exists for the author's specific recurring workflow.

### Profiles

JSON files under `configs/profiles/` (e.g. `ufopa.json`) describe how to parse a specific institution's PDF table format: column `mappings` (`title`/`date` indices), optional `date_parsing` regexes for intervals, and `options` for skipping header/keyword rows and month/year fallback behavior. Create a new profile per PDF source whose columns don't auto-detect correctly, via `--interactive-map --save-profile`.

### Local data layout

Input PDFs/CSVs go in `cronogramas/` and the service-account key in `secrets/`; both are gitignored, as are stray `*.json` files at the repo root.

### Credentials

Google Calendar access requires a service-account JSON file (never commit this — it's excluded via `.gitignore`) and that calendar shared with the service account email. `GoogleCalendarAdapter` needs both `credentials_file` and `calendar_id` to function; without them the CLI/`run_app.py` only run in parse/dry-run mode.
