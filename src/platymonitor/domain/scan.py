"""Scan aggregate."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime
from typing import Self

from platymonitor.domain.enums import ScanStatus
from platymonitor.utils.datetime import utc_now


@dataclass(slots=True, frozen=True)
class Scan:
    """A single scan execution record."""

    id: str
    source_id: str
    status: ScanStatus = ScanStatus.PENDING
    started_at: datetime | None = None
    finished_at: datetime | None = None
    listings_found: int = 0
    listings_new: int = 0
    listings_changed: int = 0
    error_message: str | None = None

    def start(self, started_at: datetime | None = None) -> Self:
        """Return a running copy."""

        return replace(
            self,
            status=ScanStatus.RUNNING,
            started_at=started_at if started_at is not None else utc_now(),
            finished_at=None,
            error_message=None,
        )

    def succeed(
        self,
        *,
        listings_found: int,
        listings_new: int,
        listings_changed: int,
        finished_at: datetime | None = None,
    ) -> Self:
        """Return a successful copy."""

        return replace(
            self,
            status=ScanStatus.SUCCEEDED,
            finished_at=finished_at if finished_at is not None else utc_now(),
            listings_found=listings_found,
            listings_new=listings_new,
            listings_changed=listings_changed,
            error_message=None,
        )

    def fail(self, error_message: str, finished_at: datetime | None = None) -> Self:
        """Return a failed copy."""

        return replace(
            self,
            status=ScanStatus.FAILED,
            finished_at=finished_at if finished_at is not None else utc_now(),
            error_message=error_message,
        )

    def cancel(self, finished_at: datetime | None = None) -> Self:
        """Return a cancelled copy."""

        return replace(
            self,
            status=ScanStatus.CANCELLED,
            finished_at=finished_at if finished_at is not None else utc_now(),
        )

