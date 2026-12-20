"""CLI for script_calendar: turn a PDF into a CSV with AI (--ai), then send the CSV to Google Calendar.

Sending always reads a reviewed CSV; PDFs are only read through the AI step.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

from script_calendar.services.csv_reader import extract_events_from_csv
import json

from script_calendar.services import ai_extractor


def load_env_file(path: str = ".env") -> None:
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key=key.strip(), value=value.strip().strip("\"'"))

def _run_ai(pdf_path: str) -> int:
    csv_path = Path(pdf_path).with_suffix(".csv")
    if csv_path.exists():
        print(f"{csv_path} já existe e pode conter sua avaliação. Renomeie-o ou exclua-o e, em seguida, execute novamente. ")
        return 8

    try:
        rows = ai_extractor.extract_rows_with_ai(pdf_path, ai_extractor.load_llm_config())
    except ai_extractor.AiExtractionError as exc:
        print(exc)
        return 9

    valid, skipped = ai_extractor.split_valid_rows(rows=rows)
    ai_extractor.write_event_csv(valid, str(csv_path))
    for row in skipped:
        print(f"Ignorado (título ou data inválidos): {row['title']!r} {row['start']} -> {row['end'] or 'n/a'}")
    print(f"Gerado {csv_path} com {len(valid)} eventos. Revise-o e depois envie com:")
    print(f'  agenda "{csv_path}" --confirm')
    return 0



def main(argv: list[str] | None = None) -> int:
    load_env_file()  # .env values become the defaults below; flags still win
    parser = argparse.ArgumentParser(
        description="Gera um CSV de eventos a partir de um PDF (--ai) e envia o CSV ao Google Calendar")
    parser.add_argument(
        "pdf", nargs="?", help="PDF (with --ai) or CSV file (columns: title,start,end,description)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Don't send to external services; just print parsed events")
    parser.add_argument(
        "--credentials", default=os.environ.get("GOOGLE_CREDENTIALS"),
        help="Path to Google service account credentials JSON (default: GOOGLE_CREDENTIALS)")
    parser.add_argument(
        "--calendar-id", default=os.environ.get("GOOGLE_CALENDAR_ID"),
        help="Google Calendar ID to use when sending events (default: GOOGLE_CALENDAR_ID)")
    parser.add_argument(
        "--timezone", default=os.environ.get("TIMEZONE", "UTC"),
        help="Timezone (IANA) used for timed events, e.g. America/Belem (default: TIMEZONE or UTC)")
    parser.add_argument("--output", help="Path to write preview JSON output")
    parser.add_argument("--confirm", action="store_true",
                        help="Actually send parsed events to Google Calendar (requires credentials and calendar-id)")
    parser.add_argument("--test-connection", action="store_true",
                        help="Test Google Calendar credentials and calendar-id only (no events sent)")
    parser.add_argument("--ai", action="store_true",
                        help="Use AI to extract events from PDF (requires GEMINI_API_KEY in environment or .env file)")
    args = parser.parse_args(argv)

    if not args.pdf and (args.ai or not args.test_connection):
        parser.error("informe o arquivo: um PDF com --ai ou um CSV")

    if args.ai:
        return _run_ai(args.pdf)

    events = []
    if args.pdf:
        if not args.pdf.lower().endswith(".csv"):
            print("O envio é feito só a partir de CSV. Gere o CSV do PDF com:")
            print(f'  agenda "{args.pdf}" --ai')
            return 2
        events = extract_events_from_csv(args.pdf)
        print(f"Parsed {len(events)} events from {args.pdf} (dry-run={args.dry_run})")

    def _iso(dt):
        if dt is None:
            return None
        if not (dt.hour == 0 and dt.minute == 0 and dt.second == 0):
            return dt.isoformat()
        return dt.date().isoformat()

    def _format_dt(ev_dt):
        return _iso(ev_dt) or 'n/a'

    if not args.confirm:  # when sending, the send loop already reports each event
        for e in events:
            print(f"- {e.title}: {_format_dt(e.start)} -> {_format_dt(e.end)}")
    if args.output:
        try:
            out = [{"id": ev.id, "title": ev.title, "start": _iso(ev.start), "end": _iso(ev.end)}
                   for ev in events]
            with open(args.output, "w", encoding="utf8") as f:
                json.dump(out, f, indent=2, ensure_ascii=False)
            print(f"Wrote preview to {args.output}")
        except Exception as exc:
            print("Failed to write output:", exc)
    if args.dry_run or (not args.credentials or not args.calendar_id):
        return 0

    # If credentials and calendar id provided, attempt to send to Google Calendar
    try:
        from script_calendar.adapters.google_calendar import GoogleCalendarAdapter
    except Exception as exc:
        print(
            "Google Calendar adapter is not available; ensure dependencies are installed:")
        print("pip install google-api-python-client google-auth")
        print(exc)
        return 3

    adapter = GoogleCalendarAdapter(
        calendar_id=args.calendar_id, credentials_file=args.credentials, timezone=args.timezone)

    if args.test_connection:
        try:
            adapter.test_connection()
            print(f"Connection test to calendar {args.calendar_id}: OK")
            return 0
        except Exception as exc:
            print("Connection test failed:", exc)
            return 6

    if not args.confirm:
        print("Not sending because --confirm not provided. Re-run with --confirm to send to Google Calendar.")
        return 0

    # Send events using insert/update logic (like the notebook)
    failed = 0
    inserted = 0
    updated = 0

    for e in events:
        try:
            # Check if event already exists (by summary as iCalUID)
            found = adapter.find_by_summary(e.title)

            if found:
                # Update existing event
                adapter.update(found[0]["id"], e)
                updated += 1
                print(
                    f"{_format_dt(e.start)} - {_format_dt(e.end)} | {e.title} - updated")
            else:
                # Insert new event
                adapter.add(e)
                inserted += 1
                print(
                    f"{_format_dt(e.start)} - {_format_dt(e.end)} | {e.title} - inserted")

        except Exception as exc:
            failed += 1
            print(f"Failed to process event '{e.title}' ({e.start}): {exc}")

    if failed:
        print(
            f"Finished with {failed} failures. Check credentials, calendar id and API quotas.")
        return 7

    print(
        f"\nSummary: {inserted} inserted, {updated} updated, {failed} failed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
