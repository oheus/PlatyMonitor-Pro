"""Application-wide constants."""

from pathlib import Path

PACKAGE_NAME = "platymonitor"
APP_NAME = "PlatyMonitor Pro"

DEFAULT_DATA_DIR = Path(".platymonitor")
DEFAULT_DATABASE_NAME = "platymonitor.sqlite3"
DEFAULT_LOG_NAME = "platymonitor.log"

DEFAULT_SCAN_INTERVAL_SECONDS = 300
DEFAULT_SOURCE_TIMEOUT_SECONDS = 30
DEFAULT_USER_AGENT = "PlatyMonitorPro/0.1"

