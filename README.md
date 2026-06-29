# PlatyMonitor Pro

Sprint 1 establishes the project foundation for PlatyMonitor Pro.

## Scope

Implemented in this sprint:

- Python 3.12+ package layout under `src/platymonitor`
- DDD-oriented separation between core configuration, domain models,
  infrastructure, exceptions, and utilities
- Slotted dataclass domain entities for listings, sources, keywords,
  notifications, and scans
- SQLite schema, migration runner, and repositories
- Logging, configuration, datetime, hashing, and text helpers

Not implemented in Sprint 1:

- Crawlers
- Browser automation
- Notification delivery
- Scheduler/runtime orchestration

## Development

```bash
python -m compileall src
```

The project is stdlib-only for Sprint 1, so no runtime requirements file is needed.

## Architecture

```text
src/platymonitor/
  core/                  Application configuration, constants, logging
  domain/                Business entities and enums
  infrastructure/        Persistence and database migrations
  exceptions/            Project-specific exception hierarchy
  utils/                 Shared pure helpers
```
