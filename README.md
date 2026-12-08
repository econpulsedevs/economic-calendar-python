# Python Economic Calendar Client

Python client for the [EconPulse Economic Calendar API](https://economic-calendar.net/) — multilingual macro events (NFP, CPI, GDP, rates) with `actual` / `forecast` / `previous`, importance levels, and cursor pagination.

| | |
|---|---|
| **Product** | [economic-calendar.net](https://economic-calendar.net/) |
| **API docs** | [economic-calendar.net/docs](https://economic-calendar.net/docs/) |
| **RapidAPI** | [Multilingual Economic Calendar API by TrueData](https://rapidapi.com/siavashmoh/api/multilingual-economic-calendar-api-by-truedata) |

> This client targets the **general / multilingual** calendar (dashboards, research, i18n widgets) — not the trader-only product under `/economic-events/trader/`.

---

## Why this package?

- Methods for filter, history, cursor pagination, export, and NDJSON stream endpoints
- Sends the RapidAPI headers for you
- Separate exception classes for HTTP 400 / 401 / 403 / 404 / 429
- Small helpers: surprise, day grouping, multi-language dedupe
- Runnable examples (need your own RapidAPI key)

The unit tests use mocked HTTP responses; they do not call the live API.

---

## Install

```bash
pip install -e .

# or from GitHub:
# pip install git+https://github.com/econpulsedevs/economic-calendar-python.git
```

Dev / tests:

```bash
pip install -e ".[dev]"
pytest
```

---

## Quick start

1. Subscribe on [RapidAPI](https://rapidapi.com/siavashmoh/api/multilingual-economic-calendar-api-by-truedata) and copy your key (see the site for current plans).
2. Set the environment variable:

```bash
export RAPIDAPI_KEY="your-rapidapi-key"
```

3. Fetch today's high-impact USD/EUR events:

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

CLI sample:

```bash
python examples/today_high_impact.py
python examples/paginate_week.py
python examples/event_history.py
python examples/weekly_calendar_widget.py
```

---

## Authentication

This client calls the API through RapidAPI.

```python
from economic_calendar import EconomicCalendarClient

client = EconomicCalendarClient(
    api_key="YOUR_RAPIDAPI_KEY",
    # host defaults to multilingual-economic-calendar-api-by-truedata.p.rapidapi.com
)
```

Sends:

- `X-RapidAPI-Key`
- `X-RapidAPI-Host`

Optional override via env: `RAPIDAPI_HOST`.

---

## API surface

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `ping()` | `GET /ping` | Health check |
| `langs_list()` | `GET /langs-list` | Language codes |
| `countries_list(lang)` | `GET /countries-list` | Country ID map |
| `filter_events(...)` | `GET /economic-events/filter` | Main calendar query |
| `iter_events(...)` / `fetch_all_events(...)` | same + cursor loop | Full result sets |
| `event_history(event_id, ...)` | `GET /economic-events/{id}/history` | Release history |
| `export()` | `POST /economic-events/export` | Export job (higher plans only, per the docs) |
| `stream_events(from, to)` | `GET /economic-events/stream` | NDJSON stream (higher plans only, per the docs) |

### Filter parameters

| Param | Examples |
|-------|----------|
| `date` | `today`, `yesterday`, `current_week`, `previous_week`, `next_week`, `YYYY-MM-DD` |
| `date_from` / `date_to` | `2026-08-01` … `2026-08-31` |
| `country_id` | `5` or `[5, 4, 72]` (US, UK, Euro Zone) |
| `currency` | `"USD"` or `["USD", "EUR"]` |
| `importance` | `"high"` or `["high", "medium"]` |
| `lang` | `"en"` or `["en", "de", "tr"]` (plan-gated) |
| `cursor` | value from `meta.next_cursor` |

When `date` is set, it **overrides** `date_from` / `date_to`.

---

## Pagination

```python
rows = client.fetch_all_events(
    date_from="2026-01-01",
    date_to="2026-03-31",
    importance="high",
    lang="en",
)
```

Or iterate lazily (one page is fetched at a time):

```python
for event in client.iter_events(date="current_week", currency="USD", lang="en"):
    print(event["short_name"])
```

Keep filters identical across pages; never invent cursors client-side.

---

## History + surprise helpers

```python
from economic_calendar import surprise, surprise_pct

hist = client.event_history(1057, released_only=True, limit=24)
for row in reversed(hist["data"]):
    print(row["date"], surprise(row["actual"], row["forecast"]))
```

---

## Example country IDs

Taken from the API docs; may change.

| ID | Country |
|----|---------|
| 5 | United States |
| 4 | United Kingdom |
| 72 | Euro Zone |
| 17 | Germany |
| 35 | Japan |
| 6 | Canada |
| 25 | Australia |
| 37 | China |

Always resolve live names via `countries_list()` in production.

---

## Error handling

```python
from economic_calendar import EconomicCalendarClient, ForbiddenError, BadRequestError

client = EconomicCalendarClient(api_key="...")

try:
    client.filter_events(date="today", lang="de")
except ForbiddenError as e:
    print("Plan does not allow this language:", e.message)
except BadRequestError as e:
    print("Bad request:", e.message)
```

---

## Project layout

```text
src/economic_calendar/   # installable package
examples/                # runnable sample apps
tests/                   # mocked unit tests
```

---

## Brand & attribution

Built for developers integrating **[EconPulse](https://economic-calendar.net/)** — Economic Calendar API for Forex, fintech dashboards, and research tools.

- Site: https://economic-calendar.net/
- Docs: https://economic-calendar.net/docs/
- Forex guide: https://economic-calendar.net/forex-economic-calendar-api/

Economic data is informational only and is **not** investment advice.

---

## License

MIT — see [LICENSE](LICENSE).
