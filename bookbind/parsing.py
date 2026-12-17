"""Regular expressions and internal parsing helpers."""

from __future__ import annotations

import math
import re
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Any

# Pre-compiled regular expressions for series title parsing
SERIES_NUMBERED_RE = re.compile(
    r"\(([^()]+?)(?:,|\s+)(?:#|Book\s+|Bk\.\s*)?([0-9]+(?:\.[0-9]+)?)\)$",
    re.IGNORECASE,
)
SERIES_PLAIN_RE = re.compile(r"\(([^()]+?)\)$")
FORMAT_IGNORE_RE = re.compile(
    r"edition|audiobook|graphic novel|hardcover|paperback|illustrated",
    re.IGNORECASE,
)
_PUNCTUATION_TRANS = str.maketrans("", "", "'’\",.-:")


def to_int(val: Any, default: int | None = None) -> int | None:
    """Safely parse an integer without raising."""
    try:
        return int(val)
    except (ValueError, TypeError):
        return default


def to_float(val: Any, default: float = 0.0) -> float:
    """Safely parse a finite float without raising."""
    try:
        parsed = float(val)
    except (ValueError, TypeError):
        return default
    return parsed if math.isfinite(parsed) else default


def parse_date(date_str: str | None) -> datetime | None:
    """Parse ISO, slash, or RFC 2822 dates into UTC datetimes."""
    if not date_str or not (s := date_str.strip()):
        return None
    try:
        dt = datetime.fromisoformat(s.replace("/", "-"))
    except ValueError:
        try:
            dt = parsedate_to_datetime(s)
        except (ValueError, TypeError, IndexError):
            return None
    return dt.astimezone(UTC) if dt.tzinfo else dt.replace(tzinfo=UTC)


def extract_series_info(
    title: str | None,
) -> tuple[str | None, float | None]:
    """Extract (series_name, series_num) from a Goodreads title suffix."""
    if not title or not (cleaned_title := title.strip()):
        return None, None

    if match := SERIES_NUMBERED_RE.search(cleaned_title):
        return match.group(1).rstrip(",").strip(), float(match.group(2))

    if match := SERIES_PLAIN_RE.search(cleaned_title):
        candidate = match.group(1).strip()
        if not FORMAT_IGNORE_RE.search(candidate):
            return candidate, None

    return None, None


def normalize_series_name(name: str | None) -> str | None:
    """Normalize a series name for consistent matching."""
    if not name:
        return None
    clean = name.lower().strip()
    clean = clean.removeprefix("the ").strip()
    clean = clean.translate(_PUNCTUATION_TRANS)
    return " ".join(clean.split()) or None
