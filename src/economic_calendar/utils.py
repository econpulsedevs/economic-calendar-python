"""Small helpers for calendar rows returned by the API."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, Iterable, List, Optional, Tuple


def surprise(actual: Optional[float], forecast: Optional[float]) -> Optional[float]:
    """Absolute surprise: actual - forecast (None if either side is missing)."""
    if actual is None or forecast is None:
        return None
    return float(actual) - float(forecast)


def surprise_pct(actual: Optional[float], forecast: Optional[float]) -> Optional[float]:
    """Percent surprise vs |forecast|. Returns None when not computable."""
    s = surprise(actual, forecast)
    if s is None or forecast == 0:
        return None
    return 100.0 * s / abs(float(forecast))


def group_by_day(rows: Iterable[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """Group filter rows by calendar day (YYYY-MM-DD from occurrence_time)."""
    by_day: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for row in rows:
        day = str(row.get("occurrence_time") or "")[:10]
        if day:
            by_day[day].append(row)
    return dict(sorted(by_day.items()))


def dedupe_multilang(rows: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Keep one row per (event_id, occurrence_time) when multiple langs are returned."""
    unique: Dict[Tuple[Any, str], Dict[str, Any]] = {}
    for row in rows:
        key = (row.get("event_id"), str(row.get("occurrence_time")))
        unique.setdefault(key, row)
    return list(unique.values())
