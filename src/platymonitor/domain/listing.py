"""Listing aggregate."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime
from decimal import Decimal
from typing import Self

from platymonitor.domain.enums import ListingStatus
from platymonitor.utils.datetime import utc_now


@dataclass(slots=True, frozen=True)
class Listing:
    """A listing discovered from a source."""

    id: str
    source_id: str
    external_id: str
    title: str
    url: str
    status: ListingStatus = ListingStatus.NEW
    price: Decimal | None = None
    currency: str | None = None
    location: str | None = None
    description: str | None = None
    content_hash: str | None = None
    first_seen_at: datetime = field(default_factory=utc_now)
    last_seen_at: datetime = field(default_factory=utc_now)
    metadata: dict[str, str] = field(default_factory=dict)

    @property
    def natural_key(self) -> str:
        """Return the source-local unique key for the listing."""

        return f"{self.source_id}:{self.external_id}"

    def mark_seen(self, seen_at: datetime | None = None) -> Self:
        """Return a copy marked as seen."""

        return replace(
            self,
            status=ListingStatus.SEEN,
            last_seen_at=seen_at if seen_at is not None else utc_now(),
        )

    def mark_changed(
        self,
        *,
        content_hash: str,
        seen_at: datetime | None = None,
    ) -> Self:
        """Return a copy marked as changed."""

        return replace(
            self,
            status=ListingStatus.CHANGED,
            content_hash=content_hash,
            last_seen_at=seen_at if seen_at is not None else utc_now(),
        )

    def mark_removed(self, removed_at: datetime | None = None) -> Self:
        """Return a copy marked as removed."""

        return replace(
            self,
            status=ListingStatus.REMOVED,
            last_seen_at=removed_at if removed_at is not None else utc_now(),
        )

