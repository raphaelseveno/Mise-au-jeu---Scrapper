#!/usr/bin/env python3
"""
Endpoint testing script for Espacejeux odds scraper.
Test discovered API endpoints and analyze responses.
"""

import asyncio
import json
import argparse
from typing import Dict, Any, Optional

from scraper import EspacejeuxScraper
from utils import ScraperUtils


class EndpointTester:
    """Test and analyze API endpoints."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize tester.

        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.scraper: Optional[EspacejeuxScraper] = None

    async def test_endpoint(self, name: str, url: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Test a single endpoint.

        Args:
            name: Endpoint name for display
            url: Full URL to test
            params: Optional query parameters

        Returns:
            Test result dictionary
        """
        print(f"\n{'='*70}")
        print(f"Testing: {name}")
        print(f"URL: {url}")
        if params:
            print(f"Params: {params}")
        print('='*70)

        result = {
            'name': name,
            'url': url,
            'success': False,
            'status': None,
            'data': None,
            'error': None
        }

        try:
            data = await self.scraper._make_request(url, params)

            if data:
                result['success'] = True
                result['status'] = 200
                result['data'] = data

                # Analyze response
                self._analyze_response(data)

                print("\n✓ SUCCESS")
            else:
                result['success'] = False
                result['error'] = "No data received"
                print("\n✗ FAILED - No data received")

        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
            print(f"\n✗ ERROR: {e}")

        return result

    def _analyze_response(self, data: Any) -> None:
        """
        Analyze and display response structure.

        Args:
            data: Response data
        """
        print("\nResponse Analysis:")
        print("-" * 70)

        # Type
        print(f"Data Type: {type(data).__name__}")

        # Size
        json_str = json.dumps(data, ensure_ascii=False)
        size_kb = len(json_str.encode('utf-8')) / 1024
        print(f"Size: {size_kb:.2f} KB")

        # Structure
        if isinstance(data, dict):
            print(f"Keys: {len(data.keys())}")
            print(f"Top-level keys: {', '.join(list(data.keys())[:10])}")

            # Try to find events
            event_count = self._count_events_detailed(data)
            if event_count > 0:
                print(f"Events found: {event_count}")

        elif isinstance(data, list):
            print(f"List length: {len(data)}")
            if data:
                print(f"First item type: {type(data[0]).__name__}")
                if isinstance(data[0], dict):
                    print(f"First item keys: {', '.join(list(data[0].keys())[:10])}")

        # Sample
        print("\nSample (first 1000 chars):")
        print("-" * 70)
        sample = json.dumps(data, indent=2, ensure_ascii=False)[:1000]
        print(sample)
        if len(json_str) > 1000:
            print("... (truncated)")

    def _count_events_detailed(self, data: Any, path: str = "root") -> int:
        """
        Count events and show where they were found.

        Args:
            data: Data to analyze
            path: Current path in data structure

        Returns:
            Number of events found
        """
        count = 0

        if isinstance(data, dict):
            # Check common event containers
            for key in ['events', 'data', 'items', 'results', 'matches', 'games']:
                if key in data:
                    value = data[key]
                    if isinstance(value, list):
                        count = len(value)
                        print(f"Found events at: {path}.{key} (count: {count})")
                        return count
                    elif isinstance(value, dict):
                        sub_count = self._count_events_detailed(value, f"{path}.{key}")
                        if sub_count > 0:
                            return sub_count

        elif isinstance(data, list):
            return len(data)

        return count

    async def run_tests(self) -> None:
        """Run all endpoint tests."""
        print("\n" + "="*70)
        print("ESPACEJEUX API ENDPOINT TESTER")
        print("="*70)

        async with EspacejeuxScraper(self.config) as scraper:
            self.scraper = scraper

            endpoints = self.config['endpoints']
            base_url = endpoints['base_url']

            results = []

            # Test 1: Live events
            live_url = f"{base_url}{endpoints['live_events']}"
            result = await self.test_endpoint("Live Events", live_url)
            results.append(result)

            # Test 2: Pre-match events
            prematch_url = f"{base_url}{endpoints['prematch_events']}"
            result = await self.test_endpoint("Pre-match Events", prematch_url)
            results.append(result)

            # Test 3: Sports list (if configured)
            sports_endpoint = endpoints.get('sports_list')
            if sports_endpoint and 'PLACEHOLDER' not in sports_endpoint:
                sports_url = f"{base_url}{sports_endpoint}"
                result = await self.test_endpoint("Sports List", sports_url)
                results.append(result)

            # Test 4: Event details (if we have an event ID from previous tests)
            event_id = self._extract_sample_event_id(results)
            if event_id:
                event_url = f"{base_url}{endpoints['event_details'].replace('{event_id}', str(event_id))}"
                result = await self.test_endpoint(f"Event Details (ID: {event_id})", event_url)
                results.append(result)

            # Summary
            self._print_summary(results)

    def _extract_sample_event_id(self, results: list) -> Optional[str]:
        """
        Try to extract a sample event ID from previous test results.

        Args:
            results: Previous test results

        Returns:
            Event ID if found
        """
        for result in results:
            if result['success'] and result['data']:
                data = result['data']

                # Try common structures
                if isinstance(data, dict):
                    # Look for events array
                    for key in ['events', 'data', 'items']:
                        if key in data and isinstance(data[key], list) and data[key]:
                            first_event = data[key][0]
                            if isinstance(first_event, dict):
                                # Try common ID fields
                                for id_key in ['id', 'event_id', 'eventId', 'matchId', 'gameId']:
                                    if id_key in first_event:
                                        return str(first_event[id_key])

                elif isinstance(data, list) and data:
                    first_event = data[0]
                    if isinstance(first_event, dict):
                        for id_key in ['id', 'event_id', 'eventId', 'matchId', 'gameId']:
                            if id_key in first_event:
                                return str(first_event[id_key])

        return None

    def _print_summary(self, results: list) -> None:
        """
        Print test summary.

        Args:
            results: List of test results
        """
        print("\n" + "="*70)
        print("TEST SUMMARY")
        print("="*70)

        passed = 0
        failed = 0

        for result in results:
            status = "✓ PASS" if result['success'] else "✗ FAIL"
            error = f" - {result['error']}" if result['error'] else ""
            print(f"{status} | {result['name']}{error}")

            if result['success']:
                passed += 1
            else:
                failed += 1

        print("="*70)
        print(f"Total: {len(results)} | Passed: {passed} | Failed: {failed}")
        print("="*70)

        if failed > 0:
            print("\n⚠️  Some endpoints failed!")
            print("Please check:")
            print("  1. Are the endpoint URLs correct in config.json?")
            print("  2. Do the endpoints require authentication?")
            print("  3. Are you being rate-limited?")
            print("  4. Is the website accessible?")
            print("\nRefer to DISCOVERY.md for help finding the correct endpoints.")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Test Espacejeux API endpoints')
    parser.add_argument(
        '--config',
        type=str,
        default='config.json',
        help='Path to configuration file'
    )
    parser.add_argument(
        '--save-responses',
        action='store_true',
        help='Save responses to files for inspection'
    )

    args = parser.parse_args()

    # Load config
    try:
        config = ScraperUtils.load_config(args.config)
    except FileNotFoundError:
        print(f"ERROR: Configuration file not found: {args.config}")
        return 1
    except Exception as e:
        print(f"ERROR: Failed to load configuration: {e}")
        return 1

    # Check for placeholder endpoints
    endpoints = config['endpoints']
    has_placeholder = any('PLACEHOLDER' in str(v) for v in endpoints.values())

    if has_placeholder:
        print("\n⚠️  WARNING: Your config.json contains PLACEHOLDER values!")
        print("Please follow DISCOVERY.md to find the actual API endpoints first.")
        print("\nSteps:")
        print("  1. Open https://miseojeuplus.espacejeux.com/sports/en/")
        print("  2. Open browser DevTools (F12)")
        print("  3. Go to Network tab")
        print("  4. Look for API calls when clicking on events")
        print("  5. Update config.json with the real endpoint paths")
        print("\nDo you want to continue anyway? (y/N): ", end='')

        response = input().strip().lower()
        if response != 'y':
            print("Exiting. Please update config.json first.")
            return 0

    # Run tests
    tester = EndpointTester(config)
    try:
        asyncio.run(tester.run_tests())
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        return 0
    except Exception as e:
        print(f"\nERROR: {e}")
        return 1

    return 0


if __name__ == '__main__':
    exit(main())
