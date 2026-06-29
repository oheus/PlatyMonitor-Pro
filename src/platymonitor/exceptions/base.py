"""Base exception types."""


class PlatyMonitorError(Exception):
    """Base class for all project exceptions."""


class ConfigurationError(PlatyMonitorError):
    """Raised when application configuration is invalid."""

