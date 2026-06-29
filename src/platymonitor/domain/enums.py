"""Domain enumerations."""

from enum import StrEnum


class ListingStatus(StrEnum):
    """Lifecycle states for a monitored listing."""

    NEW = "new"
    SEEN = "seen"
    CHANGED = "changed"
    REMOVED = "removed"


class SourceType(StrEnum):
    """Kinds of sources that can eventually be monitored."""

    WEBSITE = "website"
    MARKETPLACE = "marketplace"
    RSS = "rss"
    API = "api"
    MANUAL = "manual"


class SourceStatus(StrEnum):
    """Operational state for a source."""

    ACTIVE = "active"
    PAUSED = "paused"
    DISABLED = "disabled"


class KeywordMatchMode(StrEnum):
    """Supported keyword matching strategies."""

    CONTAINS = "contains"
    EXACT = "exact"
    REGEX = "regex"


class NotificationChannel(StrEnum):
    """Available notification channels for future delivery adapters."""

    LOG = "log"
    EMAIL = "email"
    WEBHOOK = "webhook"
    DESKTOP = "desktop"


class NotificationStatus(StrEnum):
    """Delivery state for a notification."""

    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"
    SKIPPED = "skipped"


class ScanStatus(StrEnum):
    """Execution state for a source scan."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"

