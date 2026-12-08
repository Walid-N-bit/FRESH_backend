"""Timestamp helpers.

The backend stores UTC wall-clock timestamps for cross-device correlation.
Local elapsed-time measurements belong to the clients.
"""

from __future__ import annotations

from datetime import datetime, timezone


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def ensure_aware(value: datetime) -> datetime:
    """Return an aware UTC datetime.

    Naive values are assumed to already be in UTC (e.g. values returned by
    SQLite); aware values are converted to UTC.
    """
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def is_after_or_equal(left: datetime, right: datetime) -> bool:
    return ensure_aware(left) >= ensure_aware(right)
