"""
Core scraper module for Espacejeux odds extraction.
Handles HTTP requests, session management, and data extraction.
"""

import aiohttp
import asyncio
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
import time
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type


class EspacejeuxScraper:
    """
    Main scraper class for extracting odds from Espacejeux API.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the scraper with configuration.

        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.logger = logging.getLogger('espacejeux_scraper')
        self.session: Optional[aiohttp.ClientSession] = None

        # Extract configuration
        self.base_url = config['endpoints']['base_url']
        self.headers = config['request_config']['headers']
        self.timeout = config['request_config']['timeout']
        self.max_retries = config['request_config']['max_retries']
        self.retry_delay = config['request_config']['retry_delay']

        # Rate limiting
        self.rate_limit_delay = config['polling']['rate_limit_delay']
        self.last_request_time = 0

        # Statistics
        self.stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'rate_limited': 0,
            'last_fetch_time': None
        }

    async def __aenter__(self):
        """Async context manager entry."""
        await self.create_session()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close_session()

    async def create_session(self) -> None:
        """Create aiohttp session with configured settings."""
        timeout_config = aiohttp.ClientTimeout(total=self.timeout)
        self.session = aiohttp.ClientSession(
            headers=self.headers,
            timeout=timeout_config
        )
        self.logger.info("HTTP session created")

    async def close_session(self) -> None:
        """Close aiohttp session."""
        if self.session:
            await self.session.close()
            self.logger.info("HTTP session closed")

    async def _rate_limit(self) -> None:
        """Enforce rate limiting between requests."""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time

        if time_since_last_request < self.rate_limit_delay:
            wait_time = self.rate_limit_delay - time_since_last_request
            await asyncio.sleep(wait_time)

        self.last_request_time = time.time()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((aiohttp.ClientError, asyncio.TimeoutError))
    )
    async def _make_request(self, url: str, params: Optional[Dict] = None) -> Optional[Dict[str, Any]]:
        """
        Make HTTP GET request with retry logic.

        Args:
            url: URL to request
            params: Optional query parameters

        Returns:
            JSON response or None if failed
        """
        if not self.session:
            await self.create_session()

        await self._rate_limit()

        self.stats['total_requests'] += 1

        try:
            self.logger.debug(f"Requesting: {url}")

            async with self.session.get(url, params=params) as response:
                # Check for rate limiting
                if response.status == 429:
                    self.stats['rate_limited'] += 1
                    self.logger.warning("Rate limited by server")
                    cooldown = self.config['error_handling'].get('cooldown_on_rate_limit', 60)
                    await asyncio.sleep(cooldown)
                    raise aiohttp.ClientError("Rate limited")

                # Check for successful response
                if response.status == 200:
                    data = await response.json()
                    self.stats['successful_requests'] += 1
                    self.logger.debug(f"Successfully fetched data from {url}")
                    return data
                else:
                    self.logger.warning(f"HTTP {response.status} for {url}")
                    self.stats['failed_requests'] += 1
                    return None

        except aiohttp.ClientError as e:
            self.logger.error(f"Request failed: {e}")
            self.stats['failed_requests'] += 1
            raise
        except asyncio.TimeoutError:
            self.logger.error(f"Request timeout for {url}")
            self.stats['failed_requests'] += 1
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            self.stats['failed_requests'] += 1
            return None

    async def fetch_live_events(self) -> Optional[Dict[str, Any]]:
        """
        Fetch live/in-play events.

        Returns:
            Live events data or None if failed
        """
        if not self.config['features']['fetch_live']:
            self.logger.debug("Live events fetching disabled")
            return None

        endpoint = self.config['endpoints']['live_events']
        url = f"{self.base_url}{endpoint}"

        self.logger.info("Fetching live events...")
        data = await self._make_request(url)

        if data:
            self.stats['last_fetch_time'] = datetime.now().isoformat()
            self.logger.info(f"Fetched live events: {self._count_events(data)} events")

        return data

    async def fetch_prematch_events(self, sport: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Fetch pre-match/upcoming events.

        Args:
            sport: Optional sport filter

        Returns:
            Pre-match events data or None if failed
        """
        if not self.config['features']['fetch_prematch']:
            self.logger.debug("Pre-match events fetching disabled")
            return None

        endpoint = self.config['endpoints']['prematch_events']
        url = f"{self.base_url}{endpoint}"

        params = {}
        if sport:
            params['sport'] = sport

        self.logger.info("Fetching pre-match events...")
        data = await self._make_request(url, params=params)

        if data:
            self.stats['last_fetch_time'] = datetime.now().isoformat()
            self.logger.info(f"Fetched pre-match events: {self._count_events(data)} events")

        return data

    async def fetch_event_details(self, event_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetch detailed information for a specific event.

        Args:
            event_id: Event identifier

        Returns:
            Event details or None if failed
        """
        endpoint = self.config['endpoints']['event_details'].replace('{event_id}', str(event_id))
        url = f"{self.base_url}{endpoint}"

        self.logger.debug(f"Fetching event details for {event_id}...")
        data = await self._make_request(url)

        return data

    async def fetch_odds_by_event(self, event_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetch odds for a specific event.

        Args:
            event_id: Event identifier

        Returns:
            Odds data or None if failed
        """
        endpoint = self.config['endpoints']['odds_by_event'].replace('{event_id}', str(event_id))
        url = f"{self.base_url}{endpoint}"

        self.logger.debug(f"Fetching odds for event {event_id}...")
        data = await self._make_request(url)

        return data

    async def fetch_sports_list(self) -> Optional[Dict[str, Any]]:
        """
        Fetch list of available sports.

        Returns:
            Sports list or None if failed
        """
        endpoint = self.config['endpoints'].get('sports_list')
        if not endpoint:
            self.logger.warning("Sports list endpoint not configured")
            return None

        url = f"{self.base_url}{endpoint}"

        self.logger.info("Fetching sports list...")
        data = await self._make_request(url)

        return data

    async def fetch_all_sports_prematch(self, sports: List[str]) -> Dict[str, Any]:
        """
        Fetch pre-match events for multiple sports concurrently.

        Args:
            sports: List of sport names/IDs

        Returns:
            Dictionary with sport as key and data as value
        """
        tasks = []
        for sport in sports:
            task = self.fetch_prematch_events(sport=sport)
            tasks.append((sport, task))

        results = {}
        for sport, task in tasks:
            data = await task
            if data:
                results[sport] = data

        return results

    def _count_events(self, data: Dict[str, Any]) -> int:
        """
        Count number of events in response data.

        Args:
            data: Response data

        Returns:
            Number of events
        """
        # This is a generic implementation - adjust based on actual API structure
        if not data:
            return 0

        # Common patterns in betting APIs
        if 'events' in data:
            if isinstance(data['events'], list):
                return len(data['events'])
            elif isinstance(data['events'], dict):
                return len(data['events'])

        if 'data' in data:
            if isinstance(data['data'], list):
                return len(data['data'])
            elif isinstance(data['data'], dict) and 'events' in data['data']:
                return len(data['data']['events'])

        # If data itself is a list
        if isinstance(data, list):
            return len(data)

        return 0

    def get_stats(self) -> Dict[str, Any]:
        """
        Get scraper statistics.

        Returns:
            Statistics dictionary
        """
        success_rate = 0
        if self.stats['total_requests'] > 0:
            success_rate = (self.stats['successful_requests'] / self.stats['total_requests']) * 100

        return {
            **self.stats,
            'success_rate': f"{success_rate:.2f}%"
        }

    def reset_stats(self) -> None:
        """Reset statistics counters."""
        self.stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'rate_limited': 0,
            'last_fetch_time': None
        }
        self.logger.info("Statistics reset")
