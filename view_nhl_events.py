#!/usr/bin/env python3
"""
View and parse NHL events from the scraper output.
"""

import json
from datetime import datetime
from typing import Dict, Any


def parse_event(event: Dict[str, Any]) -> Dict[str, Any]:
    """Parse event data into readable format."""

    # Parse start time
    start_time_str = event.get('startTime', '')
    try:
        start_time = datetime.fromisoformat(start_time_str.replace('Z', '+00:00'))
        formatted_time = start_time.strftime('%Y-%m-%d %H:%M %Z')
    except:
        formatted_time = start_time_str

    # Extract markets/odds
    markets = []
    for market_group in event.get('marketGroups', []):
        for market in market_group.get('markets', []):
            market_name = market.get('name', 'Unknown')
            selections = []
            for selection in market.get('selections', []):
                selections.append({
                    'name': selection.get('name', ''),
                    'odds': selection.get('displayOdds', {}).get('decimal', 'N/A')
                })
            markets.append({
                'type': market_name,
                'selections': selections
            })

    return {
        'id': event.get('id'),
        'name': event.get('name'),
        'start_time': formatted_time,
        'status': event.get('status'),
        'live': event.get('liveNow', False),
        'sport_id': event.get('sportId'),
        'competition': event.get('competitionDrilldownTagId'),
        'markets': markets
    }


def display_events():
    """Load and display NHL events."""

    print("=" * 80)
    print("NHL EVENTS - PARSED DATA")
    print("=" * 80)

    try:
        with open('nhl_test_events.json', 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        print("\n✗ nhl_test_events.json not found!")
        print("Run 'python3 nhl_scraper.py' first to fetch events.")
        return

    # Extract all events from timeBandEvents
    all_events = []
    if 'data' in data and 'timeBandEvents' in data['data']:
        for time_band in data['data']['timeBandEvents']:
            band_type = time_band.get('type', 'Unknown')
            events = time_band.get('events', [])

            if events:
                print(f"\n{'=' * 80}")
                print(f"{band_type} ({len(events)} events)")
                print('=' * 80)

                for event in events:
                    parsed = parse_event(event)
                    all_events.append(parsed)

                    print(f"\n📅 {parsed['name']}")
                    print(f"   ID: {parsed['id']}")
                    print(f"   Time: {parsed['start_time']}")
                    print(f"   Status: {parsed['status']} {'🔴 LIVE' if parsed['live'] else ''}")

                    # Show first market with odds
                    if parsed['markets']:
                        first_market = parsed['markets'][0]
                        print(f"   Market: {first_market['type']}")
                        for selection in first_market['selections'][:3]:  # Show first 3
                            print(f"      {selection['name']}: {selection['odds']}")
                        if len(parsed['markets']) > 1:
                            print(f"   ... and {len(parsed['markets']) - 1} more markets")

    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total events found: {len(all_events)}")

    # Count by competition
    competitions = {}
    for event in all_events:
        comp_id = event['competition']
        competitions[comp_id] = competitions.get(comp_id, 0) + 1

    print(f"Competitions: {len(competitions)}")

    # Count live vs upcoming
    live_count = sum(1 for e in all_events if e['live'])
    print(f"Live events: {live_count}")
    print(f"Upcoming events: {len(all_events) - live_count}")

    # Save parsed events
    with open('nhl_parsed_events.json', 'w') as f:
        json.dump(all_events, f, indent=2)

    print(f"\n✓ Parsed events saved to: nhl_parsed_events.json")


if __name__ == '__main__':
    display_events()
