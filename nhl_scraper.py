#!/usr/bin/env python3
"""
NHL Scraper for Espacejeux
Scrapes NHL odds and events data.
"""

import aiohttp
import asyncio
import json
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from pathlib import Path
import warnings

# Suppress SSL warnings for this specific site
warnings.filterwarnings('ignore', message='Unverified HTTPS request')


class NHLScraper:
    """Scraper for NHL events and odds from Espacejeux."""

    def __init__(self):
        """Initialize the NHL scraper."""
        self.logger = logging.getLogger('nhl_scraper')

        # API Configuration
        self.base_url = "https://content.mojp-sgdigital-jel.com"

        # NHL-specific IDs discovered
        self.nhl_node_id = "574"
        self.ice_hockey_node_id = "8"

        # Headers matching the site's requests
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9,fr;q=0.8',
            'Referer': 'https://miseojeuplus.espacejeux.com/',
            'Origin': 'https://miseojeuplus.espacejeux.com'
        }

        self.session: Optional[aiohttp.ClientSession] = None

        # Statistics
        self.stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'events_fetched': 0
        }

    async def __aenter__(self):
        """Async context manager entry."""
        await self.create_session()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close_session()

    async def create_session(self) -> None:
        """Create aiohttp session with SSL disabled for this site."""
        connector = aiohttp.TCPConnector(ssl=False)
        timeout = aiohttp.ClientTimeout(total=30)
        self.session = aiohttp.ClientSession(
            headers=self.headers,
            timeout=timeout,
            connector=connector
        )
        self.logger.info("Session created")

    async def close_session(self) -> None:
        """Close aiohttp session."""
        if self.session:
            await self.session.close()
            self.logger.info("Session closed")

    async def _make_request(self, url: str, params: Optional[Dict] = None) -> Optional[Dict[str, Any]]:
        """
        Make HTTP GET request.

        Args:
            url: Full URL to request
            params: Query parameters

        Returns:
            JSON response or None if failed
        """
        if not self.session:
            await self.create_session()

        self.stats['total_requests'] += 1

        try:
            self.logger.debug(f"Requesting: {url}")

            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    self.stats['successful_requests'] += 1
                    return data
                else:
                    self.logger.warning(f"HTTP {response.status} for {url}")
                    self.stats['failed_requests'] += 1
                    return None

        except Exception as e:
            self.logger.error(f"Request failed: {e}")
            self.stats['failed_requests'] += 1
            return None

    async def fetch_drilldown_tree(self) -> Optional[Dict[str, Any]]:
        """
        Fetch the navigation tree structure.

        Returns:
            Navigation tree data
        """
        endpoint = "/content-service/api/v1/q/drilldown-tree"
        url = f"{self.base_url}{endpoint}"

        params = {
            'drilldownNodeIds': '2',  # Sports root
            'eventState': 'OPEN_EVENT',
            'lang': 'fr-CA',
            'channel': 'I'
        }

        self.logger.info("Fetching drilldown tree...")
        return await self._make_request(url, params)

    async def fetch_nhl_events(self) -> Optional[Dict[str, Any]]:
        """
        Fetch NHL events using the time-band-event-list endpoint.

        Returns:
            NHL events data
        """
        # Using the discovered endpoint: time-band-event-list
        endpoint = "/content-service/api/v1/q/time-band-event-list"
        url = f"{self.base_url}{endpoint}"

        # Parameters from the actual API call
        params = {
            'drilldownTagIds': self.ice_hockey_node_id,  # Use 8 for ice hockey (covers NHL)
            'maxMarkets': '10',
            'marketSortsIncluded': '--,CS,DC,DN,HH,HL,MH,MR,WH',
            'marketGroupTypesIncluded': 'CUSTOM_GROUP,MATCH_WINNER_POINT_HANDICAP,MONEYLINE,ROLLING_SPREAD,ROLLING_TOTAL,STATIC_SPREAD,STATIC_TOTAL',
            'allowedEventSorts': 'MTCH',
            'includeChildMarkets': 'true',
            'prioritisePrimaryMarkets': 'true',
            'includeCommentary': 'true',
            'includeMedia': 'true',
            'maxTotalItems': '60',
            'maxEventsPerCompetition': '7',
            'maxCompetitionsPerSportPerBand': '3',
            'maxEventsForNextToGo': '5',
            'startTimeOffsetForNextToGo': '600',
            'lang': 'en-CA',
            'channel': 'M'
        }

        self.logger.info("Fetching NHL events...")
        data = await self._make_request(url, params)

        if data:
            # Try to count events
            event_count = self._count_events(data)
            self.stats['events_fetched'] += event_count
            self.logger.info(f"Fetched {event_count} NHL events")

        return data

    async def fetch_event_details(self, event_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetch detailed information for a specific event.

        Args:
            event_id: Event identifier

        Returns:
            Event details
        """
        # TODO: Discover the correct event details endpoint
        endpoint = f"/content-service/api/v1/q/event/{event_id}"
        url = f"{self.base_url}{endpoint}"

        params = {
            'lang': 'fr-CA',
            'channel': 'I'
        }

        self.logger.debug(f"Fetching event details for {event_id}")
        return await self._make_request(url, params)

    def _count_events(self, data: Dict[str, Any]) -> int:
        """
        Count events in response data.

        Args:
            data: API response

        Returns:
            Number of events found
        """
        if not data:
            return 0

        # Check common locations for events
        if isinstance(data, dict):
            if 'data' in data:
                data_content = data['data']

                # Check for time-band-event-list structure
                if 'timeBandEvents' in data_content:
                    total_events = 0
                    for time_band in data_content['timeBandEvents']:
                        if 'events' in time_band and isinstance(time_band['events'], list):
                            total_events += len(time_band['events'])
                    return total_events

                # Check for various event containers
                for key in ['events', 'eventGroups', 'items', 'matches', 'games']:
                    if key in data_content:
                        value = data_content[key]
                        if isinstance(value, list):
                            return len(value)
                        elif isinstance(value, dict):
                            return len(value)

            # Direct events key
            if 'events' in data and isinstance(data['events'], list):
                return len(data['events'])

        return 0

    def extract_event_info(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract key information from an event object.

        Args:
            event: Raw event data from API

        Returns:
            Cleaned event information
        """
        # TODO: Update based on actual event structure
        return {
            'id': event.get('id'),
            'name': event.get('name'),
            'start_time': event.get('startTime'),
            'status': event.get('status'),
            'participants': event.get('participants', []),
            'markets': event.get('markets', []),
            'raw': event  # Keep full raw data
        }

    def get_stats(self) -> Dict[str, Any]:
        """Get scraper statistics."""
        return self.stats.copy()


async def main():
    """Main entry point for testing."""
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    logger = logging.getLogger('nhl_scraper')

    print("=" * 80)
    print("NHL SCRAPER TEST")
    print("=" * 80)

    async with NHLScraper() as scraper:
        # Test 1: Fetch drilldown tree
        print("\n1. Fetching navigation tree...")
        tree = await scraper.fetch_drilldown_tree()
        if tree:
            print(f"✓ Navigation tree fetched")
            with open('nhl_test_tree.json', 'w') as f:
                json.dump(tree, f, indent=2)
            print(f"  Saved to: nhl_test_tree.json")
        else:
            print("✗ Failed to fetch navigation tree")

        # Test 2: Fetch NHL events
        print("\n2. Fetching NHL events...")
        events = await scraper.fetch_nhl_events()
        if events:
            print(f"✓ NHL events fetched")

            # Save raw response
            with open('nhl_test_events.json', 'w') as f:
                json.dump(events, f, indent=2)
            print(f"  Saved to: nhl_test_events.json")

            # Try to extract and display events
            event_count = scraper._count_events(events)
            print(f"  Event count: {event_count}")

            if event_count > 0:
                print("\n  Event details will be shown here once structure is known")
        else:
            print("✗ Failed to fetch NHL events")
            print("\n  NOTE: The events endpoint may need to be updated.")
            print("  See NHL_API_DISCOVERY_GUIDE.md for instructions on finding")
            print("  the correct endpoint using browser DevTools.")

        # Print statistics
        print("\n" + "=" * 80)
        print("STATISTICS")
        print("=" * 80)
        stats = scraper.get_stats()
        for key, value in stats.items():
            print(f"  {key}: {value}")


if __name__ == '__main__':
    asyncio.run(main())
