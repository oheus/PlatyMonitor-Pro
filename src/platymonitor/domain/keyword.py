"""Keyword entity."""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import Self

from platymonitor.domain.enums import KeywordMatchMode
from platymonitor.exceptions.parser import ParserError
from platymonitor.utils.datetime import utc_now
from platymonitor.utils.text import normalize_whitespace


@dataclass(slots=True, frozen=True)
class Keyword:
    """A user-defined listing match rule."""

    id: str
    phrase: str
    match_mode: KeywordMatchMode = KeywordMatchMode.CONTAINS
    source_id: str | None = None
    case_sensitive: bool = False
    enabled: bool = True
    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)

    def matches(self, text: str) -> bool:
        """Return whether the keyword matches the supplied text."""

        if not self.enabled:
            return False

        candidate = normalize_whitespace(text)
        phrase = normalize_whitespace(self.phrase)

        if not self.case_sensitive:
            candidate = candidate.casefold()
            phrase = phrase.casefold()

        if self.match_mode is KeywordMatchMode.EXACT:
            return candidate == phrase

        if self.match_mode is KeywordMatchMode.CONTAINS:
            return phrase in candidate

        try:
            flags = 0 if self.case_sensitive else re.IGNORECASE
            return re.search(self.phrase, text, flags=flags) is not None
        except re.error as exc:
            message = f"Invalid keyword regular expression: {self.phrase}"
            raise ParserError(message) from exc

    def enable(self, updated_at: datetime | None = None) -> Self:
        """Return an enabled copy."""

        return replace(
            self,
            enabled=True,
            updated_at=updated_at if updated_at is not None else utc_now(),
        )

    def disable(self, updated_at: datetime | None = None) -> Self:
        """Return a disabled copy."""

        return replace(
            self,
            enabled=False,
            updated_at=updated_at if updated_at is not None else utc_now(),
        )
