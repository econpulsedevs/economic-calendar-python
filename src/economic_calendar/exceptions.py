"""Exceptions raised by the Economic Calendar client."""

from __future__ import annotations

from typing import Any, Optional


class EconomicCalendarError(Exception):
    """Base error for the Economic Calendar client."""

    def __init__(
        self,
        message: str,
        *,
        status_code: Optional[int] = None,
        payload: Any = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.payload = payload


class BadRequestError(EconomicCalendarError):
    """HTTP 400 — invalid date shortcut, cursor, or parameters."""


class AuthenticationError(EconomicCalendarError):
    """HTTP 401 — missing or invalid API key."""


class ForbiddenError(EconomicCalendarError):
    """HTTP 403 — plan / language / endpoint not allowed."""


class NotFoundError(EconomicCalendarError):
    """HTTP 404 — unknown resource (e.g. event history or countries lang)."""


class RateLimitError(EconomicCalendarError):
    """HTTP 429 — too many requests."""


class APIError(EconomicCalendarError):
    """Other non-2xx API responses."""
