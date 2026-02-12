#!/usr/bin/env python3
"""
Compare sports odds between two scraping runs to detect changes.
Refactored from compare_hockey_odds.py to support all sports.
"""

import json
import sys
from datetime import datetime
from typing import Dict, Any, List, Tuple


class OddsComparator:
    """Compare hockey odds data between two time periods."""

    def __init__(self, old_data: Dict, new_data: Dict):
        self.old_data = old_data
        self.new_data = new_data
        self.changes = {
            'new_events': [],
            'removed_events': [],
            'odds_changes': [],
            'market_changes': []
        }

    def get_event_dict(self, data: Dict) -> Dict[str, Dict]:
        """Convert event list to dict keyed by event ID."""
        events = {}
        for event in data.get('all_events', []):
            events[str(event['id'])] = event
        return events

    def compare_odds(self, old_selection: Dict, new_selection: Dict,
                    event_name: str, market_name: str) -> List[Dict]:
        """Compare odds for a specific selection."""
        changes = []

        old_decimal = old_selection.get('decimal', 'N/A')
        new_decimal = new_selection.get('decimal', 'N/A')

        if old_decimal != new_decimal and old_decimal != 'N/A' and new_decimal != 'N/A':
            change_pct = ((new_decimal - old_decimal) / old_decimal * 100) if old_decimal > 0 else 0
            changes.append({
                'event': event_name,
                'market': market_name,
                'selection': new_selection['name'],
                'old_decimal': old_decimal,
                'new_decimal': new_decimal,
                'change_pct': change_pct,
                'old_american': old_selection.get('american', 'N/A'),
                'new_american': new_selection.get('american', 'N/A')
            })

        return changes

    def compare_markets(self, old_markets: List[Dict], new_markets: List[Dict],
                       event_name: str) -> Tuple[List[Dict], List[Dict]]:
        """Compare markets between old and new event."""
        odds_changes = []
        market_changes = []

        # Create market lookup by name
        old_markets_dict = {m['name']: m for m in old_markets}
        new_markets_dict = {m['name']: m for m in new_markets}

        # Check for new or removed markets
        old_market_names = set(old_markets_dict.keys())
        new_market_names = set(new_markets_dict.keys())

        added_markets = new_market_names - old_market_names
        removed_markets = old_market_names - new_market_names

        if added_markets:
            market_changes.append({
                'event': event_name,
                'type': 'added',
                'markets': list(added_markets)
            })

        if removed_markets:
            market_changes.append({
                'event': event_name,
                'type': 'removed',
                'markets': list(removed_markets)
            })

        # Compare odds in common markets
        common_markets = old_market_names & new_market_names
        for market_name in common_markets:
            old_market = old_markets_dict[market_name]
            new_market = new_markets_dict[market_name]

            # Create selection lookup by name
            old_sels = {s['name']: s for s in old_market.get('selections', [])}
            new_sels = {s['name']: s for s in new_market.get('selections', [])}

            # Compare odds for common selections
            for sel_name in set(old_sels.keys()) & set(new_sels.keys()):
                changes = self.compare_odds(
                    old_sels[sel_name],
                    new_sels[sel_name],
                    event_name,
                    market_name
                )
                odds_changes.extend(changes)

        return odds_changes, market_changes

    def compare(self):
        """Run full comparison."""
        old_events = self.get_event_dict(self.old_data)
        new_events = self.get_event_dict(self.new_data)

        old_event_ids = set(old_events.keys())
        new_event_ids = set(new_events.keys())

        # Find new and removed events
        new_event_ids_only = new_event_ids - old_event_ids
        removed_event_ids = old_event_ids - new_event_ids
        common_event_ids = old_event_ids & new_event_ids

        # Process new events
        for event_id in new_event_ids_only:
            event = new_events[event_id]
            self.changes['new_events'].append({
                'id': event_id,
                'name': event['name'],
                'start_time': event['start_time'],
                'competition': event['competition'],
                'markets': event['market_count']
            })

        # Process removed events
        for event_id in removed_event_ids:
            event = old_events[event_id]
            self.changes['removed_events'].append({
                'id': event_id,
                'name': event['name'],
                'start_time': event['start_time'],
                'competition': event['competition']
            })

        # Compare common events
        for event_id in common_event_ids:
            old_event = old_events[event_id]
            new_event = new_events[event_id]

            odds_changes, market_changes = self.compare_markets(
                old_event.get('markets', []),
                new_event.get('markets', []),
                new_event['name']
            )

            self.changes['odds_changes'].extend(odds_changes)
            self.changes['market_changes'].extend(market_changes)

        return self.changes

    def display_changes(self):
        """Display comparison results."""
        print("\n" + "=" * 80)
        print("HOCKEY ODDS COMPARISON REPORT")
        print("=" * 80)
        print(f"\nOld Data: {self.old_data.get('generated_at', 'Unknown')}")
        print(f"New Data: {self.new_data.get('generated_at', 'Unknown')}")

        # New events
        if self.changes['new_events']:
            print(f"\n{'=' * 80}")
            print(f"NEW EVENTS ({len(self.changes['new_events'])})")
            print("=" * 80)
            for event in self.changes['new_events']:
                print(f"\n✅ {event['name']}")
                print(f"   📅 {event['start_time']}")
                print(f"   🏆 {event['competition']}")
                print(f"   📊 {event['markets']} markets available")
        else:
            print(f"\n✓ No new events")

        # Removed events
        if self.changes['removed_events']:
            print(f"\n{'=' * 80}")
            print(f"REMOVED EVENTS ({len(self.changes['removed_events'])})")
            print("=" * 80)
            for event in self.changes['removed_events']:
                print(f"\n❌ {event['name']}")
                print(f"   📅 {event['start_time']}")
                print(f"   🏆 {event['competition']}")
        else:
            print(f"\n✓ No removed events")

        # Market changes
        if self.changes['market_changes']:
            print(f"\n{'=' * 80}")
            print(f"MARKET CHANGES ({len(self.changes['market_changes'])})")
            print("=" * 80)
            for change in self.changes['market_changes']:
                symbol = "➕" if change['type'] == 'added' else "➖"
                print(f"\n{symbol} {change['event']}")
                print(f"   {change['type'].upper()}: {', '.join(change['markets'])}")
        else:
            print(f"\n✓ No market structure changes")

        # Odds changes
        if self.changes['odds_changes']:
            print(f"\n{'=' * 80}")
            print(f"ODDS CHANGES ({len(self.changes['odds_changes'])})")
            print("=" * 80)

            # Group by event
            events_with_changes = {}
            for change in self.changes['odds_changes']:
                event_name = change['event']
                if event_name not in events_with_changes:
                    events_with_changes[event_name] = []
                events_with_changes[event_name].append(change)

            for event_name, changes in events_with_changes.items():
                print(f"\n🔄 {event_name}")
                for change in changes:
                    direction = "📈" if change['new_decimal'] > change['old_decimal'] else "📉"
                    print(f"   {direction} {change['market']} - {change['selection']}")
                    print(f"      Old: {change['old_decimal']} ({change['old_american']})")
                    print(f"      New: {change['new_decimal']} ({change['new_american']})")
                    print(f"      Change: {change['change_pct']:+.2f}%")
        else:
            print(f"\n✓ No odds changes detected")

        # Summary
        print(f"\n{'=' * 80}")
        print("SUMMARY")
        print("=" * 80)
        print(f"  New Events: {len(self.changes['new_events'])}")
        print(f"  Removed Events: {len(self.changes['removed_events'])}")
        print(f"  Market Changes: {len(self.changes['market_changes'])}")
        print(f"  Odds Changes: {len(self.changes['odds_changes'])}")


def main():
    if len(sys.argv) < 3:
        print("Usage: python3 comparator.py <old_file.json> <new_file.json>")
        print("\nExample:")
        print("  python3 comparator.py data/hockey/backups/hockey_2024-02-10.json data/hockey/current/hockey.json")
        print("  python3 comparator.py soccer_old.json soccer_new.json")
        sys.exit(1)

    old_file = sys.argv[1]
    new_file = sys.argv[2]

    try:
        with open(old_file, 'r') as f:
            old_data = json.load(f)
    except FileNotFoundError:
        print(f"Error: File not found: {old_file}")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in {old_file}")
        sys.exit(1)

    try:
        with open(new_file, 'r') as f:
            new_data = json.load(f)
    except FileNotFoundError:
        print(f"Error: File not found: {new_file}")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in {new_file}")
        sys.exit(1)

    comparator = OddsComparator(old_data, new_data)
    comparator.compare()
    comparator.display_changes()

    # Save comparison report
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = f'hockey_odds_comparison_{timestamp}.json'
    with open(report_file, 'w') as f:
        json.dump(comparator.changes, f, indent=2)

    print(f"\n📄 Detailed comparison saved to: {report_file}")


if __name__ == '__main__':
    main()
