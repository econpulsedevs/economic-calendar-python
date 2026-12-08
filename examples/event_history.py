#!/usr/bin/env python3
"""Filter yesterday's high-impact USD events, then fetch release history for the first series.

Useful for charting actual vs forecast over time.
"""

from __future__ import annotations

import argparse
import os
import sys

from economic_calendar import EconomicCalendarClient, surprise, surprise_pct


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-key", default=os.environ.get("RAPIDAPI_KEY"))
    parser.add_argument("--limit", type=int, default=12)
    args = parser.parse_args()
    if not args.api_key:
        print("Set RAPIDAPI_KEY or pass --api-key", file=sys.stderr)
        return 1

    with EconomicCalendarClient(api_key=args.api_key) as client:
        filt = client.filter_events(
            date="yesterday",
            currency="USD",
            importance="high",
            lang="en",
        )
        data = filt.get("data") or []
        if not data:
            print("No high-impact USD events yesterday.")
            return 0

        event = data[0]
        event_id = event["event_id"]
        print(
            f"Series: {event.get('short_name')} (event_id={event_id}) "
            f"country={event.get('country_name')}"
        )

        hist = client.event_history(
            event_id,
            lang="en",
            limit=args.limit,
            released_only=True,
        )

    print(f"History returned: {(hist.get('meta') or {}).get('returned')}")
    print("-" * 60)
    # Reverse for chronological chart order (API returns newest first).
    for row in reversed(hist.get("data") or []):
        s = surprise(row.get("actual"), row.get("forecast"))
        sp = surprise_pct(row.get("actual"), row.get("forecast"))
        sp_txt = f"{sp:+.1f}%" if sp is not None else "n/a"
        print(
            f"{row.get('date')}  actual={row.get('actual')}  "
            f"forecast={row.get('forecast')}  surprise={s} ({sp_txt})"
        )
    print()
    print("Docs: https://economic-calendar.net/docs/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
