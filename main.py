#!/usr/bin/env python3
"""
Espacejeux Odds Scraper - Main Entry Point
Real-time odds extraction from Espacejeux sports betting platform.
"""

import asyncio
import argparse
import sys
from pathlib import Path

from scraper import EspacejeuxScraper
from poller import OddsPoller
from utils import ScraperUtils


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Espacejeux Real-Time Odds Scraper',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --mode poll                    # Start continuous polling
  %(prog)s --mode test                    # Test API endpoints
  %(prog)s --mode once --type live        # Fetch live events once
  %(prog)s --mode once --type prematch    # Fetch pre-match events once
  %(prog)s --config custom_config.json    # Use custom config file
        """
    )

    parser.add_argument(
        '--mode',
        choices=['poll', 'once', 'test'],
        default='poll',
        help='Scraper mode: poll (continuous), once (single fetch), test (test endpoints)'
    )

    parser.add_argument(
        '--type',
        choices=['live', 'prematch', 'both'],
        default='both',
        help='Data type to fetch (only for once mode)'
    )

    parser.add_argument(
        '--config',
        type=str,
        default='config.json',
        help='Path to configuration file (default: config.json)'
    )

    parser.add_argument(
        '--live-interval',
        type=int,
        help='Override live polling interval in seconds'
    )

    parser.add_argument(
        '--prematch-interval',
        type=int,
        help='Override pre-match polling interval in seconds'
    )

    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
        help='Override log level from config'
    )

    parser.add_argument(
        '--no-save',
        action='store_true',
        help='Do not save data to files (for testing)'
    )

    parser.add_argument(
        '--stats',
        action='store_true',
        help='Print statistics on exit'
    )

    return parser.parse_args()


async def mode_poll(config, args):
    """
    Run in continuous polling mode.

    Args:
        config: Configuration dictionary
        args: Parsed command line arguments
    """
    logger = ScraperUtils.setup_logging(config)
    logger.info("Starting in POLL mode")

    # Apply CLI overrides
    if args.live_interval:
        config['polling']['live_interval_seconds'] = args.live_interval
        logger.info(f"Overriding live interval: {args.live_interval}s")

    if args.prematch_interval:
        config['polling']['prematch_interval_seconds'] = args.prematch_interval
        logger.info(f"Overriding prematch interval: {args.prematch_interval}s")

    # Setup directories
    ScraperUtils.setup_directories(config)

    # Create scraper and poller
    async with EspacejeuxScraper(config) as scraper:
        poller = OddsPoller(config, scraper)

        try:
            await poller.start()
        except KeyboardInterrupt:
            logger.info("Interrupted by user")
            poller.stop()
        finally:
            if args.stats:
                poller.print_statistics()


async def mode_once(config, args):
    """
    Run once and fetch data.

    Args:
        config: Configuration dictionary
        args: Parsed command line arguments
    """
    logger = ScraperUtils.setup_logging(config)
    logger.info(f"Starting in ONCE mode - Type: {args.type}")

    # Setup directories
    ScraperUtils.setup_directories(config)

    async with EspacejeuxScraper(config) as scraper:
        results = {}

        # Fetch live events
        if args.type in ['live', 'both']:
            logger.info("Fetching live events...")
            live_data = await scraper.fetch_live_events()

            if live_data:
                results['live'] = live_data
                event_count = scraper._count_events(live_data)
                logger.info(f"Fetched {event_count} live events")

                # Save if not disabled
                if not args.no_save:
                    output = {
                        'metadata': ScraperUtils.create_metadata('live', event_count),
                        'events': live_data
                    }
                    output_path = ScraperUtils.get_output_path(config, 'live')
                    ScraperUtils.save_json(output, output_path)
                    logger.info(f"Saved to {output_path}")
            else:
                logger.warning("No live data received")

        # Fetch pre-match events
        if args.type in ['prematch', 'both']:
            logger.info("Fetching pre-match events...")
            prematch_data = await scraper.fetch_prematch_events()

            if prematch_data:
                results['prematch'] = prematch_data
                event_count = scraper._count_events(prematch_data)
                logger.info(f"Fetched {event_count} pre-match events")

                # Save if not disabled
                if not args.no_save:
                    output = {
                        'metadata': ScraperUtils.create_metadata('prematch', event_count),
                        'events': prematch_data
                    }
                    output_path = ScraperUtils.get_output_path(config, 'prematch')
                    ScraperUtils.save_json(output, output_path)
                    logger.info(f"Saved to {output_path}")
            else:
                logger.warning("No pre-match data received")

        # Print stats
        if args.stats:
            stats = scraper.get_stats()
            logger.info("=" * 60)
            logger.info("SCRAPER STATISTICS")
            logger.info("=" * 60)
            for key, value in stats.items():
                logger.info(f"{key}: {value}")
            logger.info("=" * 60)

        return results


async def mode_test(config, args):
    """
    Test API endpoints.

    Args:
        config: Configuration dictionary
        args: Parsed command line arguments
    """
    logger = ScraperUtils.setup_logging(config)
    logger.info("Starting in TEST mode")

    async with EspacejeuxScraper(config) as scraper:
        endpoints = config['endpoints']
        base_url = endpoints['base_url']

        logger.info("=" * 60)
        logger.info("TESTING ENDPOINTS")
        logger.info("=" * 60)

        test_results = {}

        # Test live events
        logger.info("\n1. Testing LIVE events endpoint...")
        logger.info(f"   URL: {base_url}{endpoints['live_events']}")
        try:
            live_data = await scraper.fetch_live_events()
            if live_data:
                event_count = scraper._count_events(live_data)
                logger.info(f"   ✓ SUCCESS - Received {event_count} events")
                test_results['live'] = 'PASS'
            else:
                logger.warning("   ✗ FAILED - No data received")
                test_results['live'] = 'FAIL'
        except Exception as e:
            logger.error(f"   ✗ ERROR - {e}")
            test_results['live'] = 'ERROR'

        # Test pre-match events
        logger.info("\n2. Testing PREMATCH events endpoint...")
        logger.info(f"   URL: {base_url}{endpoints['prematch_events']}")
        try:
            prematch_data = await scraper.fetch_prematch_events()
            if prematch_data:
                event_count = scraper._count_events(prematch_data)
                logger.info(f"   ✓ SUCCESS - Received {event_count} events")
                test_results['prematch'] = 'PASS'
            else:
                logger.warning("   ✗ FAILED - No data received")
                test_results['prematch'] = 'FAIL'
        except Exception as e:
            logger.error(f"   ✗ ERROR - {e}")
            test_results['prematch'] = 'ERROR'

        # Test sports list
        logger.info("\n3. Testing SPORTS list endpoint...")
        sports_endpoint = endpoints.get('sports_list')
        if sports_endpoint:
            logger.info(f"   URL: {base_url}{sports_endpoint}")
            try:
                sports_data = await scraper.fetch_sports_list()
                if sports_data:
                    logger.info("   ✓ SUCCESS - Sports list received")
                    test_results['sports'] = 'PASS'
                else:
                    logger.warning("   ✗ FAILED - No data received")
                    test_results['sports'] = 'FAIL'
            except Exception as e:
                logger.error(f"   ✗ ERROR - {e}")
                test_results['sports'] = 'ERROR'
        else:
            logger.warning("   ⊘ SKIPPED - Endpoint not configured")
            test_results['sports'] = 'SKIP'

        # Summary
        logger.info("\n" + "=" * 60)
        logger.info("TEST SUMMARY")
        logger.info("=" * 60)

        for endpoint, result in test_results.items():
            status_symbol = {
                'PASS': '✓',
                'FAIL': '✗',
                'ERROR': '✗',
                'SKIP': '⊘'
            }.get(result, '?')
            logger.info(f"{status_symbol} {endpoint.upper()}: {result}")

        passed = sum(1 for r in test_results.values() if r == 'PASS')
        total = len([r for r in test_results.values() if r != 'SKIP'])

        logger.info("=" * 60)
        logger.info(f"Results: {passed}/{total} endpoints working")
        logger.info("=" * 60)

        if args.stats:
            stats = scraper.get_stats()
            logger.info("\nSCRAPER STATISTICS:")
            for key, value in stats.items():
                logger.info(f"  {key}: {value}")

        # Return status code
        return 0 if passed == total else 1


def main():
    """Main entry point."""
    args = parse_arguments()

    # Load configuration
    try:
        config = ScraperUtils.load_config(args.config)
    except FileNotFoundError:
        print(f"ERROR: Configuration file not found: {args.config}")
        print("Please ensure config.json exists or specify a valid config file with --config")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Failed to load configuration: {e}")
        sys.exit(1)

    # Override log level if specified
    if args.log_level:
        config['logging']['log_level'] = args.log_level

    # Run appropriate mode
    try:
        if args.mode == 'poll':
            asyncio.run(mode_poll(config, args))
        elif args.mode == 'once':
            asyncio.run(mode_once(config, args))
        elif args.mode == 'test':
            exit_code = asyncio.run(mode_test(config, args))
            sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
