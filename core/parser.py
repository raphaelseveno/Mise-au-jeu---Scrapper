#!/usr/bin/env python3
"""
Event and Odds Parser - Extracted from scrape_hockey_odds.py
Generic parsing logic for all sports.
"""

from datetime import datetime
from typing import Dict, Any, List


class OddsParser:
    """Parse odds from selections/outcomes."""

    @staticmethod
    def parse_selection(selection: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse odds from a selection/outcome.

        Args:
            selection: Raw selection data from API

        Returns:
            Parsed odds information
        """
        prices = selection.get('prices', [])
        decimal_odds = 'N/A'
        american = 'N/A'

        if prices:
            price = prices[0]  # Take first price (current one)
            decimal_odds = price.get('decimal', 'N/A')

            # Convert decimal to American
            if isinstance(decimal_odds, (int, float)) and decimal_odds >= 1.0:
                if decimal_odds >= 2.0:
                    american = f"+{int((decimal_odds - 1) * 100)}"
                elif decimal_odds > 1.0:
                    american = f"-{int(100 / (decimal_odds - 1))}"
                else:
                    american = "N/A"

        return {
            'name': selection.get('name', 'Unknown'),
            'decimal': decimal_odds,
            'american': american,
            'status': selection.get('status', 'ACTIVE')
        }


class MarketParser:
    """Parse betting markets."""

    @staticmethod
    def parse_market(market: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse betting market with all outcomes.

        Args:
            market: Raw market data from API

        Returns:
            Parsed market information
        """
        selections = []
        for outcome in market.get('outcomes', []):
            selections.append(OddsParser.parse_selection(outcome))

        return {
            'name': market.get('name', 'Unknown Market'),
            'type': market.get('type', ''),
            'status': market.get('status', 'ACTIVE'),
            'selections': selections
        }


class EventParser:
    """Parse events with all markets and odds."""

    @staticmethod
    def parse_event(event: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse event with all markets and odds.

        Args:
            event: Raw event data from API

        Returns:
            Parsed event information
        """
        # Parse start time
        start_time_str = event.get('startTime', '')
        try:
            start_time = datetime.fromisoformat(start_time_str.replace('Z', '+00:00'))
            formatted_time = start_time.strftime('%Y-%m-%d %H:%M')
            day_of_week = start_time.strftime('%A')
        except:
            formatted_time = start_time_str
            day_of_week = ''

        # Parse all markets
        markets = []
        for market in event.get('markets', []):
            markets.append(MarketParser.parse_market(market))

        return {
            'id': event.get('id'),
            'name': event.get('name', 'Unknown vs Unknown'),
            'start_time': formatted_time,
            'day_of_week': day_of_week,
            'status': event.get('status'),
            'live': event.get('liveNow', False),
            'competition': event.get('competitionName', 'Unknown'),
            'competition_id': event.get('competitionDrilldownTagId'),
            'markets': markets,
            'market_count': len(markets),
            'cashout_available': event.get('cashoutAvailable', False)
        }


class DataProcessor:
    """Process API responses into structured data."""

    def __init__(self, sport_name: str = "Sport"):
        """
        Initialize data processor.

        Args:
            sport_name: Name of the sport for display purposes
        """
        self.sport_name = sport_name
        self.events_by_band = {}
        self.all_events = []

    def process_events(self, data: Dict[str, Any]):
        """
        Process all events from API response.

        Args:
            data: Raw API response
        """
        if 'data' not in data or 'timeBandEvents' not in data['data']:
            return

        for time_band in data['data']['timeBandEvents']:
            band_type = time_band.get('type', 'Unknown')
            events = time_band.get('events', [])

            if events:
                parsed_events = []
                for event in events:
                    parsed = EventParser.parse_event(event)
                    parsed_events.append(parsed)
                    self.all_events.append(parsed)

                self.events_by_band[band_type] = parsed_events

    def get_summary(self) -> Dict[str, Any]:
        """
        Get summary statistics.

        Returns:
            Summary dictionary
        """
        # Count by competition
        competitions = {}
        for event in self.all_events:
            comp = event['competition']
            competitions[comp] = competitions.get(comp, 0) + 1

        # Count live vs upcoming
        live_count = sum(1 for e in self.all_events if e['live'])

        # Total markets
        total_markets = sum(e['market_count'] for e in self.all_events)
        avg_markets = total_markets / len(self.all_events) if self.all_events else 0

        return {
            'total_events': len(self.all_events),
            'events_by_band': {band: len(events) for band, events in self.events_by_band.items()},
            'competitions': competitions,
            'live_events': live_count,
            'upcoming_events': len(self.all_events) - live_count,
            'total_markets': total_markets,
            'avg_markets_per_event': avg_markets
        }

    def to_json(self) -> Dict[str, Any]:
        """
        Convert to JSON-serializable format.

        Returns:
            Dictionary ready for JSON export
        """
        return {
            'generated_at': datetime.now().isoformat(),
            'sport': self.sport_name,
            'total_events': len(self.all_events),
            'events_by_band': {
                band: events for band, events in self.events_by_band.items()
            },
            'all_events': self.all_events,
            'summary': self.get_summary()
        }
