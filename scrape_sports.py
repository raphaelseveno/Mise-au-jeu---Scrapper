#!/usr/bin/env python3
"""
Espacejeux Sports Scraper - Multi-sport CLI tool.
Refactored from scrape_hockey_odds.py to support all sports.
"""

import asyncio
import argparse
import json
import logging
import sys
from pathlib import Path

# Import core modules
from core.scraper import EspacejeuxScraper
from core.parser import DataProcessor
from core.display import EventDisplay
from utils.backup import BackupManager

# Import sport modules
from sports.hockey import Hockey
from sports.soccer import Soccer
from sports.basketball import Basketball
from sports.baseball import Baseball


# Sport mapping
SPORTS = {
    'hockey': Hockey,
    'soccer': Soccer,
    'basketball': Basketball,
    'baseball': Baseball
}


async def scrape_sport(sport_name: str, args):
    """
    Scrape events for a specific sport.

    Args:
        sport_name: Name of the sport to scrape
        args: Command line arguments
    """
    # Initialize sport
    try:
        sport_class = SPORTS.get(sport_name.lower())
        if not sport_class:
            print(f"❌ Sport '{sport_name}' not supported")
            print(f"Available sports: {', '.join(SPORTS.keys())}")
            return False

        sport = sport_class()
    except Exception as e:
        print(f"❌ Failed to initialize {sport_name}: {e}")
        return False

    print("=" * 80)
    print(f"{sport.sport_name.upper()} ODDS SCRAPER")
    print("=" * 80)
    print(f"\nFetching {sport.sport_name} events and odds from Espacejeux...\n")

    # Create scraper
    async with EspacejeuxScraper(sport.sport_config, sport.api_config) as scraper:
        # Fetch events
        events_data = await scraper.fetch_events()

        if not events_data:
            print(f"✗ Failed to fetch {sport.sport_name} events")
            return False

    print(f"✓ Events fetched successfully\n")

    # Process and display
    processor = DataProcessor(sport.sport_name)
    processor.process_events(events_data)

    if not args.quiet:
        # Display all events with odds
        for band_type, events in processor.events_by_band.items():
            print("\n" + "=" * 80)
            print(f"{band_type} - {len(events)} EVENTS")
            print("=" * 80)

            for i, event in enumerate(events, 1):
                EventDisplay.display_event(event, i)

        # Display summary
        EventDisplay.display_summary(processor)

    # Save output
    print("\n" + "=" * 80)
    print("SAVING OUTPUT")
    print("=" * 80)

    # Initialize backup manager
    backup_mgr = BackupManager(sport_name.lower())

    # Convert to JSON format
    output_data = processor.to_json()

    # Save based on options
    if args.backup:
        paths = backup_mgr.save_with_backup(output_data)
        print(f"✓ Current saved to: {paths['current']}")
        print(f"✓ Backup created at: {paths['backup']}")
    else:
        current_path = backup_mgr.save_current(output_data)
        print(f"✓ Saved to: {current_path}")

    # Save text report if requested
    if args.report:
        report = EventDisplay.generate_text_report(processor)
        report_file = f"data/{sport_name.lower()}/current/{sport_name.lower()}_report.txt"
        Path(report_file).parent.mkdir(parents=True, exist_ok=True)
        with open(report_file, 'w') as f:
            f.write(report)
        print(f"✓ Text report saved to: {report_file}")

    # Cleanup old backups
    if args.backup:
        removed = backup_mgr.cleanup_old_backups(max_backups=args.max_backups)
        if removed > 0:
            print(f"✓ Cleaned up {removed} old backups")

    print("\n" + "=" * 80)
    print("✓ COMPLETE!")
    print("=" * 80)

    return True


async def scrape_all_sports(args):
    """Scrape all enabled sports."""
    print("=" * 80)
    print("SCRAPING ALL ENABLED SPORTS")
    print("=" * 80)

    results = {}
    for sport_name in SPORTS.keys():
        print(f"\n{'='*80}\n")
        success = await scrape_sport(sport_name, args)
        results[sport_name] = success
        if success and not args.quiet:
            await asyncio.sleep(1)  # Be nice to the API

    # Summary
    print("\n" + "=" * 80)
    print("ALL SPORTS SUMMARY")
    print("=" * 80)
    for sport, success in results.items():
        status = "✅ Success" if success else "❌ Failed"
        print(f"  {sport.title()}: {status}")

    return all(results.values())


def list_sports():
    """List all available sports."""
    print("=" * 80)
    print("AVAILABLE SPORTS")
    print("=" * 80)
    print()

    for sport_name, sport_class in SPORTS.items():
        try:
            sport = sport_class()
            enabled = sport.sport_config.get('enabled', False)
            status = "✅ Enabled" if enabled else "⚪ Disabled"
            print(f"  {sport_name.upper()}")
            print(f"    Display Name: {sport.sport_name}")
            print(f"    Node ID: {sport.node_id}")
            print(f"    Status: {status}")
            print(f"    Description: {sport.sport_config.get('description', 'N/A')}")
            print()
        except Exception as e:
            print(f"  {sport_name.upper()}: ❌ Error - {e}")
            print()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Espacejeux Multi-Sport Odds Scraper',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --sport hockey                    # Scrape hockey
  %(prog)s --sport soccer --backup           # Scrape soccer with backup
  %(prog)s --all                             # Scrape all enabled sports
  %(prog)s --list-sports                     # List available sports
  %(prog)s --sport basketball --quiet        # Scrape basketball (minimal output)
        """
    )

    parser.add_argument(
        '--sport',
        type=str,
        choices=list(SPORTS.keys()),
        help='Sport to scrape'
    )

    parser.add_argument(
        '--all',
        action='store_true',
        help='Scrape all enabled sports'
    )

    parser.add_argument(
        '--list-sports',
        action='store_true',
        help='List all available sports and exit'
    )

    parser.add_argument(
        '--backup',
        action='store_true',
        help='Create timestamped backup in addition to current file'
    )

    parser.add_argument(
        '--report',
        action='store_true',
        help='Generate text report file'
    )

    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Minimal output (no event display)'
    )

    parser.add_argument(
        '--max-backups',
        type=int,
        default=100,
        help='Maximum number of backups to keep per sport (default: 100)'
    )

    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='WARNING',
        help='Logging level (default: WARNING)'
    )

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # List sports and exit
    if args.list_sports:
        list_sports()
        sys.exit(0)

    # Validate arguments
    if not args.sport and not args.all:
        parser.print_help()
        print("\n❌ Error: Must specify either --sport or --all")
        sys.exit(1)

    # Run scraper
    try:
        if args.all:
            success = asyncio.run(scrape_all_sports(args))
        else:
            success = asyncio.run(scrape_sport(args.sport, args))

        sys.exit(0 if success else 1)

    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
