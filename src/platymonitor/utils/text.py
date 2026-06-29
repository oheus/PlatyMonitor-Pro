"""Text normalization helpers."""

from __future__ import annotations

import re

_WHITESPACE_PATTERN = re.compile(r"\s+")
_SLUG_PATTERN = re.compile(r"[^a-z0-9]+")


def normalize_whitespace(value: str) -> str:
    """Collapse repeated whitespace and trim the result."""

    return _WHITESPACE_PATTERN.sub(" ", value).strip()


def normalize_text(value: str) -> str:
    """Normalize human text for comparison."""

    return normalize_whitespace(value).casefold()


def slugify(value: str) -> str:
    """Return a conservative ASCII slug."""

    normalized = normalize_text(value)
    slug = _SLUG_PATTERN.sub("-", normalized).strip("-")
    return slug or "item"

