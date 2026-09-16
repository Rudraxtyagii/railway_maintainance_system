"""
Centralized Date & Time Utility for RAILBLOCK (v3.0)
Strictly enforces:
1. ISO-8601 UTC timestamps internally and in database.
2. Pure calendar date handling (YYYY-MM-DD) without timezone shifts.
3. Indian Standard Time (IST, UTC+05:30) formatting for Indian Railways operations.
4. Mathematical interval overlap calculation for conflict detection (start_A < end_B and start_B < end_A).
"""
import re
from datetime import datetime, timezone, timedelta
from typing import Optional, Tuple

IST_OFFSET = timedelta(hours=5, minutes=30)
IST_TZ = timezone(IST_OFFSET, name="IST")


def now_utc() -> datetime:
    """Returns current timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


def now_utc_iso() -> str:
    """Returns current UTC ISO-8601 string with Z suffix."""
    return now_utc().isoformat().replace("+00:00", "Z")


def parse_date_only(date_input: Optional[str]) -> str:
    """
    Validates and normalizes date-only string (YYYY-MM-DD).
    Never converts through local time or adds time offset.
    Falls back to today's date in IST if empty or invalid.
    """
    if not date_input:
        return now_utc().astimezone(IST_TZ).strftime("%Y-%m-%d")
    
    clean = str(date_input).strip()[:10]
    match = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", clean)
    if match:
        year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
        if 1900 <= year <= 2100 and 1 <= month <= 12 and 1 <= day <= 31:
            return f"{year:04d}-{month:02d}-{day:02d}"
    
    # Fallback to today in IST
    return now_utc().astimezone(IST_TZ).strftime("%Y-%m-%d")


def format_date_display(date_str: str) -> str:
    """
    Formats YYYY-MM-DD into human-readable Indian Railways calendar date:
    e.g. '2026-09-15' -> '15 Sep 2026'.
    Guaranteed zero date shifting.
    """
    try:
        norm = parse_date_only(date_str)
        dt = datetime.strptime(norm, "%Y-%m-%d")
        return dt.strftime("%d %b %Y")
    except Exception:
        return str(date_str)


def format_datetime_ist(dt_or_iso: Optional[object]) -> str:
    """
    Formats a UTC datetime or ISO string to IST:
    e.g. '2026-09-15T09:02:00Z' -> '15 Sep 2026, 14:32 IST'.
    """
    if not dt_or_iso:
        return ""
    
    if isinstance(dt_or_iso, str):
        try:
            clean = dt_or_iso.replace("Z", "+00:00")
            dt = datetime.fromisoformat(clean)
        except Exception:
            return str(dt_or_iso)
    elif isinstance(dt_or_iso, datetime):
        dt = dt_or_iso
    else:
        return str(dt_or_iso)
    
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    
    ist_dt = dt.astimezone(IST_TZ)
    return ist_dt.strftime("%d %b %Y, %H:%M IST")


def time_to_minutes(time_str: str) -> int:
    """
    Converts 'HH:MM' string to minutes past midnight (0 to 1439).
    Tolerates formats like '01:30', '1:30', '14:00'.
    """
    if not time_str:
        return 0
    clean = str(time_str).strip()
    match = re.search(r"(\d{1,2}):(\d{2})", clean)
    if match:
        hours = int(match.group(1))
        mins = int(match.group(2))
        return hours * 60 + mins
    return 0


def minutes_to_time(minutes: int) -> str:
    """Converts minutes past midnight back to 'HH:MM'."""
    mins = max(0, minutes) % 1440
    h = mins // 60
    m = mins % 60
    return f"{h:02d}:{m:02d}"


def intervals_overlap(start_a: str, end_a: str, start_b: str, end_b: str) -> bool:
    """
    Strict mathematical interval overlap predicate:
    Overlap exists if and only if:
        start_A < end_B AND start_B < end_A
    Back-to-back blocks (e.g. 10:00-12:00 and 12:00-14:00) DO NOT overlap.
    Handles overnight rollover if end < start.
    """
    s_a = time_to_minutes(start_a)
    e_a = time_to_minutes(end_a)
    s_b = time_to_minutes(start_b)
    e_b = time_to_minutes(end_b)

    # Handle overnight blocks (e.g. 23:00 to 02:00)
    if e_a <= s_a:
        e_a += 1440
    if e_b <= s_b:
        e_b += 1440

    return (s_a < e_b) and (s_b < e_a)


def compute_overlap_minutes(start_a: str, end_a: str, start_b: str, end_b: str) -> int:
    """Returns the exact number of overlapping minutes between two windows."""
    s_a = time_to_minutes(start_a)
    e_a = time_to_minutes(end_a)
    s_b = time_to_minutes(start_b)
    e_b = time_to_minutes(end_b)

    if e_a <= s_a:
        e_a += 1440
    if e_b <= s_b:
        e_b += 1440

    overlap_start = max(s_a, s_b)
    overlap_end = min(e_a, e_b)

    if overlap_start < overlap_end:
        return overlap_end - overlap_start
    return 0
