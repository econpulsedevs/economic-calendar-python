#!/usr/bin/env python3
"""Print today's high-impact economic events (USD/EUR).

Requires RAPIDAPI_KEY in the environment (or pass --api-key).
Product site: https://economic-calendar.net/
"""

from __future__ import annotations

import argparse
import os
import sys

from economic_calendar import EconomicCalendarClient


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-key", default=os.environ.get("RAPIDAPI_KEY"))
    parser.add_argument("--lang", default="en")
    args = parser.parse_args()
    if not args.api_key:
        print("Set RAPIDAPI_KEY or pass --api-key", file=sys.stderr)
        print("RapidAPI key required - see https://economic-calendar.net/", file=sys.stderr)
        return 1

    with EconomicCalendarClient(api_key=args.api_key) as client:
        client.ping()
        page = client.filter_events(
            date="today",
            currency=["USD", "EUR"],
            importance="high",
            lang=args.lang,
        )

    meta = page.get("meta") or {}
    print(f"plan={meta.get('plan')} returned={meta.get('returned')} limit={meta.get('limit')}")
    print("-" * 72)
    for event in page.get("data") or []:
        print(
            f"{event.get('occurrence_time')}  "
            f"{(event.get('currency') or '---'):3}  "
            f"{(event.get('importance') or ''):6}  "
            f"{event.get('short_name')}  "
            f"A={event.get('actual')} F={event.get('forecast')} P={event.get('previous')}"
        )
    print()
    print("Powered by EconPulse — https://economic-calendar.net/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
