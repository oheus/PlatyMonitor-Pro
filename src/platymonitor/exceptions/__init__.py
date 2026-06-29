"""Project exception exports."""

from platymonitor.exceptions.base import ConfigurationError, PlatyMonitorError
from platymonitor.exceptions.browser import BrowserError, BrowserUnavailableError
from platymonitor.exceptions.database import (
    DatabaseConnectionError,
    DatabaseError,
    MigrationError,
    RepositoryError,
)
from platymonitor.exceptions.parser import ParserError

__all__ = [
    "BrowserError",
    "BrowserUnavailableError",
    "ConfigurationError",
    "DatabaseConnectionError",
    "DatabaseError",
    "MigrationError",
    "ParserError",
    "PlatyMonitorError",
    "RepositoryError",
]

