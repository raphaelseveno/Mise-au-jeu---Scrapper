"""
Polling engine for continuous odds scraping.
Manages scheduled fetching of live and pre-match events.
"""

import asyncio
import logging
from typing import Dict, Any, Optional, Callable
from datetime import datetime
import signal
import sys

from scraper import EspacejeuxScraper
from utils import ScraperUtils


class OddsPoller:
    """
    Polling engine that fetches odds at regular intervals.
    """

    def __init__(self, config: Dict[str, Any], scraper: EspacejeuxScraper):
        """
        Initialize the poller.

        Args:
            config: Configuration dictionary
            scraper: Scraper instance
        """
        self.config = config
        self.scraper = scraper
        self.logger = logging.getLogger('espacejeux_scraper')

        # Polling intervals
        self.live_interval = config['polling']['live_interval_seconds']
        self.prematch_interval = config['polling']['prematch_interval_seconds']

        # Control flags
        self.is_running = False
        self.stop_requested = False

        # Task references
        self.live_task: Optional[asyncio.Task] = None
        self.prematch_task: Optional[asyncio.Task] = None

        # Statistics
        self.poll_count = {
            'live': 0,
            'prematch': 0,
            'total': 0
        }

        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        self.logger.info(f"Received signal {signum}, initiating graceful shutdown...")
        self.stop()

    async def start(self) -> None:
        """
        Start the polling engine.
        Creates separate tasks for live and pre-match polling.
        """
        if self.is_running:
            self.logger.warning("Poller is already running")
            return

        self.is_running = True
        self.stop_requested = False

        self.logger.info("=" * 60)
        self.logger.info("Starting Espacejeux Odds Poller")
        self.logger.info(f"Live interval: {self.live_interval}s")
        self.logger.info(f"Pre-match interval: {self.prematch_interval}s")
        self.logger.info("=" * 60)

        # Create polling tasks
        tasks = []

        if self.config['features']['fetch_live']:
            self.live_task = asyncio.create_task(self._poll_live())
            tasks.append(self.live_task)
            self.logger.info("Live polling task created")

        if self.config['features']['fetch_prematch']:
            self.prematch_task = asyncio.create_task(self._poll_prematch())
            tasks.append(self.prematch_task)
            self.logger.info("Pre-match polling task created")

        if not tasks:
            self.logger.error("No polling tasks enabled! Check config.json features")
            self.is_running = False
            return

        # Wait for all tasks to complete (or be cancelled)
        try:
            await asyncio.gather(*tasks, return_exceptions=True)
        except Exception as e:
            self.logger.error(f"Error in polling tasks: {e}")
        finally:
            self.is_running = False
            self.logger.info("Poller stopped")

    def stop(self) -> None:
        """Request the poller to stop."""
        self.logger.info("Stop requested")
        self.stop_requested = True

        # Cancel tasks
        if self.live_task and not self.live_task.done():
            self.live_task.cancel()

        if self.prematch_task and not self.prematch_task.done():
            self.prematch_task.cancel()

    async def _poll_live(self) -> None:
        """
        Continuously poll for live events.
        """
        self.logger.info("Live polling started")

        while not self.stop_requested:
            try:
                poll_start = datetime.now()
                self.logger.info(f"[LIVE] Polling iteration #{self.poll_count['live'] + 1}")

                # Fetch live data
                data = await self.scraper.fetch_live_events()

                if data:
                    # Process and save data
                    await self._process_and_save(data, 'live')
                    self.poll_count['live'] += 1
                    self.poll_count['total'] += 1
                else:
                    self.logger.warning("[LIVE] No data received")

                # Calculate next poll time
                poll_duration = (datetime.now() - poll_start).total_seconds()
                wait_time = max(0, self.live_interval - poll_duration)

                if wait_time > 0:
                    self.logger.debug(f"[LIVE] Waiting {wait_time:.1f}s until next poll")
                    await asyncio.sleep(wait_time)
                else:
                    self.logger.warning(f"[LIVE] Poll took {poll_duration:.1f}s, longer than interval {self.live_interval}s")

            except asyncio.CancelledError:
                self.logger.info("[LIVE] Polling cancelled")
                break
            except Exception as e:
                self.logger.error(f"[LIVE] Error during polling: {e}")

                if self.config['error_handling']['continue_on_error']:
                    self.logger.info("[LIVE] Continuing despite error...")
                    await asyncio.sleep(self.live_interval)
                else:
                    self.logger.error("[LIVE] Stopping due to error")
                    break

        self.logger.info("[LIVE] Polling stopped")

    async def _poll_prematch(self) -> None:
        """
        Continuously poll for pre-match events.
        """
        self.logger.info("Pre-match polling started")

        while not self.stop_requested:
            try:
                poll_start = datetime.now()
                self.logger.info(f"[PREMATCH] Polling iteration #{self.poll_count['prematch'] + 1}")

                # Fetch pre-match data
                data = await self.scraper.fetch_prematch_events()

                if data:
                    # Process and save data
                    await self._process_and_save(data, 'prematch')
                    self.poll_count['prematch'] += 1
                    self.poll_count['total'] += 1
                else:
                    self.logger.warning("[PREMATCH] No data received")

                # Calculate next poll time
                poll_duration = (datetime.now() - poll_start).total_seconds()
                wait_time = max(0, self.prematch_interval - poll_duration)

                if wait_time > 0:
                    self.logger.debug(f"[PREMATCH] Waiting {wait_time:.1f}s until next poll")
                    await asyncio.sleep(wait_time)
                else:
                    self.logger.warning(f"[PREMATCH] Poll took {poll_duration:.1f}s, longer than interval {self.prematch_interval}s")

            except asyncio.CancelledError:
                self.logger.info("[PREMATCH] Polling cancelled")
                break
            except Exception as e:
                self.logger.error(f"[PREMATCH] Error during polling: {e}")

                if self.config['error_handling']['continue_on_error']:
                    self.logger.info("[PREMATCH] Continuing despite error...")
                    await asyncio.sleep(self.prematch_interval)
                else:
                    self.logger.error("[PREMATCH] Stopping due to error")
                    break

        self.logger.info("[PREMATCH] Polling stopped")

    async def _process_and_save(self, raw_data: Dict[str, Any], data_type: str) -> None:
        """
        Process scraped data and save to file.

        Args:
            raw_data: Raw data from scraper
            data_type: Type of data ('live' or 'prematch')
        """
        try:
            # Extract events (structure depends on actual API)
            events = self._extract_events(raw_data)

            # Apply filters if configured
            if events and isinstance(events, list):
                events = ScraperUtils.filter_data_by_config(events, self.config)

            # Create output structure
            event_count = len(events) if isinstance(events, list) else 0

            output = {
                'metadata': ScraperUtils.create_metadata(
                    data_type=data_type,
                    event_count=event_count,
                    scraper_version=self.config['app_info']['version']
                ),
                'events': events,
                'raw_data': raw_data if self.config['features'].get('include_raw_data', False) else None
            }

            # Validate if enabled
            if self.config['features']['validate_data']:
                if not ScraperUtils.validate_odds_data(output):
                    self.logger.warning(f"[{data_type.upper()}] Data validation failed")

            # Save to file
            output_path = ScraperUtils.get_output_path(self.config, data_type)
            compress = self.config['data_storage'].get('compress_old_files', False)

            success = ScraperUtils.save_json(output, output_path, compress=compress)

            if success:
                self.logger.info(f"[{data_type.upper()}] Saved {event_count} events to {output_path}")

                # Cleanup old files if needed
                if self.config['data_storage']['keep_history']:
                    max_files = self.config['data_storage']['max_files_per_directory']
                    storage_dir = self.config['data_storage']['output_directory']
                    subdir = self.config['data_storage'][f'{data_type}_subdirectory']
                    full_dir = f"{storage_dir}/{subdir}"

                    removed = ScraperUtils.cleanup_old_files(full_dir, max_files)
                    if removed > 0:
                        self.logger.info(f"[{data_type.upper()}] Cleaned up {removed} old files")
            else:
                self.logger.error(f"[{data_type.upper()}] Failed to save data")

        except Exception as e:
            self.logger.error(f"[{data_type.upper()}] Error processing data: {e}")

    def _extract_events(self, data: Dict[str, Any]) -> Any:
        """
        Extract events list from API response.
        Adjust this method based on actual API structure.

        Args:
            data: Raw API response

        Returns:
            Events list or data structure
        """
        # Generic extraction - adjust based on actual API
        if 'events' in data:
            return data['events']
        elif 'data' in data:
            if isinstance(data['data'], list):
                return data['data']
            elif isinstance(data['data'], dict) and 'events' in data['data']:
                return data['data']['events']

        # Return raw data if structure is unknown
        return data

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get polling statistics.

        Returns:
            Statistics dictionary
        """
        scraper_stats = self.scraper.get_stats()

        return {
            'poller': {
                'is_running': self.is_running,
                'live_polls': self.poll_count['live'],
                'prematch_polls': self.poll_count['prematch'],
                'total_polls': self.poll_count['total']
            },
            'scraper': scraper_stats
        }

    def print_statistics(self) -> None:
        """Print statistics to logger."""
        stats = self.get_statistics()

        self.logger.info("=" * 60)
        self.logger.info("POLLING STATISTICS")
        self.logger.info("=" * 60)
        self.logger.info(f"Live polls: {stats['poller']['live_polls']}")
        self.logger.info(f"Pre-match polls: {stats['poller']['prematch_polls']}")
        self.logger.info(f"Total polls: {stats['poller']['total_polls']}")
        self.logger.info("-" * 60)
        self.logger.info(f"Total requests: {stats['scraper']['total_requests']}")
        self.logger.info(f"Successful: {stats['scraper']['successful_requests']}")
        self.logger.info(f"Failed: {stats['scraper']['failed_requests']}")
        self.logger.info(f"Success rate: {stats['scraper']['success_rate']}")
        self.logger.info(f"Rate limited: {stats['scraper']['rate_limited']}")
        self.logger.info("=" * 60)
