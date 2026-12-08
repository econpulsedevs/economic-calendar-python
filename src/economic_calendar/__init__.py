"""Python client for the EconPulse Economic Calendar API.

Docs: https://economic-calendar.net/docs/
Site: https://economic-calendar.net/
"""

from .client import EconomicCalendarClient, DEFAULT_RAPIDAPI_HOST
from .exceptions import (
    EconomicCalendarError,
    AuthenticationError,
    ForbiddenError,
    NotFoundError,
    BadRequestError,
    RateLimitError,
    APIError,
)
from .utils import surprise, surprise_pct, group_by_day, dedupe_multilang

__all__ = [
    "EconomicCalendarClient",
    "DEFAULT_RAPIDAPI_HOST",
    "EconomicCalendarError",
    "AuthenticationError",
    "ForbiddenError",
    "NotFoundError",
    "BadRequestError",
    "RateLimitError",
    "APIError",
    "surprise",
    "surprise_pct",
    "group_by_day",
    "dedupe_multilang",
]

__version__ = "0.1.0"
