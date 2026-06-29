"""Database exception types."""

from platymonitor.exceptions.base import PlatyMonitorError


class DatabaseError(PlatyMonitorError):
    """Base class for database errors."""


class DatabaseConnectionError(DatabaseError):
    """Raised when a database connection cannot be established."""


class MigrationError(DatabaseError):
    """Raised when database migration fails."""


class RepositoryError(DatabaseError):
    """Raised when repository operations fail."""

