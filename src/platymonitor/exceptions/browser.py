"""Browser-related exception types reserved for later sprints."""

from platymonitor.exceptions.base import PlatyMonitorError


class BrowserError(PlatyMonitorError):
    """Base class for browser adapter errors."""


class BrowserUnavailableError(BrowserError):
    """Raised when a required browser runtime is unavailable."""

