"""Hashing helpers."""

from __future__ import annotations

import json
from collections.abc import Mapping
from hashlib import sha256


def hash_text(value: str) -> str:
    """Return a stable SHA-256 hash for text."""

    return sha256(value.encode("utf-8")).hexdigest()


def hash_parts(*parts: str | None) -> str:
    """Return a stable SHA-256 hash for multiple text parts."""

    return hash_text("\u001f".join(part or "" for part in parts))


def hash_mapping(values: Mapping[str, object]) -> str:
    """Return a stable SHA-256 hash for a JSON-compatible mapping."""

    payload = json.dumps(values, sort_keys=True, default=str, separators=(",", ":"))
    return hash_text(payload)

