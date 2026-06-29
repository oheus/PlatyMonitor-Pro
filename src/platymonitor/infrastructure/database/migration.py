"""Database migration runner."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from platymonitor.exceptions.database import MigrationError
from platymonitor.infrastructure.database.database import Database
from platymonitor.infrastructure.database.schema import (
    CREATE_MIGRATIONS_TABLE_SQL,
    MIGRATIONS,
)
from platymonitor.utils.datetime import to_iso, utc_now


@dataclass(slots=True, frozen=True)
class Migrator:
    """Apply database migrations."""

    database: Database

    def current_version(self) -> int:
        """Return the latest applied schema version."""

        with self.database.connect() as connection:
            connection.execute(CREATE_MIGRATIONS_TABLE_SQL)
            row = connection.execute(
                "SELECT MAX(version) AS version FROM schema_migrations"
            ).fetchone()
            version = row["version"] if row is not None else None
            return int(version) if version is not None else 0

    def apply(self) -> None:
        """Apply all pending migrations."""

        try:
            with self.database.connect() as connection:
                connection.execute(CREATE_MIGRATIONS_TABLE_SQL)
                current_version = self._current_version(connection)
                for version in sorted(MIGRATIONS):
                    if version <= current_version:
                        continue
                    connection.executescript(MIGRATIONS[version])
                    connection.execute(
                        """
                        INSERT INTO schema_migrations (version, applied_at)
                        VALUES (?, ?)
                        """,
                        (version, to_iso(utc_now())),
                    )
        except sqlite3.Error as exc:
            raise MigrationError("Unable to apply database migrations") from exc

    @staticmethod
    def _current_version(connection: sqlite3.Connection) -> int:
        row = connection.execute(
            "SELECT MAX(version) AS version FROM schema_migrations"
        ).fetchone()
        version = row["version"] if row is not None else None
        return int(version) if version is not None else 0

