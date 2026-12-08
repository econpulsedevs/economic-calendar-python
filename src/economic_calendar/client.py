"""HTTP client for the EconPulse Economic Calendar API (via RapidAPI)."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, Iterator, List, Mapping, Optional, Sequence, Union
from urllib.parse import urljoin

import requests

from .exceptions import (
    APIError,
    AuthenticationError,
    BadRequestError,
    EconomicCalendarError,
    ForbiddenError,
    NotFoundError,
    RateLimitError,
)


def _join_list(value: Optional[Union[str, int, Sequence[Union[str, int]]]]) -> Optional[str]:
    if value is None:
        return None
    if isinstance(value, (str, int)):
        return str(value)
    return ",".join(str(v).strip() for v in value if str(v).strip())


class EconomicCalendarClient:
    """Thin RapidAPI client for the EconPulse Economic Calendar API.

    Example
    -------
    ::

        client = EconomicCalendarClient(
            api_key="YOUR_RAPIDAPI_KEY",
            rapidapi_host="YOUR_API_HOST.p.rapidapi.com",
        )
        page = client.filter_events(date="today", importance="high", lang="en")

    Both values are shown in the RapidAPI code snippets panel. If omitted, they
    are read from the ``RAPIDAPI_KEY`` and ``RAPIDAPI_HOST`` environment variables.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        rapidapi_host: Optional[str] = None,
        timeout: float = 30.0,
        session: Optional[requests.Session] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> None:
        key = api_key or os.environ.get("RAPIDAPI_KEY")
        if not key:
            raise ValueError(
                "API key required. Pass api_key=... or set RAPIDAPI_KEY "
                "(get a free key at https://economic-calendar.net/)."
            )

        host = rapidapi_host or os.environ.get("RAPIDAPI_HOST")
        if not host:
            raise ValueError(
                "API host required. Pass rapidapi_host=... or set RAPIDAPI_HOST "
                "(shown in the RapidAPI code snippets, e.g. YOUR_API_HOST.p.rapidapi.com)."
            )
        host = host.replace("https://", "").replace("http://", "").strip("/")
        self.rapidapi_host = host
        self.base_url = f"https://{host}"
        self.timeout = timeout

        self.session = session or requests.Session()
        headers: Dict[str, str] = {
            "Accept": "application/json",
            "User-Agent": "economic-calendar-python/0.1.0 (+https://economic-calendar.net/)",
            "X-RapidAPI-Key": key,
            "X-RapidAPI-Host": host,
        }
        if extra_headers:
            headers.update(dict(extra_headers))
        self.session.headers.update(headers)

    # ------------------------------------------------------------------ HTTP
    def _url(self, path: str) -> str:
        if not path.startswith("/"):
            path = "/" + path
        return urljoin(self.base_url + "/", path.lstrip("/"))

    def _raise_for_status(self, response: requests.Response) -> None:
        if response.ok:
            return
        detail: Any
        try:
            payload = response.json()
            detail = payload.get("detail", payload) if isinstance(payload, dict) else payload
        except ValueError:
            payload = response.text[:500]
            detail = payload

        message = f"HTTP {response.status_code}: {detail}"
        mapping = {
            400: BadRequestError,
            401: AuthenticationError,
            403: ForbiddenError,
            404: NotFoundError,
            429: RateLimitError,
        }
        exc_cls = mapping.get(response.status_code, APIError)
        raise exc_cls(message, status_code=response.status_code, payload=payload)

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Mapping[str, Any]] = None,
        json_body: Any = None,
        stream: bool = False,
    ) -> requests.Response:
        cleaned: Optional[Dict[str, Any]] = None
        if params:
            cleaned = {k: v for k, v in params.items() if v is not None}
        response = self.session.request(
            method=method.upper(),
            url=self._url(path),
            params=cleaned,
            json=json_body,
            timeout=self.timeout,
            stream=stream,
        )
        self._raise_for_status(response)
        return response

    def get_json(self, path: str, params: Optional[Mapping[str, Any]] = None) -> Any:
        return self.request("GET", path, params=params).json()

    # --------------------------------------------------------------- endpoints
    def ping(self) -> Dict[str, Any]:
        """Health check — ``GET /ping``."""
        return self.get_json("/ping")

    def root(self) -> Dict[str, Any]:
        """Root status — ``GET /``."""
        return self.get_json("/")

    def langs_list(self) -> Any:
        """Supported language codes — ``GET /langs-list``."""
        return self.get_json("/langs-list")

    def countries_list(self, lang: str = "en") -> Dict[str, Any]:
        """Country ID → ``{name, flag}`` map — ``GET /countries-list``."""
        return self.get_json("/countries-list", params={"lang": lang})

    def filter_events(
        self,
        *,
        date: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        country_id: Optional[Union[str, int, Sequence[Union[str, int]]]] = None,
        currency: Optional[Union[str, Sequence[str]]] = None,
        importance: Optional[Union[str, Sequence[str]]] = None,
        lang: Optional[Union[str, Sequence[str]]] = "en",
        cursor: Optional[str] = None,
        **extra: Any,
    ) -> Dict[str, Any]:
        """Main calendar filter — ``GET /economic-events/filter``.

        Parameters
        ----------
        date:
            Shortcut: ``today``, ``yesterday``, ``current_week``,
            ``previous_week``, ``next_week``, or ``YYYY-MM-DD``.
            When set, overrides ``date_from`` / ``date_to``.
        country_id, currency, importance, lang:
            Accept a single value or a list (joined as comma-separated).
        cursor:
            Opaque ``meta.next_cursor`` from a previous page.
        """
        params: Dict[str, Any] = {
            "date": date,
            "date_from": date_from,
            "date_to": date_to,
            "country_id": _join_list(country_id),
            "currency": _join_list(currency),
            "importance": _join_list(importance),
            "lang": _join_list(lang),
            "cursor": cursor,
        }
        params.update(extra)
        return self.get_json("/economic-events/filter", params=params)

    def iter_events(
        self,
        *,
        max_pages: Optional[int] = None,
        **filter_kwargs: Any,
    ) -> Iterator[Dict[str, Any]]:
        """Yield every row across cursor pages for a filter query."""
        cursor: Optional[str] = filter_kwargs.pop("cursor", None)
        pages = 0
        while True:
            body = self.filter_events(cursor=cursor, **filter_kwargs)
            for row in body.get("data") or []:
                yield row
            pages += 1
            cursor = (body.get("meta") or {}).get("next_cursor")
            if not cursor:
                break
            if max_pages is not None and pages >= max_pages:
                break

    def fetch_all_events(
        self,
        *,
        max_pages: Optional[int] = None,
        **filter_kwargs: Any,
    ) -> List[Dict[str, Any]]:
        """Return all rows for a filter query (paginates until ``next_cursor`` is null)."""
        return list(self.iter_events(max_pages=max_pages, **filter_kwargs))

    def event_history(
        self,
        event_id: int,
        *,
        lang: str = "en",
        limit: Optional[int] = None,
        released_only: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Historical releases for one series — ``GET /economic-events/{id}/history``."""
        params: Dict[str, Any] = {"lang": lang}
        if limit is not None:
            params["limit"] = limit
        if released_only is not None:
            params["released_only"] = str(bool(released_only)).lower()
        return self.get_json(f"/economic-events/{int(event_id)}/history", params=params)

    def export(self) -> Dict[str, Any]:
        """Start an export job — ``POST /economic-events/export`` (higher plans only)."""
        return self.request("POST", "/economic-events/export").json()

    def stream_events(
        self,
        date_from: str,
        date_to: str,
    ) -> Iterator[Dict[str, Any]]:
        """Yield NDJSON objects from ``GET /economic-events/stream`` (higher plans only)."""
        response = self.request(
            "GET",
            "/economic-events/stream",
            params={"date_from": date_from, "date_to": date_to},
            stream=True,
        )
        try:
            for raw in response.iter_lines(decode_unicode=True):
                if not raw:
                    continue
                line = raw if isinstance(raw, str) else raw.decode("utf-8", "replace")
                line = line.strip()
                if not line:
                    continue
                try:
                    yield json.loads(line)
                except json.JSONDecodeError as exc:
                    raise EconomicCalendarError(
                        f"Invalid NDJSON line: {line[:200]}",
                        status_code=response.status_code,
                        payload=line,
                    ) from exc
        finally:
            response.close()

    def close(self) -> None:
        self.session.close()

    def __enter__(self) -> "EconomicCalendarClient":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()
