# Python Economic Calendar Client

Python client for the [EconPulse Economic Calendar API](https://economic-calendar.net/): macro events (NFP, CPI, GDP, rates) with `actual` / `forecast` / `previous`, importance levels, 23+ languages, and cursor pagination.

| | |
|---|---|
| **Product** | [economic-calendar.net](https://economic-calendar.net/) |
| **API docs** | [economic-calendar.net/docs](https://economic-calendar.net/docs/) |
| **Get an API key** | [RapidAPI](https://rapidapi.com/siavashmoh/api/multilingual-economic-calendar-api-by-truedata) |

## Install

From PyPI:

```bash
pip install economic-calendar
```

From GitHub:

```bash
pip install git+https://github.com/econpulsedevs/economic-calendar-python.git
```

## Quick start

```bash
export RAPIDAPI_KEY="your-rapidapi-key"
```

```python
from economic_calendar import EconomicCalendarClient

client = EconomicCalendarClient()  # reads RAPIDAPI_KEY

page = client.filter_events(
    date="today",
    currency=["USD", "EUR"],
    importance="high",
    lang="en",
)

for event in page["data"]:
    print(
        event["occurrence_time"],
        event["currency"],
        event["short_name"],
        event["actual"],
        event["forecast"],
    )
```

Or pass the key directly: `EconomicCalendarClient(api_key="...")`.

## Filters

| Parameter | Examples |
|-----------|----------|
| `date` | `today`, `yesterday`, `current_week`, `previous_week`, `next_week`, `"2026-08-19"` |
| `date_from` / `date_to` | `"2026-08-01"` / `"2026-08-31"` |
| `country_id` | `5` or `[5, 4, 72]` (see `countries_list()` for IDs) |
| `currency` | `"USD"` or `["USD", "EUR"]` |
| `importance` | `"high"` or `["high", "medium"]` |
| `lang` | `"en"` or `["en", "de"]` (languages available depend on your plan) |

If `date` is set, `date_from` / `date_to` are ignored.

Results are sorted newest first.

## Get all pages

```python
rows = client.fetch_all_events(
    date_from="2026-01-01",
    date_to="2026-03-31",
    importance="high",
    lang="en",
)
```

Or iterate one page at a time:

```python
for event in client.iter_events(date="current_week", currency="USD", lang="en"):
    print(event["short_name"])
```

Keep the filters the same across pages.

## Release history

```python
from economic_calendar import surprise, surprise_pct

hist = client.event_history(1057, released_only=True, limit=24)
for row in reversed(hist["data"]):  # oldest first
    print(row["date"], row["actual"], row["forecast"], surprise(row["actual"], row["forecast"]))
```

`event_id` comes from the rows returned by `filter_events`.

## Methods

| Method | Endpoint |
|--------|----------|
| `ping()` | `GET /ping` |
| `langs_list()` | `GET /langs-list` |
| `countries_list(lang)` | `GET /countries-list` |
| `filter_events(...)` | `GET /economic-events/filter` |
| `fetch_all_events(...)` / `iter_events(...)` | `GET /economic-events/filter`, follows cursors |
| `event_history(event_id, ...)` | `GET /economic-events/{id}/history` |
| `export()` | `POST /economic-events/export` (higher plans only) |
| `stream_events(date_from, date_to)` | `GET /economic-events/stream` (higher plans only) |

Helpers: `surprise`, `surprise_pct`, `group_by_day`, `dedupe_multilang`.

## Errors

```python
from economic_calendar import ForbiddenError, BadRequestError

try:
    client.filter_events(date="today", lang="de")
except ForbiddenError as e:
    print("Not allowed on your plan:", e.message)
except BadRequestError as e:
    print("Bad request:", e.message)
```

Also available: `AuthenticationError` (401), `NotFoundError` (404), `RateLimitError` (429), `APIError` (other).

## Examples

```bash
python examples/today_high_impact.py
python examples/paginate_week.py
python examples/event_history.py
python examples/weekly_calendar_widget.py
```

## License

MIT. Economic data is informational only and is not investment advice.
