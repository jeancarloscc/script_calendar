#!/usr/bin/env python3
"""Preview extracted events as a pandas DataFrame (title, start, end).

Usage:
    poetry run python tools/preview_dataframe.py <pdf> [--profile PROFILE.json] [--csv OUT.csv]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from script_calendar.services.pdf_parser import (  # noqa: E402
    auto_map_from_rows,
    extract_events,
    extract_table_rows_from_pdf,
)


def build_dataframe(pdf_path: str, profile_path: str | None) -> pd.DataFrame:
    profile = None
    if profile_path:
        with open(profile_path, "r", encoding="utf8") as f:
            profile = json.load(f)

    text_x_tolerance = (profile or {}).get(
        "options", {}).get("pdf_text_x_tolerance")
    rows = extract_table_rows_from_pdf(
        pdf_path, text_x_tolerance=text_x_tolerance)

    if not profile:
        auto = auto_map_from_rows(rows)
        if auto:
            profile = {"mappings": auto, "date_parsing": {}, "options": {}}

    events = extract_events(rows, profile=profile)

    return pd.DataFrame(
        [
            {
                "title": e.title,
                "start": e.start.date(),
                "end": e.end.date() if e.end else None,
                "days": (e.end.date() - e.start.date()).days + 1 if e.end else 1,
            }
            for e in events
        ]
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Preview extracted PDF events as a DataFrame")
    parser.add_argument("pdf", help="Path to PDF file")
    parser.add_argument("--profile", help="Path to JSON profile")
    parser.add_argument("--csv", help="Optional path to also save as CSV")
    args = parser.parse_args(argv)

    df = build_dataframe(args.pdf, args.profile)

    print(df.to_string(index=False, max_colwidth=45))
    print(f"\n{len(df)} eventos")

    if args.csv:
        df.to_csv(args.csv, index=False)
        print(f"Salvo em {args.csv}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
