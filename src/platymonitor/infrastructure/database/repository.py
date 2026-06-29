"""SQLite repositories for domain aggregates."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from decimal import Decimal
from typing import Any, cast

from platymonitor.domain.enums import (
    KeywordMatchMode,
    ListingStatus,
    NotificationChannel,
    NotificationStatus,
    ScanStatus,
    SourceStatus,
    SourceType,
)
from platymonitor.domain.keyword import Keyword
from platymonitor.domain.listing import Listing
from platymonitor.domain.notification import Notification
from platymonitor.domain.scan import Scan
from platymonitor.domain.source import Source
from platymonitor.exceptions.database import RepositoryError
from platymonitor.infrastructure.database.database import Database
from platymonitor.utils.datetime import from_iso, to_iso


@dataclass(slots=True, frozen=True)
class SourceRepository:
    """Persist and query sources."""

    database: Database

    def save(self, source: Source) -> None:
        """Insert or update a source."""

        try:
            with self.database.connect() as connection:
                connection.execute(
                    """
                    INSERT INTO sources (
                        id, name, url, source_type, status, scan_interval_seconds,
                        timeout_seconds, created_at, updated_at, metadata
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        name = excluded.name,
                        url = excluded.url,
                        source_type = excluded.source_type,
                        status = excluded.status,
                        scan_interval_seconds = excluded.scan_interval_seconds,
                        timeout_seconds = excluded.timeout_seconds,
                        updated_at = excluded.updated_at,
                        metadata = excluded.metadata
                    """,
                    (
                        source.id,
                        source.name,
                        source.url,
                        source.source_type.value,
                        source.status.value,
                        source.scan_interval_seconds,
                        source.timeout_seconds,
                        to_iso(source.created_at),
                        to_iso(source.updated_at),
                        _dump_json(source.metadata),
                    ),
                )
        except sqlite3.Error as exc:
            raise RepositoryError(f"Unable to save source {source.id}") from exc

    def get(self, source_id: str) -> Source | None:
        """Return a source by id."""

        try:
            with self.database.connect() as connection:
                row = connection.execute(
                    "SELECT * FROM sources WHERE id = ?",
                    (source_id,),
                ).fetchone()
        except sqlite3.Error as exc:
            raise RepositoryError(f"Unable to get source {source_id}") from exc

        return _source_from_row(row) if row is not None else None

    def list_active(self) -> list[Source]:
        """Return all active sources."""

        try:
            with self.database.connect() as connection:
                rows = connection.execute(
                    "SELECT * FROM sources WHERE status = ? ORDER BY name",
                    (SourceStatus.ACTIVE.value,),
                ).fetchall()
        except sqlite3.Error as exc:
            raise RepositoryError("Unable to list active sources") from exc

        return [_source_from_row(row) for row in rows]


@dataclass(slots=True, frozen=True)
class KeywordRepository:
    """Persist and query keywords."""

    database: Database

    def save(self, keyword: Keyword) -> None:
        """Insert or update a keyword."""

        try:
            with self.database.connect() as connection:
                connection.execute(
                    """
                    INSERT INTO keywords (
                        id, phrase, match_mode, source_id, case_sensitive, enabled,
                        created_at, updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        phrase = excluded.phrase,
                        match_mode = excluded.match_mode,
                        source_id = excluded.source_id,
                        case_sensitive = excluded.case_sensitive,
                        enabled = excluded.enabled,
                        updated_at = excluded.updated_at
                    """,
                    (
                        keyword.id,
                        keyword.phrase,
                        keyword.match_mode.value,
                        keyword.source_id,
                        int(keyword.case_sensitive),
                        int(keyword.enabled),
                        to_iso(keyword.created_at),
                        to_iso(keyword.updated_at),
                    ),
                )
        except sqlite3.Error as exc:
            raise RepositoryError(f"Unable to save keyword {keyword.id}") from exc

    def list_enabled(self, source_id: str | None = None) -> list[Keyword]:
        """Return enabled keywords, optionally scoped to a source."""

        query = "SELECT * FROM keywords WHERE enabled = 1"
        parameters: tuple[str, ...] = ()
        if source_id is not None:
            query = f"{query} AND (source_id = ? OR source_id IS NULL)"
            parameters = (source_id,)

        try:
            with self.database.connect() as connection:
                rows = connection.execute(
                    f"{query} ORDER BY phrase",
                    parameters,
                ).fetchall()
        except sqlite3.Error as exc:
            raise RepositoryError("Unable to list enabled keywords") from exc

        return [_keyword_from_row(row) for row in rows]


@dataclass(slots=True, frozen=True)
class ListingRepository:
    """Persist and query listings."""

    database: Database

    def save(self, listing: Listing) -> None:
        """Insert or update a listing."""

        try:
            with self.database.connect() as connection:
                connection.execute(
                    """
                    INSERT INTO listings (
                        id, source_id, external_id, title, url, status, price,
                        currency, location, description, content_hash,
                        first_seen_at, last_seen_at, metadata
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        source_id = excluded.source_id,
                        external_id = excluded.external_id,
                        title = excluded.title,
                        url = excluded.url,
                        status = excluded.status,
                        price = excluded.price,
                        currency = excluded.currency,
                        location = excluded.location,
                        description = excluded.description,
                        content_hash = excluded.content_hash,
                        last_seen_at = excluded.last_seen_at,
                        metadata = excluded.metadata
                    """,
                    (
                        listing.id,
                        listing.source_id,
                        listing.external_id,
                        listing.title,
                        listing.url,
                        listing.status.value,
                        str(listing.price) if listing.price is not None else None,
                        listing.currency,
                        listing.location,
                        listing.description,
                        listing.content_hash,
                        to_iso(listing.first_seen_at),
                        to_iso(listing.last_seen_at),
                        _dump_json(listing.metadata),
                    ),
                )
        except sqlite3.Error as exc:
            raise RepositoryError(f"Unable to save listing {listing.id}") from exc

    def get(self, listing_id: str) -> Listing | None:
        """Return a listing by id."""

        try:
            with self.database.connect() as connection:
                row = connection.execute(
                    "SELECT * FROM listings WHERE id = ?",
                    (listing_id,),
                ).fetchone()
        except sqlite3.Error as exc:
            raise RepositoryError(f"Unable to get listing {listing_id}") from exc

        return _listing_from_row(row) if row is not None else None

    def get_by_source_external_id(
        self,
        *,
        source_id: str,
        external_id: str,
    ) -> Listing | None:
        """Return a listing by its source-local identity."""

        try:
            with self.database.connect() as connection:
                row = connection.execute(
                    """
                    SELECT * FROM listings
                    WHERE source_id = ? AND external_id = ?
                    """,
                    (source_id, external_id),
                ).fetchone()
        except sqlite3.Error as exc:
            raise RepositoryError(
                f"Unable to get listing {source_id}:{external_id}"
            ) from exc

        return _listing_from_row(row) if row is not None else None

    def list_by_source(self, source_id: str) -> list[Listing]:
        """Return all listings for a source."""

        try:
            with self.database.connect() as connection:
                rows = connection.execute(
                    """
                    SELECT * FROM listings
                    WHERE source_id = ?
                    ORDER BY last_seen_at DESC
                    """,
                    (source_id,),
                ).fetchall()
        except sqlite3.Error as exc:
            raise RepositoryError(f"Unable to list listings for {source_id}") from exc

        return [_listing_from_row(row) for row in rows]


@dataclass(slots=True, frozen=True)
class ScanRepository:
    """Persist and query scans."""

    database: Database

    def save(self, scan: Scan) -> None:
        """Insert or update a scan."""

        try:
            with self.database.connect() as connection:
                connection.execute(
                    """
                    INSERT INTO scans (
                        id, source_id, status, started_at, finished_at,
                        listings_found, listings_new, listings_changed,
                        error_message
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        source_id = excluded.source_id,
                        status = excluded.status,
                        started_at = excluded.started_at,
                        finished_at = excluded.finished_at,
                        listings_found = excluded.listings_found,
                        listings_new = excluded.listings_new,
                        listings_changed = excluded.listings_changed,
                        error_message = excluded.error_message
                    """,
                    (
                        scan.id,
                        scan.source_id,
                        scan.status.value,
                        to_iso(scan.started_at),
                        to_iso(scan.finished_at),
                        scan.listings_found,
                        scan.listings_new,
                        scan.listings_changed,
                        scan.error_message,
                    ),
                )
        except sqlite3.Error as exc:
            raise RepositoryError(f"Unable to save scan {scan.id}") from exc

    def latest_for_source(self, source_id: str) -> Scan | None:
        """Return the newest scan for a source."""

        try:
            with self.database.connect() as connection:
                row = connection.execute(
                    """
                    SELECT * FROM scans
                    WHERE source_id = ?
                    ORDER BY COALESCE(started_at, finished_at) DESC
                    LIMIT 1
                    """,
                    (source_id,),
                ).fetchone()
        except sqlite3.Error as exc:
            raise RepositoryError(f"Unable to get latest scan for {source_id}") from exc

        return _scan_from_row(row) if row is not None else None


@dataclass(slots=True, frozen=True)
class NotificationRepository:
    """Persist and query notifications."""

    database: Database

    def save(self, notification: Notification) -> None:
        """Insert or update a notification."""

        try:
            with self.database.connect() as connection:
                connection.execute(
                    """
                    INSERT INTO notifications (
                        id, listing_id, channel, message, status, recipient,
                        error_message, created_at, sent_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        listing_id = excluded.listing_id,
                        channel = excluded.channel,
                        message = excluded.message,
                        status = excluded.status,
                        recipient = excluded.recipient,
                        error_message = excluded.error_message,
                        sent_at = excluded.sent_at
                    """,
                    (
                        notification.id,
                        notification.listing_id,
                        notification.channel.value,
                        notification.message,
                        notification.status.value,
                        notification.recipient,
                        notification.error_message,
                        to_iso(notification.created_at),
                        to_iso(notification.sent_at),
                    ),
                )
        except sqlite3.Error as exc:
            raise RepositoryError(
                f"Unable to save notification {notification.id}"
            ) from exc

    def list_pending(self) -> list[Notification]:
        """Return pending notifications."""

        try:
            with self.database.connect() as connection:
                rows = connection.execute(
                    """
                    SELECT * FROM notifications
                    WHERE status = ?
                    ORDER BY created_at
                    """,
                    (NotificationStatus.PENDING.value,),
                ).fetchall()
        except sqlite3.Error as exc:
            raise RepositoryError("Unable to list pending notifications") from exc

        return [_notification_from_row(row) for row in rows]


def _source_from_row(row: sqlite3.Row) -> Source:
    return Source(
        id=str(row["id"]),
        name=str(row["name"]),
        url=str(row["url"]),
        source_type=SourceType(str(row["source_type"])),
        status=SourceStatus(str(row["status"])),
        scan_interval_seconds=int(row["scan_interval_seconds"]),
        timeout_seconds=int(row["timeout_seconds"]),
        created_at=_required_datetime(row["created_at"]),
        updated_at=_required_datetime(row["updated_at"]),
        metadata=_load_metadata(row["metadata"]),
    )


def _keyword_from_row(row: sqlite3.Row) -> Keyword:
    return Keyword(
        id=str(row["id"]),
        phrase=str(row["phrase"]),
        match_mode=KeywordMatchMode(str(row["match_mode"])),
        source_id=cast(str | None, row["source_id"]),
        case_sensitive=bool(row["case_sensitive"]),
        enabled=bool(row["enabled"]),
        created_at=_required_datetime(row["created_at"]),
        updated_at=_required_datetime(row["updated_at"]),
    )


def _listing_from_row(row: sqlite3.Row) -> Listing:
    price = row["price"]
    return Listing(
        id=str(row["id"]),
        source_id=str(row["source_id"]),
        external_id=str(row["external_id"]),
        title=str(row["title"]),
        url=str(row["url"]),
        status=ListingStatus(str(row["status"])),
        price=Decimal(str(price)) if price is not None else None,
        currency=cast(str | None, row["currency"]),
        location=cast(str | None, row["location"]),
        description=cast(str | None, row["description"]),
        content_hash=cast(str | None, row["content_hash"]),
        first_seen_at=_required_datetime(row["first_seen_at"]),
        last_seen_at=_required_datetime(row["last_seen_at"]),
        metadata=_load_metadata(row["metadata"]),
    )


def _scan_from_row(row: sqlite3.Row) -> Scan:
    return Scan(
        id=str(row["id"]),
        source_id=str(row["source_id"]),
        status=ScanStatus(str(row["status"])),
        started_at=from_iso(cast(str | None, row["started_at"])),
        finished_at=from_iso(cast(str | None, row["finished_at"])),
        listings_found=int(row["listings_found"]),
        listings_new=int(row["listings_new"]),
        listings_changed=int(row["listings_changed"]),
        error_message=cast(str | None, row["error_message"]),
    )


def _notification_from_row(row: sqlite3.Row) -> Notification:
    return Notification(
        id=str(row["id"]),
        listing_id=str(row["listing_id"]),
        channel=NotificationChannel(str(row["channel"])),
        message=str(row["message"]),
        status=NotificationStatus(str(row["status"])),
        recipient=cast(str | None, row["recipient"]),
        error_message=cast(str | None, row["error_message"]),
        created_at=_required_datetime(row["created_at"]),
        sent_at=from_iso(cast(str | None, row["sent_at"])),
    )


def _required_datetime(value: str) -> Any:
    parsed = from_iso(value)
    if parsed is None:
        raise RepositoryError("Expected a datetime value")
    return parsed


def _dump_json(values: dict[str, str]) -> str:
    return json.dumps(values, sort_keys=True, separators=(",", ":"))


def _load_metadata(value: str) -> dict[str, str]:
    loaded = json.loads(value)
    if not isinstance(loaded, dict):
        raise RepositoryError("Expected metadata to be a JSON object")
    return {str(key): str(item) for key, item in loaded.items()}

