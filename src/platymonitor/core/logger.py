"""Logging configuration."""

from __future__ import annotations

import logging

from platymonitor.core.config import AppConfig
from platymonitor.core.constants import PACKAGE_NAME


def configure_logger(
    config: AppConfig,
    *,
    name: str = PACKAGE_NAME,
) -> logging.Logger:
    """Configure and return the project logger."""

    logger = logging.getLogger(name)
    logger.handlers.clear()
    logger.setLevel(config.log_level)
    logger.propagate = False

    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s [%(name)s] %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z",
    )

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    if config.log_file is not None:
        config.log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(config.log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger

