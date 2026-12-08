#!/usr/bin/env python3
"""Paginate through the current week's high/medium events and count by day.

Docs: https://economic-calendar.net/docs/
"""

from __future__ import annotations

import argparse
import os
import sys

from economic_calendar import EconomicCalendarClient, group_by_day


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-key", default=os.environ.get("RAPIDAPI_KEY"))
    parser.add_argument(
        "--countries",
        default="5,4,72,17,35",
        help="Comma-separated country_id values (US,UK,EU,DE,JP by default)",
    )
    args = parser.parse_args()
    if not args.api_key:
        print("Set RAPIDAPI_KEY or pass --api-key", file=sys.stderr)
        return 1

    with EconomicCalendarClient(api_key=args.api_key) as client:
        rows = client.fetch_all_events(
            date="current_week",
            country_id=args.countries,
            importance=["high", "medium"],
            lang="en",
        )

    by_day = group_by_day(rows)
    print(f"Total events: {len(rows)}")
    for day, items in by_day.items():
        print(f"  {day}: {len(items)}")
    print()
    print("API docs: https://economic-calendar.net/docs/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
