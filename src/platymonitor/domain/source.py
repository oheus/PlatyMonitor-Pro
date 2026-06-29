"""Source aggregate."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import Self

from platymonitor.core.constants import (
    DEFAULT_SCAN_INTERVAL_SECONDS,
    DEFAULT_SOURCE_TIMEOUT_SECONDS,
)
from platymonitor.domain.enums import SourceStatus, SourceType
from platymonitor.utils.datetime import utc_now


@dataclass(slots=True, frozen=True)
class Source:
    """A configured listing source."""

    id: str
    name: str
    url: str
    source_type: SourceType = SourceType.WEBSITE
    status: SourceStatus = SourceStatus.ACTIVE
    scan_interval_seconds: int = DEFAULT_SCAN_INTERVAL_SECONDS
    timeout_seconds: int = DEFAULT_SOURCE_TIMEOUT_SECONDS
    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)
    metadata: dict[str, str] = field(default_factory=dict)

    @property
    def is_active(self) -> bool:
        """Return whether this source is eligible for scanning."""

        return self.status is SourceStatus.ACTIVE

    def pause(self, updated_at: datetime | None = None) -> Self:
        """Return a paused copy."""

        return replace(
            self,
            status=SourceStatus.PAUSED,
            updated_at=updated_at if updated_at is not None else utc_now(),
        )

    def activate(self, updated_at: datetime | None = None) -> Self:
        """Return an active copy."""

        return replace(
            self,
            status=SourceStatus.ACTIVE,
            updated_at=updated_at if updated_at is not None else utc_now(),
        )

    def disable(self, updated_at: datetime | None = None) -> Self:
        """Return a disabled copy."""

        return replace(
            self,
            status=SourceStatus.DISABLED,
            updated_at=updated_at if updated_at is not None else utc_now(),
        )

