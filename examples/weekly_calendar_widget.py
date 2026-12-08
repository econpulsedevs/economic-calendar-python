#!/usr/bin/env python3
"""Minimal weekly calendar module: metadata + week fetch + day grouping.

Copy/adapt this pattern into a dashboard or broker widget.
Product site: https://economic-calendar.net/
"""

from __future__ import annotations

import argparse
import os
import sys
from collections import defaultdict

from economic_calendar import EconomicCalendarClient


MAJOR = [5, 4, 72, 17, 35]  # US, UK, Euro Zone, Germany, Japan


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-key", default=os.environ.get("RAPIDAPI_KEY"))
    args = parser.parse_args()
    if not args.api_key:
        print("Set RAPIDAPI_KEY (see https://economic-calendar.net/docs/)", file=sys.stderr)
        return 1

    with EconomicCalendarClient(api_key=args.api_key) as client:
        langs = client.langs_list()
        countries = client.countries_list(lang="en")
        week = client.filter_events(
            date="current_week",
            country_id=MAJOR,
            importance=["high", "medium"],
            lang="en",
        )

    print(f"Languages available: {len(langs)}")
    print(
        "Major countries:",
        ", ".join(countries[str(i)]["name"] for i in MAJOR if str(i) in countries),
    )
    print()

    by_day = defaultdict(list)
    for row in week.get("data") or []:
        by_day[str(row["occurrence_time"])[:10]].append(row)

    for day in sorted(by_day):
        print(f"## {day}")
        for row in sorted(by_day[day], key=lambda r: r.get("occurrence_time") or ""):
            flag = "●" if row.get("importance") == "high" else "○"
            print(
                f"  {flag} {str(row.get('occurrence_time'))[11:16]} "
                f"{(row.get('currency') or ''):3} {row.get('short_name')}"
            )
        print()

    print("Embed docs: https://economic-calendar.net/docs/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
