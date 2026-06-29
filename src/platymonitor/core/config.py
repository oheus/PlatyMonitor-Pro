"""Application configuration."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Self

from platymonitor.core.constants import (
    DEFAULT_DATABASE_NAME,
    DEFAULT_DATA_DIR,
    DEFAULT_LOG_NAME,
    DEFAULT_SCAN_INTERVAL_SECONDS,
)
from platymonitor.exceptions.base import ConfigurationError


@dataclass(slots=True, frozen=True)
class AppConfig:
    """Runtime configuration for the application."""

    project_root: Path
    data_dir: Path
    database_path: Path
    log_file: Path | None
    log_level: str = "INFO"
    scan_interval_seconds: int = DEFAULT_SCAN_INTERVAL_SECONDS

    @classmethod
    def from_env(
        cls,
        env: Mapping[str, str] | None = None,
        cwd: Path | None = None,
    ) -> Self:
        """Create configuration from environment values."""

        values = env if env is not None else os.environ
        project_root = (cwd if cwd is not None else Path.cwd()).resolve()

        data_dir_value = values.get("PLATYMONITOR_DATA_DIR")
        data_dir = (
            Path(data_dir_value).expanduser()
            if data_dir_value
            else project_root / DEFAULT_DATA_DIR
        ).resolve()

        database_path_value = values.get("PLATYMONITOR_DATABASE_PATH")
        database_path = (
            Path(database_path_value).expanduser()
            if database_path_value
            else data_dir / DEFAULT_DATABASE_NAME
        ).resolve()

        log_file_value = values.get("PLATYMONITOR_LOG_FILE")
        log_file = (
            Path(log_file_value).expanduser().resolve()
            if log_file_value
            else (data_dir / DEFAULT_LOG_NAME).resolve()
        )

        return cls(
            project_root=project_root,
            data_dir=data_dir,
            database_path=database_path,
            log_file=log_file,
            log_level=values.get("PLATYMONITOR_LOG_LEVEL", "INFO").upper(),
            scan_interval_seconds=_positive_int(
                values.get("PLATYMONITOR_SCAN_INTERVAL_SECONDS"),
                DEFAULT_SCAN_INTERVAL_SECONDS,
                "PLATYMONITOR_SCAN_INTERVAL_SECONDS",
            ),
        )

    def ensure_directories(self) -> None:
        """Create configured local directories."""

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        if self.log_file is not None:
            self.log_file.parent.mkdir(parents=True, exist_ok=True)


def _positive_int(value: str | None, default: int, name: str) -> int:
    if value is None:
        return default

    try:
        parsed = int(value)
    except ValueError as exc:
        raise ConfigurationError(f"{name} must be an integer") from exc

    if parsed <= 0:
        raise ConfigurationError(f"{name} must be positive")

    return parsed

