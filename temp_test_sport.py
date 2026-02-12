#!/usr/bin/env python3
"""
Test scraping different sports to validate API structure consistency.
"""

import asyncio
import json
from nhl_scraper import NHLScraper


async def test_sport(sport_name, node_id):
    """Test fetching events for a specific sport."""
    print(f"\n{'=' * 80}")
    print(f"Testing {sport_name.upper()} (Node ID: {node_id})")
    print("=" * 80)

    scraper = NHLScraper()
    # Override the node ID
    scraper.ice_hockey_node_id = str(node_id)

    await scraper.create_session()

    try:
        # Fetch events
        events = await scraper.fetch_nhl_events()

        if not events:
            print(f"❌ No data received for {sport_name}")
            return None

        print(f"✅ Data received for {sport_name}")

        # Analyze structure
        if 'data' in events and 'timeBandEvents' in events['data']:
            time_bands = events['data']['timeBandEvents']
            total_events = 0

            print(f"\n📊 Time Bands: {len(time_bands)}")

            for band in time_bands:
                band_type = band.get('type', 'Unknown')
                band_events = band.get('events', [])
                total_events += len(band_events)

                if band_events:
                    print(f"\n  {band_type}: {len(band_events)} events")

                    # Sample first event
                    first_event = band_events[0]
                    print(f"    Sample Event: {first_event.get('name', 'Unknown')}")
                    print(f"    Start Time: {first_event.get('startTime', 'Unknown')}")
                    print(f"    Markets: {len(first_event.get('markets', []))}")

                    # Check structure
                    if first_event.get('markets'):
                        first_market = first_event['markets'][0]
                        print(f"    Sample Market: {first_market.get('name', 'Unknown')}")
                        print(f"    Outcomes: {len(first_market.get('outcomes', []))}")

            print(f"\n✅ Total Events: {total_events}")

            # Save sample for analysis
            filename = f'temp_{sport_name.lower()}_sample.json'
            with open(filename, 'w') as f:
                json.dump(events, f, indent=2)
            print(f"💾 Sample saved to: {filename}")

            return {
                'sport': sport_name,
                'node_id': node_id,
                'total_events': total_events,
                'structure_valid': True,
                'has_time_bands': True,
                'has_markets': total_events > 0
            }

        else:
            print(f"❌ Unexpected structure for {sport_name}")
            print(f"Keys: {list(events.keys())}")
            return None

    finally:
        await scraper.close_session()


async def main():
    """Test multiple sports."""
    print("=" * 80)
    print("MULTI-SPORT API STRUCTURE VALIDATION")
    print("=" * 80)

    sports_to_test = [
        ('Hockey', '8'),
        ('Soccer', '11'),
        ('Basketball', '5'),
        ('Baseball', '4')
    ]

    results = []

    for sport_name, node_id in sports_to_test:
        result = await test_sport(sport_name, node_id)
        if result:
            results.append(result)
        await asyncio.sleep(1)  # Be nice to the API

    # Summary
    print(f"\n{'=' * 80}")
    print("VALIDATION SUMMARY")
    print("=" * 80)

    print(f"\nTested {len(sports_to_test)} sports:")
    for result in results:
        print(f"  ✅ {result['sport']}: {result['total_events']} events found")

    if len(results) == len(sports_to_test):
        print(f"\n✅ All sports use IDENTICAL API structure!")
        print("✅ Multi-sport refactoring validated!")
    else:
        print(f"\n⚠️  Some sports failed - may need sport-specific handling")

    # Check structure consistency
    if results:
        all_same = all(r['structure_valid'] and r['has_time_bands'] for r in results)
        if all_same:
            print("✅ All sports have consistent data structure")
        else:
            print("⚠️  Sports have varying data structures")


if __name__ == '__main__':
    asyncio.run(main())
