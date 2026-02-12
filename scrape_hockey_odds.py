#!/usr/bin/env python3
"""
Hockey Odds Scraper - Fetches and displays all hockey games with odds.
"""

import asyncio
import json
from datetime import datetime
from typing import Dict, Any, List
from nhl_scraper import NHLScraper


class HockeyOddsDisplay:
    """Display hockey events with odds in structured format."""

    def __init__(self):
        self.events_by_band = {}
        self.all_events = []

    def parse_odds(self, selection: Dict[str, Any]) -> Dict[str, Any]:
        """Parse odds from selection/outcome."""
        # Odds are in the 'prices' array
        prices = selection.get('prices', [])
        decimal_odds = 'N/A'
        fractional = 'N/A'
        american = 'N/A'

        if prices:
            price = prices[0]  # Take first price (usually the current one)
            decimal_odds = price.get('decimal', 'N/A')

            # Convert decimal to American if we have it
            if isinstance(decimal_odds, (int, float)) and decimal_odds > 1.0:
                if decimal_odds >= 2.0:
                    american = f"+{int((decimal_odds - 1) * 100)}"
                else:
                    american = f"-{int(100 / (decimal_odds - 1))}"

                # Fractional from numerator/denominator
                num = price.get('numerator')
                denom = price.get('denominator')
                if num and denom:
                    fractional = f"{num}/{denom}"

        return {
            'name': selection.get('name', 'Unknown'),
            'decimal': decimal_odds,
            'american': american,
            'fractional': fractional,
            'status': selection.get('status', 'ACTIVE')
        }

    def parse_market(self, market: Dict[str, Any]) -> Dict[str, Any]:
        """Parse betting market."""
        selections = []
        # They're called 'outcomes' not 'selections' in this API
        for selection in market.get('outcomes', []):
            selections.append(self.parse_odds(selection))

        return {
            'name': market.get('name', 'Unknown Market'),
            'type': market.get('type', ''),
            'status': market.get('status', 'ACTIVE'),
            'selections': selections
        }

    def parse_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Parse event with all markets and odds."""
        # Parse start time
        start_time_str = event.get('startTime', '')
        try:
            start_time = datetime.fromisoformat(start_time_str.replace('Z', '+00:00'))
            formatted_time = start_time.strftime('%Y-%m-%d %H:%M')
            day_of_week = start_time.strftime('%A')
        except:
            formatted_time = start_time_str
            day_of_week = ''

        # Parse all markets (they're directly in the event, not in groups)
        markets = []
        event_markets = event.get('markets', [])
        for market in event_markets:
            markets.append(self.parse_market(market))

        # Get competition info
        competition_name = event.get('competitionName', 'Unknown')

        return {
            'id': event.get('id'),
            'name': event.get('name', 'Unknown vs Unknown'),
            'start_time': formatted_time,
            'day_of_week': day_of_week,
            'status': event.get('status'),
            'live': event.get('liveNow', False),
            'competition': competition_name,
            'competition_id': event.get('competitionDrilldownTagId'),
            'markets': markets,
            'market_count': len(markets),
            'cashout_available': event.get('cashoutAvailable', False)
        }

    def process_events(self, data: Dict[str, Any]):
        """Process all events from API response."""
        if 'data' not in data or 'timeBandEvents' not in data['data']:
            return

        for time_band in data['data']['timeBandEvents']:
            band_type = time_band.get('type', 'Unknown')
            events = time_band.get('events', [])

            if events:
                parsed_events = []
                for event in events:
                    parsed = self.parse_event(event)
                    parsed_events.append(parsed)
                    self.all_events.append(parsed)

                self.events_by_band[band_type] = parsed_events

    def display_event(self, event: Dict[str, Any], index: int = None):
        """Display a single event with all odds."""
        prefix = f"[{index}] " if index else ""

        print(f"\n{'=' * 80}")
        print(f"{prefix}{event['name']}")
        print('=' * 80)

        print(f"📅 {event['day_of_week']} {event['start_time']}")
        print(f"🏆 {event['competition']}")
        print(f"🆔 Event ID: {event['id']}")

        status_emoji = "🔴" if event['live'] else "⚪"
        print(f"{status_emoji} Status: {event['status']}")

        if event['cashout_available']:
            print("💰 Cashout Available")

        # Display markets
        if event['markets']:
            print(f"\n📊 {event['market_count']} Betting Markets Available:")

            for i, market in enumerate(event['markets'], 1):
                print(f"\n  [{i}] {market['name']}")
                print(f"      Type: {market['type']}")

                if market['selections']:
                    print(f"      Odds:")
                    for selection in market['selections']:
                        decimal = selection['decimal']
                        american = selection['american']
                        status = selection['status']

                        status_icon = "✓" if status == "ACTIVE" else "✗"
                        print(f"        {status_icon} {selection['name']:<30} "
                              f"Decimal: {decimal:<8} American: {american}")
        else:
            print("\n⚠️  No odds available yet")

    def display_summary(self):
        """Display summary statistics."""
        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)

        print(f"\nTotal Events: {len(self.all_events)}")

        # Count by time band
        print(f"\nEvents by Time Band:")
        for band, events in self.events_by_band.items():
            print(f"  {band}: {len(events)} events")

        # Count by competition
        competitions = {}
        for event in self.all_events:
            comp = event['competition']
            competitions[comp] = competitions.get(comp, 0) + 1

        print(f"\nEvents by Competition:")
        for comp, count in sorted(competitions.items(), key=lambda x: -x[1]):
            print(f"  {comp}: {count} events")

        # Count live vs upcoming
        live_count = sum(1 for e in self.all_events if e['live'])
        print(f"\n🔴 Live Events: {live_count}")
        print(f"⚪ Upcoming Events: {len(self.all_events) - live_count}")

        # Total markets
        total_markets = sum(e['market_count'] for e in self.all_events)
        avg_markets = total_markets / len(self.all_events) if self.all_events else 0
        print(f"\n📊 Total Betting Markets: {total_markets}")
        print(f"📊 Average Markets per Event: {avg_markets:.1f}")

    def generate_report(self):
        """Generate text report."""
        report_lines = []

        report_lines.append("=" * 80)
        report_lines.append("HOCKEY ODDS REPORT")
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("=" * 80)

        for band_type, events in self.events_by_band.items():
            report_lines.append(f"\n\n{'=' * 80}")
            report_lines.append(f"{band_type} ({len(events)} events)")
            report_lines.append('=' * 80)

            for i, event in enumerate(events, 1):
                report_lines.append(f"\n[{i}] {event['name']}")
                report_lines.append(f"    Time: {event['day_of_week']} {event['start_time']}")
                report_lines.append(f"    Competition: {event['competition']}")
                report_lines.append(f"    Status: {event['status']}")

                if event['markets']:
                    report_lines.append(f"    Markets ({event['market_count']}):")
                    for market in event['markets']:
                        report_lines.append(f"      - {market['name']}")
                        for selection in market['selections']:
                            report_lines.append(
                                f"          {selection['name']}: "
                                f"{selection['decimal']} ({selection['american']})"
                            )

        return "\n".join(report_lines)

    def save_json(self, filename: str):
        """Save all events to JSON."""
        output = {
            'generated_at': datetime.now().isoformat(),
            'total_events': len(self.all_events),
            'events_by_band': {
                band: events for band, events in self.events_by_band.items()
            },
            'all_events': self.all_events
        }

        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)


async def main():
    """Main function to scrape and display hockey odds."""

    print("=" * 80)
    print("HOCKEY ODDS SCRAPER")
    print("=" * 80)
    print("\nFetching hockey events and odds from Espacejeux...\n")

    # Fetch events
    async with NHLScraper() as scraper:
        events_data = await scraper.fetch_nhl_events()

        if not events_data:
            print("✗ Failed to fetch events")
            return

    print("✓ Events fetched successfully\n")

    # Process and display
    display = HockeyOddsDisplay()
    display.process_events(events_data)

    # Display all events with odds
    for band_type, events in display.events_by_band.items():
        print("\n" + "=" * 80)
        print(f"{band_type} - {len(events)} EVENTS")
        print("=" * 80)

        for i, event in enumerate(events, 1):
            display.display_event(event, i)

    # Display summary
    display.display_summary()

    # Save to files
    print("\n" + "=" * 80)
    print("SAVING OUTPUT")
    print("=" * 80)

    # Save JSON
    json_file = 'hockey_odds.json'
    display.save_json(json_file)
    print(f"✓ JSON saved to: {json_file}")

    # Save text report
    report_file = 'hockey_odds_report.txt'
    report = display.generate_report()
    with open(report_file, 'w') as f:
        f.write(report)
    print(f"✓ Text report saved to: {report_file}")

    # Save summary
    summary_file = 'hockey_odds_summary.txt'
    with open(summary_file, 'w') as f:
        f.write("HOCKEY ODDS SUMMARY\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Total Events: {len(display.all_events)}\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

        for band_type, events in display.events_by_band.items():
            f.write(f"\n{band_type} ({len(events)} events):\n")
            f.write("-" * 40 + "\n")
            for event in events:
                f.write(f"  • {event['name']}\n")
                f.write(f"    {event['start_time']} - {event['competition']}\n")
                if event['markets']:
                    f.write(f"    {event['market_count']} markets available\n")

    print(f"✓ Summary saved to: {summary_file}")

    print("\n" + "=" * 80)
    print("✓ COMPLETE!")
    print("=" * 80)


if __name__ == '__main__':
    asyncio.run(main())
