#!/usr/bin/env python3
"""
Display module for formatted output of events and odds.
Extracted from scrape_hockey_odds.py
"""

from typing import Dict, Any, List


class EventDisplay:
    """Display events and odds in formatted output."""

    @staticmethod
    def display_event(event: Dict[str, Any], index: int = None):
        """
        Display a single event with all odds.

        Args:
            event: Parsed event data
            index: Optional event number for display
        """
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

    @staticmethod
    def display_summary(processor):
        """
        Display summary statistics.

        Args:
            processor: DataProcessor instance with processed events
        """
        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)

        summary = processor.get_summary()

        print(f"\nTotal Events: {summary['total_events']}")

        # Count by time band
        print(f"\nEvents by Time Band:")
        for band, count in summary['events_by_band'].items():
            print(f"  {band}: {count} events")

        # Count by competition
        print(f"\nEvents by Competition:")
        for comp, count in sorted(summary['competitions'].items(), key=lambda x: -x[1]):
            print(f"  {comp}: {count} events")

        # Live vs upcoming
        print(f"\n🔴 Live Events: {summary['live_events']}")
        print(f"⚪ Upcoming Events: {summary['upcoming_events']}")

        # Total markets
        print(f"\n📊 Total Betting Markets: {summary['total_markets']}")
        print(f"📊 Average Markets per Event: {summary['avg_markets_per_event']:.1f}")

    @staticmethod
    def generate_text_report(processor) -> str:
        """
        Generate text report of all events.

        Args:
            processor: DataProcessor instance

        Returns:
            Formatted text report
        """
        from datetime import datetime

        lines = []

        lines.append("=" * 80)
        lines.append(f"{processor.sport_name.upper()} ODDS REPORT")
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 80)

        for band_type, events in processor.events_by_band.items():
            lines.append(f"\n\n{'=' * 80}")
            lines.append(f"{band_type} ({len(events)} events)")
            lines.append('=' * 80)

            for i, event in enumerate(events, 1):
                lines.append(f"\n[{i}] {event['name']}")
                lines.append(f"    Time: {event['day_of_week']} {event['start_time']}")
                lines.append(f"    Competition: {event['competition']}")
                lines.append(f"    Status: {event['status']}")

                if event['markets']:
                    lines.append(f"    Markets ({event['market_count']}):")
                    for market in event['markets']:
                        lines.append(f"      - {market['name']}")
                        for selection in market['selections']:
                            lines.append(
                                f"          {selection['name']}: "
                                f"{selection['decimal']} ({selection['american']})"
                            )

        return "\n".join(lines)
