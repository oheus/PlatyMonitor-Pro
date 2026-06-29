"""Notification entity."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import Self

from platymonitor.domain.enums import NotificationChannel, NotificationStatus
from platymonitor.utils.datetime import utc_now


@dataclass(slots=True, frozen=True)
class Notification:
    """A notification requested for a matched listing."""

    id: str
    listing_id: str
    channel: NotificationChannel
    message: str
    status: NotificationStatus = NotificationStatus.PENDING
    recipient: str | None = None
    error_message: str | None = None
    created_at: datetime = field(default_factory=utc_now)
    sent_at: datetime | None = None

    def mark_sent(self, sent_at: datetime | None = None) -> Self:
        """Return a sent copy."""

        return replace(
            self,
            status=NotificationStatus.SENT,
            sent_at=sent_at if sent_at is not None else utc_now(),
            error_message=None,
        )

    def mark_failed(self, error_message: str) -> Self:
        """Return a failed copy."""

        return replace(
            self,
            status=NotificationStatus.FAILED,
            error_message=error_message,
        )

    def skip(self, reason: str | None = None) -> Self:
        """Return a skipped copy."""

        return replace(
            self,
            status=NotificationStatus.SKIPPED,
            error_message=reason,
        )

