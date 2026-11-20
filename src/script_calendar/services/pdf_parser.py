"""PDF parsing service for extracting calendar events from table data.

This module provides functions to parse PDF tables containing event information
(titles and dates) and convert them into Event objects. Supports various date
formats including intervals and single dates, with automatic column detection.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Iterable, List, Dict, Optional, Any
import uuid
import re

from script_calendar.core.entities.event import Event


def _detect_delimiter(date_string: Optional[str]) -> Optional[str]:
    """Detect date interval delimiter in a string.

    Args:
        date_string: String that may contain date interval (e.g., "10/11 a 12/11")

    Returns:
        The delimiter found (" a " or " e "), or None if not an interval

    Example:
        >>> _detect_delimiter("10/11/2025 a 12/11/2025")
        " a "
    """
    if date_string is None:
        return None
    if " a " in date_string:
        return " a "
    if " e " in date_string:
        return " e "
    return None


def _normalize_date(date_str: str, fallback_month_year: Optional[str] = None) -> str:
    """Complete a partial date using month/year from fallback.

    If date_str is missing month/year (e.g., "10"), completes it using
    the month and year from fallback_month_year.

    Args:
        date_str: Date string that may be partial (e.g., "10" or "10/11/2025")
        fallback_month_year: Complete date to extract month/year from (e.g., "12/11/2025")

    Returns:
        Complete date string in DD/MM/YYYY format

    Example:
        >>> _normalize_date("10", "12/11/2025")
        "10/11/2025"
    """
    if "/" in date_str and len(date_str.split("/")) == 3:
        return date_str
    if fallback_month_year and "/" in fallback_month_year:
        # append month/year
        return f"{date_str}/{fallback_month_year}"
    return date_str


def _to_datetime(date_str: str) -> datetime:
    """Parse a date string in DD/MM/YYYY format.

    Args:
        date_str: Date string to parse

    Returns:
        datetime object

    Raises:
        ValueError: If string doesn't match DD/MM/YYYY format
    """
    return datetime.strptime(date_str.strip(), "%d/%m/%Y")


def _extract_time_range(raw: str) -> (Optional[str], Optional[str]):
    """Extract a time or time-range from a raw string.

    Returns tuple (start_time_str, end_time_str) where each is normalized to 'HH:MM'.
    Supports:
      - hour:minute forms: '08:30', '8:30', '08h30'
      - hour-only forms: '15h', '8h' (normalized to '15:00', '08:00')
      - ranges: '08:30-10:00', '8h-10h', '08h30 - 10h'
    """
    if not raw:
        return None, None

    def _norm_token(s: str) -> str:
        s = s.strip().lower().replace('h', ':')
        if ':' not in s:
            # hour only
            return f"{int(s):02d}:00"
        hh, mm = s.split(':', 1)
        mm = mm or '00'
        return f"{int(hh):02d}:{int(mm):02d}"

    # try range first; ensure we don't accidentally match the day part of a date
    range_rx = re.compile(
        r"(?:^|\s)(?P<t1>\d{1,2}(?:[:h]\d{2}|h)?)(?!/)\s*(?:-|–|—|a|até|to)\s*(?P<t2>\d{1,2}(?:[:h]\d{2}|h)?)(?:\s|$)", re.IGNORECASE)
    m = range_rx.search(raw)
    if m:
        t1 = _norm_token(m.group('t1'))
        t2 = _norm_token(m.group('t2'))
        return t1, t2

    # single time: require boundary and avoid matching date day (e.g., '01/03/2025')
    single_rx = re.compile(
        r"(?:^|\s)(?P<t>\d{1,2}(?:[:h]\d{2}|h)?)(?!/)(?:\s|$|[,;])", re.IGNORECASE)
    m2 = single_rx.search(raw)
    if m2:
        t = _norm_token(m2.group('t'))
        return t, None

    return None, None


def extract_events_from_table_rows(rows: Iterable[List[Optional[str]]]) -> List[Event]:
    """Backward-compatible wrapper: extract events without a profile.

    Keeps previous behavior when no profile is used.
    """
    return extract_events(rows, profile=None)


def extract_events(rows: Iterable[List[Optional[str]]], profile: Optional[Dict[str, Any]] = None) -> List[Event]:
    """Extract Event objects from table rows using an optional profile.

    Profile format (partial):
      {
        "mappings": {"title": 0, "date": 1},
        "date_parsing": {"interval_patterns": [...], "single_date_pattern": "..."},
        "options": { ... }
      }
    """

    events: List[Event] = []

    # defaults
    skip_keywords = set()
    fallback_month_from_end = True
    interval_patterns: List[str] = []
    single_date_pattern = r"\d{1,2}/\d{1,2}/\d{4}"
    mappings: Dict[str, int] = {}

    if profile:
        mappings = profile.get("mappings", {})
        dp = profile.get("date_parsing", {})
        interval_patterns = dp.get("interval_patterns", [])
        single_date_pattern = dp.get(
            "single_date_pattern", single_date_pattern)
        opts = profile.get("options", {})
        skip_keywords = set(opts.get("skip_rows_keywords", []))
        fallback_month_from_end = bool(
            opts.get("fallback_month_from_end", True))

    import re
    from typing import Any as _Any

    interval_regexes = [re.compile(p) for p in interval_patterns]
    single_regex = re.compile(single_date_pattern)

    for row in rows:
        if not row:
            continue

        first_cell = (row[0] or "").strip()
        if not first_cell:
            continue
        if any(k.upper() in first_cell.upper() for k in skip_keywords):
            continue

        # determine title and raw_date using profile mapping if present
        raw_date_end = None
        if mappings and "title" in mappings and "date" in mappings:
            try:
                title = (row[mappings["title"]] or "").strip()
            except Exception:
                continue
            try:
                raw_date = row[mappings["date"]]
            except Exception:
                raw_date = None
            if "date_end" in mappings:
                try:
                    raw_date_end = row[mappings["date_end"]]
                except Exception:
                    raw_date_end = None
        else:
            # fallback: assume title at col 0, date at col 1
            title = (row[0] or "").strip()
            raw_date = row[1] if len(row) > 1 else None

        if not raw_date:
            continue

        # collapse embedded newlines from multi-line table cells
        title = " ".join(title.split())
        raw_date = raw_date.strip()
        raw_date_end = raw_date_end.strip() if raw_date_end else None

        start_s = None
        end_s = None
        matched = False

        # A separate end-date column (e.g. start/end in different table
        # columns rather than a single "start a end" string) takes priority.
        if raw_date_end:
            m_start = single_regex.search(raw_date)
            m_end = single_regex.search(raw_date_end)
            if m_start:
                start_s = m_start.group(0)
                end_s = m_end.group(0) if m_end else start_s
                matched = True

        # Try interval regexes next
        if not matched:
            for rx in interval_regexes:
                m = rx.search(raw_date)
                if m:
                    start_s = m.groupdict().get("start")
                    end_s = m.groupdict().get("end")
                    matched = True
                    break

        if not matched:
            # try delimiter detection (old behavior)
            delimiter = _detect_delimiter(raw_date)
            if delimiter:
                left, right = raw_date.split(delimiter, 1)
                parts = right.strip().split("/")
                fallback = None
                if len(parts) >= 2 and fallback_month_from_end:
                    if len(parts) == 3:
                        fallback = f"{parts[1]}/{parts[2]}"
                start_s = _normalize_date(left.strip(), fallback)
                end_s = right.strip()
            else:
                # try single date
                m2 = single_regex.search(raw_date)
                if m2:
                    start_s = m2.group(0)
                    end_s = start_s
                else:
                    # can't parse date
                    continue

        try:
            start_dt = _to_datetime(start_s)
        except Exception:
            continue

        try:
            end_dt = _to_datetime(end_s)
        except Exception:
            end_dt = start_dt

        # extract time or time-range from the original raw_date string
        tstart_s, tend_s = _extract_time_range(raw_date)
        if tstart_s:
            try:
                h, m = (int(x) for x in tstart_s.split(':'))
                start_dt = start_dt.replace(hour=h, minute=m)
            except Exception:
                pass

            if tend_s:
                try:
                    h2, m2 = (int(x) for x in tend_s.split(':'))
                    end_dt = end_dt.replace(hour=h2, minute=m2)
                except Exception:
                    pass
            else:
                # no end time provided; if the parsed end date is the same day as
                # the start date, default to a 1-hour duration. Otherwise leave
                # the end date as-is (multi-day interval).
                try:
                    if end_dt.date() == start_dt.date():
                        end_dt = start_dt + timedelta(hours=1)
                except Exception:
                    # fallback conservative behavior
                    end_dt = start_dt + timedelta(hours=1)

        evt = Event(id=str(uuid.uuid4()), title=title,
                    start=start_dt, end=end_dt)
        events.append(evt)

    return events


def extract_events_from_pdf(path: str) -> List[Event]:
    """Open a PDF file with pdfplumber and extract events using table parsing.

    Requires pdfplumber to be installed. This function simply delegates to
    `extract_events_from_table_rows` after extracting the table rows.
    """
    try:
        import pdfplumber
    except Exception as exc:  # pragma: no cover - runtime dependency
        raise RuntimeError(
            "pdfplumber is required to parse PDF files") from exc

    rows = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            table = page.extract_table()
            if table:
                rows.extend(table)

    # Use profile-aware extraction if caller wants it via extract_events(rows, profile)
    return extract_events_from_table_rows(rows)


def extract_table_rows_from_pdf(path: str, text_x_tolerance: Optional[float] = None) -> List[List[Optional[str]]]:
    """Return raw table rows extracted from a PDF using pdfplumber.

    text_x_tolerance overrides pdfplumber's word-gap detection (default 3).
    Some PDFs position words with gaps narrower than the default tolerance,
    causing adjacent words to be merged together (e.g. "PublicaçãodoEdital"
    instead of "Publicação do Edital"). Lowering this value (e.g. to 1) fixes
    that without affecting PDFs that already extract correctly.

    Raises RuntimeError if pdfplumber is not available or file can't be opened.
    """
    try:
        import pdfplumber
    except Exception as exc:  # pragma: no cover - runtime dependency
        raise RuntimeError(
            "pdfplumber is required to parse PDF files") from exc

    table_settings = None
    if text_x_tolerance is not None:
        table_settings = {"text_x_tolerance": text_x_tolerance}

    rows: List[List[Optional[str]]] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            table = page.extract_table(
                table_settings) if table_settings else page.extract_table()
            if table:
                rows.extend(table)
    return rows


def auto_map_from_rows(rows: Iterable[List[Optional[str]]], *,
                       title_keywords: Optional[List[str]] = None,
                       date_keywords: Optional[List[str]] = None,
                       sample_rows: int = 6) -> Optional[Dict[str, int]]:
    """Try to automatically map columns to 'title' and 'date' using fuzzy matching.

    Uses difflib to compute similarity between candidate column text and
    provided keyword lists. Returns a mapping dict {'title': idx, 'date': idx}
    or None if mapping confidence is low.
    """
    if title_keywords is None:
        title_keywords = ["ATIVIDADES", "ATIVIDADE",
                          "DISCIPLINA", "Evento", "DISCIP"]
    if date_keywords is None:
        date_keywords = ["PERÍODO", "PERIODO", "DATA", "DATAS"]

    import difflib
    import re

    # collect sample rows as strings per column
    cols_text: Dict[int, str] = {}
    rows_list = list(rows)
    
    # Skip pure header rows and collect content rows
    content_rows = []
    for r in rows_list[:sample_rows * 2]:
        if not r:
            continue
        # Skip rows that are just headers (only contain keywords or mostly empty)
        non_empty = [c for c in r if c and c.strip()]
        if non_empty and len(non_empty) <= 2:  # Likely a header row
            all_keywords = all(
                any(kw.upper() in (c or "").upper() for kw in title_keywords + date_keywords)
                for c in non_empty
            )
            if all_keywords:
                continue  # Skip this header row
        
        content_rows.append(r)
        if len(content_rows) >= sample_rows:
            break
    
    if not content_rows:
        # fallback to original behavior
        content_rows = rows_list[:sample_rows]
    
    # Now collect text from content rows
    for r in content_rows:
        for idx, cell in enumerate(r):
            if cell is None:
                continue
            cols_text[idx] = (cols_text.get(idx, "") + " " + str(cell)).strip()

    if not cols_text:
        return None

    def has_date_pattern(text: str) -> bool:
        """Check if text contains date patterns like DD/MM/YYYY."""
        date_pattern = r'\d{1,2}/\d{1,2}/\d{4}'
        return bool(re.search(date_pattern, text))

    def best_score(text: str, keywords: List[str]) -> float:
        txt = text.upper()
        best = 0.0
        for kw in keywords:
            kwu = kw.upper()
            # exact containment gives high score
            if kwu in txt:
                return 1.0
            # otherwise use sequence matcher
            s = difflib.SequenceMatcher(None, txt, kwu).ratio()
            if s > best:
                best = s
        return best

    scores = []
    for idx, text in cols_text.items():
        tscore = best_score(text, title_keywords)
        dscore = best_score(text, date_keywords)
        
        # Boost date score significantly if column contains actual date patterns
        if has_date_pattern(text):
            dscore = max(dscore, 0.95)  # Very high confidence for actual date data
        
        scores.append((idx, tscore, dscore))

    # pick best title and best date column by score
    scores_sorted_title = sorted(scores, key=lambda x: x[1], reverse=True)
    scores_sorted_date = sorted(scores, key=lambda x: x[2], reverse=True)

    if not scores_sorted_title or not scores_sorted_date:
        return None

    title_idx, title_score, _ = scores_sorted_title[0]
    date_idx, _, date_score = scores_sorted_date[0]

    # ensure they are not the same column and have reasonable confidence
    if title_idx == date_idx:
        # if second-best for date exists, pick it
        if len(scores_sorted_date) > 1:
            date_idx, _, date_score = scores_sorted_date[1]
        else:
            return None

    # threshold heuristics
    if title_score < 0.4 and date_score < 0.4:
        return None

    return {"title": int(title_idx), "date": int(date_idx)}
