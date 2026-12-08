"""Unit tests with mocked HTTP (no live network)."""

from __future__ import annotations

import json

import pytest
import responses

from economic_calendar import (
    BadRequestError,
    EconomicCalendarClient,
    ForbiddenError,
    dedupe_multilang,
    group_by_day,
    surprise,
    surprise_pct,
)

HOST = "multilingual-economic-calendar-api-by-truedata.p.rapidapi.com"
BASE = f"https://{HOST}"


@pytest.fixture
def client() -> EconomicCalendarClient:
    return EconomicCalendarClient(api_key="test-key")


@responses.activate
def test_ping(client: EconomicCalendarClient) -> None:
    responses.add(responses.GET, f"{BASE}/ping", json={"status": "ok"}, status=200)
    assert client.ping() == {"status": "ok"}
    assert responses.calls[0].request.headers["X-RapidAPI-Key"] == "test-key"
    assert responses.calls[0].request.headers["X-RapidAPI-Host"] == HOST


@responses.activate
def test_filter_events_joins_lists(client: EconomicCalendarClient) -> None:
    responses.add(
        responses.GET,
        f"{BASE}/economic-events/filter",
        json={
            "meta": {"returned": 1, "next_cursor": None},
            "data": [{"occurrence_id": 1, "short_name": "CPI"}],
        },
        status=200,
    )
    body = client.filter_events(
        date="today",
        currency=["USD", "EUR"],
        importance=["high", "medium"],
        country_id=[5, 72],
        lang="en",
    )
    assert body["data"][0]["short_name"] == "CPI"
    qs = responses.calls[0].request.params
    assert qs["currency"] == "USD,EUR"
    assert qs["importance"] == "high,medium"
    assert qs["country_id"] == "5,72"


@responses.activate
def test_iter_events_paginates(client: EconomicCalendarClient) -> None:
    responses.add(
        responses.GET,
        f"{BASE}/economic-events/filter",
        json={
            "meta": {"returned": 1, "next_cursor": "CURSOR1"},
            "data": [{"occurrence_id": 1}],
        },
        status=200,
    )
    responses.add(
        responses.GET,
        f"{BASE}/economic-events/filter",
        json={
            "meta": {"returned": 1, "next_cursor": None},
            "data": [{"occurrence_id": 2}],
        },
        status=200,
    )
    rows = client.fetch_all_events(date="today", lang="en")
    assert [r["occurrence_id"] for r in rows] == [1, 2]
    assert responses.calls[1].request.params["cursor"] == "CURSOR1"


@responses.activate
def test_event_history(client: EconomicCalendarClient) -> None:
    responses.add(
        responses.GET,
        f"{BASE}/economic-events/1057/history",
        json={"meta": {"event_id": 1057}, "data": []},
        status=200,
    )
    body = client.event_history(1057, released_only=True, limit=12)
    assert body["meta"]["event_id"] == 1057
    assert responses.calls[0].request.params["released_only"] == "true"


@responses.activate
def test_forbidden_raises(client: EconomicCalendarClient) -> None:
    responses.add(
        responses.GET,
        f"{BASE}/economic-events/filter",
        json={"detail": "Your plan allows only English language"},
        status=403,
    )
    with pytest.raises(ForbiddenError) as exc:
        client.filter_events(date="today", lang="de")
    assert exc.value.status_code == 403


@responses.activate
def test_bad_request_raises(client: EconomicCalendarClient) -> None:
    responses.add(
        responses.GET,
        f"{BASE}/economic-events/filter",
        json={"detail": "Invalid cursor"},
        status=400,
    )
    with pytest.raises(BadRequestError):
        client.filter_events(date="today", cursor="bad")


@responses.activate
def test_stream_events(client: EconomicCalendarClient) -> None:
    payload = (
        json.dumps({"occurrence_id": 1, "short_name": "NFP"})
        + "\n"
        + json.dumps({"occurrence_id": 2, "short_name": "CPI"})
        + "\n"
    )
    responses.add(
        responses.GET,
        f"{BASE}/economic-events/stream",
        body=payload,
        status=200,
        content_type="application/x-ndjson",
    )
    rows = list(client.stream_events("2026-08-01", "2026-08-07"))
    assert [r["short_name"] for r in rows] == ["NFP", "CPI"]


def test_utils() -> None:
    assert surprise(10, 8) == 2
    assert surprise_pct(10, 8) == 25.0
    assert surprise(None, 1) is None

    rows = [
        {"occurrence_time": "2026-08-01T10:00:00+00:00", "event_id": 1, "lang": "en"},
        {"occurrence_time": "2026-08-01T10:00:00+00:00", "event_id": 1, "lang": "de"},
        {"occurrence_time": "2026-08-02T10:00:00+00:00", "event_id": 2, "lang": "en"},
    ]
    assert len(dedupe_multilang(rows)) == 2
    by_day = group_by_day(rows)
    assert list(by_day.keys()) == ["2026-08-01", "2026-08-02"]
