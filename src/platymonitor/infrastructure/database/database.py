"""SQLite database connection management."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from platymonitor.exceptions.database import DatabaseConnectionError


@dataclass(slots=True, frozen=True)
class DatabaseSettings:
    """Database connection settings."""

    path: Path


@dataclass(slots=True, frozen=True)
class Database:
    """Small SQLite database adapter."""

    settings: DatabaseSettings

    @classmethod
    def from_path(cls, path: Path) -> Database:
        """Create a database adapter for a SQLite file."""

        return cls(settings=DatabaseSettings(path=path))

    @property
    def path(self) -> Path:
        """Return the configured SQLite database path."""

        return self.settings.path

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        """Open a SQLite connection with transactional commit/rollback."""

        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            connection = sqlite3.connect(self.path)
        except sqlite3.Error as exc:
            raise DatabaseConnectionError(f"Unable to connect to {self.path}") from exc

        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")

        try:
            yield connection
        except Exception:
            connection.rollback()
            raise
        else:
            connection.commit()
        finally:
            connection.close()

    def execute_script(self, script: str) -> None:
        """Execute a SQL script in a managed transaction."""

        with self.connect() as connection:
            connection.executescript(script)

