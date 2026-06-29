"""Parsing exception types."""

from platymonitor.exceptions.base import PlatyMonitorError


class ParserError(PlatyMonitorError):
    """Raised when parsing or matching input fails."""

