"""Datetime helpers."""

from __future__ import annotations

from datetime import UTC, datetime


def utc_now() -> datetime:
    """Return the current timezone-aware UTC datetime."""

    return datetime.now(tz=UTC)


def ensure_aware(value: datetime) -> datetime:
    """Return a timezone-aware datetime."""

    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value


def to_iso(value: datetime | None) -> str | None:
    """Serialize a datetime to an ISO 8601 string."""

    if value is None:
        return None
    return ensure_aware(value).isoformat()


def from_iso(value: str | None) -> datetime | None:
    """Deserialize an ISO 8601 datetime string."""

    if value is None:
        return None
    return ensure_aware(datetime.fromisoformat(value))

