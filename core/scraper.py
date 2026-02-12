#!/usr/bin/env python3
"""
Espacejeux Scraper - Generic sport scraper for Espacejeux platform.
Refactored from nhl_scraper.py to support all sports.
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


class EspacejeuxScraper:
    """Generic scraper for sports events and odds from Espacejeux."""

    def __init__(self, sport_config: Dict[str, Any], api_config: Dict[str, Any]):
        """
        Initialize the scraper for a specific sport.

        Args:
            sport_config: Sport-specific configuration (from sports_config.json)
            api_config: API configuration (from sports_config.json)
        """
        self.logger = logging.getLogger('espacejeux_scraper')

        # Sport configuration
        self.sport_name = sport_config.get('name', 'Unknown')
        self.sport_node_id = sport_config.get('node_id')
        self.sport_display_name = sport_config.get('display_name', self.sport_name)

        if not self.sport_node_id:
            raise ValueError(f"Sport node_id is required for {self.sport_name}")

        # API Configuration
        self.base_url = api_config.get('base_url')
        self.endpoints = api_config.get('endpoints', {})
        self.headers = api_config.get('headers', {})
        self.request_params = api_config.get('request_params', {})

        # Session
        self.session: Optional[aiohttp.ClientSession] = None

        # Statistics
        self.stats = {
            'sport': self.sport_name,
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
        self.logger.info(f"Session created for {self.sport_name}")

    async def close_session(self) -> None:
        """Close aiohttp session."""
        if self.session:
            await self.session.close()
            self.logger.info(f"Session closed for {self.sport_name}")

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
        endpoint = self.endpoints.get('drilldown_tree')
        if not endpoint:
            self.logger.error("Drilldown tree endpoint not configured")
            return None

        url = f"{self.base_url}{endpoint}"

        params = {
            'drilldownNodeIds': '2',  # Sports root
            'eventState': 'OPEN_EVENT',
            'lang': 'fr-CA',
            'channel': 'I'
        }

        self.logger.info("Fetching drilldown tree...")
        return await self._make_request(url, params)

    async def fetch_events(self, competition_node_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Fetch events for this sport.

        Args:
            competition_node_id: Optional specific competition node ID.
                                If not provided, uses sport's base node ID.

        Returns:
            Events data with time bands
        """
        endpoint = self.endpoints.get('time_band_events')
        if not endpoint:
            self.logger.error("Time band events endpoint not configured")
            return None

        url = f"{self.base_url}{endpoint}"

        # Use competition-specific node ID if provided, otherwise use sport node ID
        node_id = competition_node_id or self.sport_node_id

        # Build params from base config
        params = self.request_params.copy()
        params['drilldownTagIds'] = node_id

        self.logger.info(f"Fetching {self.sport_name} events (node: {node_id})...")
        data = await self._make_request(url, params)

        if data:
            # Count events
            event_count = self._count_events(data)
            self.stats['events_fetched'] += event_count
            self.logger.info(f"Fetched {event_count} {self.sport_name} events")

        return data

    async def fetch_event_details(self, event_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetch detailed information for a specific event.

        Args:
            event_id: Event identifier

        Returns:
            Event details
        """
        # Event details endpoint (if available)
        endpoint = f"/content-service/api/v1/q/event/{event_id}"
        url = f"{self.base_url}{endpoint}"

        params = {
            'lang': 'en-CA',
            'channel': 'M'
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

        # Check for time-band-event-list structure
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
        return {
            'id': event.get('id'),
            'name': event.get('name'),
            'start_time': event.get('startTime'),
            'status': event.get('status'),
            'live': event.get('liveNow', False),
            'competition': event.get('competitionName'),
            'markets': event.get('markets', []),
            'raw': event  # Keep full raw data
        }

    def get_stats(self) -> Dict[str, Any]:
        """Get scraper statistics."""
        return self.stats.copy()


async def main():
    """Main entry point for testing."""
    import sys

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    logger = logging.getLogger('espacejeux_scraper')

    # Load sports config
    try:
        with open('config/sports_config.json', 'r') as f:
            config = json.load(f)
    except FileNotFoundError:
        logger.error("config/sports_config.json not found")
        sys.exit(1)

    # Test with hockey
    sport_name = 'hockey'
    sport_config = config['sports'].get(sport_name)

    if not sport_config:
        logger.error(f"Sport '{sport_name}' not found in config")
        sys.exit(1)

    print("=" * 80)
    print(f"{sport_config['display_name'].upper()} SCRAPER TEST")
    print("=" * 80)

    async with EspacejeuxScraper(sport_config, config['api']) as scraper:
        # Fetch events
        print(f"\nFetching {sport_config['display_name']} events...")
        events = await scraper.fetch_events()

        if events:
            print(f"✓ Events fetched successfully")
            event_count = scraper._count_events(events)
            print(f"  Event count: {event_count}")

            # Save
            output_file = f'test_{sport_name}_events.json'
            with open(output_file, 'w') as f:
                json.dump(events, f, indent=2)
            print(f"  Saved to: {output_file}")
        else:
            print("✗ Failed to fetch events")

        # Print statistics
        print("\n" + "=" * 80)
        print("STATISTICS")
        print("=" * 80)
        stats = scraper.get_stats()
        for key, value in stats.items():
            print(f"  {key}: {value}")


if __name__ == '__main__':
    asyncio.run(main())
