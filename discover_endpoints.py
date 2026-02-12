#!/usr/bin/env python3
"""
Automated API Endpoint Discovery using Playwright
Discovers Espacejeux API endpoints by monitoring network traffic
"""

import asyncio
import json
import re
from typing import Dict, List, Set, Any, Optional
from urllib.parse import urlparse, parse_qs
from datetime import datetime
from playwright.async_api import async_playwright, Page, Route, Request
import argparse


class EndpointDiscoverer:
    """Automatically discover API endpoints using browser automation."""

    def __init__(self, target_url: str = "https://miseojeuplus.espacejeux.com/sports/en/"):
        """
        Initialize the endpoint discoverer.

        Args:
            target_url: URL to analyze
        """
        self.target_url = target_url
        self.discovered_endpoints: Dict[str, List[Dict[str, Any]]] = {
            'live_events': [],
            'prematch_events': [],
            'event_details': [],
            'odds': [],
            'sports_list': [],
            'other': []
        }
        self.all_requests: List[Dict[str, Any]] = []
        self.api_calls: Set[str] = set()

    def categorize_endpoint(self, url: str, method: str) -> Optional[str]:
        """
        Categorize an API endpoint based on URL patterns.

        Args:
            url: Request URL
            method: HTTP method

        Returns:
            Category name or None
        """
        url_lower = url.lower()
        path = urlparse(url).path.lower()

        # Live events patterns
        if any(keyword in url_lower for keyword in ['live', 'inplay', 'in-play', 'in_play']):
            if any(keyword in path for keyword in ['event', 'match', 'game', 'fixture']):
                return 'live_events'

        # Pre-match events patterns
        if any(keyword in url_lower for keyword in ['prematch', 'pre-match', 'pre_match', 'upcoming', 'fixture']):
            return 'prematch_events'

        # Event details (with ID in path)
        if re.search(r'/event[s]?/\d+', path) or re.search(r'/match[es]*/\d+', path):
            return 'event_details'

        # Odds endpoints
        if any(keyword in url_lower for keyword in ['odd', 'market', 'bet', 'line']):
            return 'odds'

        # Sports list
        if re.search(r'/sport[s]?/?$', path) or 'categories' in path:
            return 'sports_list'

        # Events endpoints (generic)
        if 'event' in path and method == 'GET':
            # Could be either live or prematch, categorize as other for now
            return 'prematch_events'

        return 'other'

    async def capture_request(self, request: Request):
        """
        Capture and analyze network request.

        Args:
            request: Playwright request object
        """
        url = request.url
        method = request.method
        resource_type = request.resource_type

        # Only capture API calls (XHR/Fetch)
        if resource_type not in ['xhr', 'fetch']:
            return

        # Only capture JSON responses
        if 'json' not in request.headers.get('accept', '').lower():
            return

        # Parse URL
        parsed = urlparse(url)

        # Only capture same-origin or API calls
        if 'espacejeux.com' not in parsed.netloc and parsed.netloc != '':
            return

        # Store request info
        request_info = {
            'url': url,
            'method': method,
            'path': parsed.path,
            'query': dict(parse_qs(parsed.query)),
            'headers': dict(request.headers),
            'timestamp': datetime.now().isoformat()
        }

        self.all_requests.append(request_info)
        self.api_calls.add(url)

        # Categorize
        category = self.categorize_endpoint(url, method)
        if category:
            self.discovered_endpoints[category].append(request_info)
            print(f"[{category.upper()}] {method} {parsed.path}")

    async def discover(self, headless: bool = False, timeout: int = 30):
        """
        Run the discovery process.

        Args:
            headless: Run browser in headless mode
            timeout: How long to wait for interactions (seconds)
        """
        print("=" * 80)
        print("ESPACEJEUX API ENDPOINT DISCOVERY")
        print("=" * 80)
        print(f"Target URL: {self.target_url}")
        print(f"Headless mode: {headless}")
        print(f"Discovery timeout: {timeout}s")
        print("=" * 80)

        async with async_playwright() as p:
            print("\nLaunching browser...")
            browser = await p.chromium.launch(headless=headless)
            context = await browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                viewport={'width': 1920, 'height': 1080}
            )

            page = await context.new_page()

            # Set up request interception
            page.on('request', self.capture_request)

            try:
                print(f"\nNavigating to {self.target_url}...")
                await page.goto(self.target_url, wait_until='networkidle', timeout=60000)
                print("Page loaded!")

                # Wait for initial content
                await asyncio.sleep(3)

                print("\n" + "=" * 80)
                print("INTERACTING WITH PAGE TO DISCOVER ENDPOINTS")
                print("=" * 80)

                # Interaction 1: Look for live events
                print("\n[1/6] Looking for live events...")
                await self._find_and_click_live(page)
                await asyncio.sleep(4)

                # Interaction 2: Browse sports
                print("\n[2/6] Browsing different sports...")
                await self._browse_sports(page)
                await asyncio.sleep(3)

                # Interaction 3: Click on events
                print("\n[3/6] Clicking on individual events...")
                await self._click_events(page)
                await asyncio.sleep(3)

                # Interaction 4: Look for upcoming/prematch
                print("\n[4/6] Looking for upcoming events...")
                await self._find_prematch(page)
                await asyncio.sleep(3)

                # Interaction 5: Explore odds/markets
                print("\n[5/6] Exploring odds and markets...")
                await self._explore_odds(page)
                await asyncio.sleep(3)

                # Interaction 6: Scroll and trigger lazy loading
                print("\n[6/6] Scrolling to trigger lazy loading...")
                await self._scroll_page(page)
                await asyncio.sleep(2)

                print("\n✓ Discovery complete!")

            except Exception as e:
                print(f"\n⚠ Error during discovery: {e}")

            finally:
                await browser.close()

        # Analyze and report findings
        self._analyze_findings()

    async def _find_and_click_live(self, page: Page):
        """Try to find and click live events section."""
        live_selectors = [
            'text=/live/i',
            'text=/en direct/i',
            'a:has-text("Live")',
            'a:has-text("En direct")',
            '[href*="live"]',
            'button:has-text("Live")',
            '.live',
            '#live'
        ]

        for selector in live_selectors:
            try:
                element = page.locator(selector).first
                if await element.is_visible(timeout=2000):
                    print(f"   Found live section: {selector}")
                    await element.click()
                    await asyncio.sleep(2)
                    return
            except:
                continue

        print("   ⊘ Live section not found")

    async def _browse_sports(self, page: Page):
        """Click on different sports to trigger API calls."""
        sport_keywords = ['soccer', 'football', 'basketball', 'hockey', 'tennis', 'baseball']

        for sport in sport_keywords:
            try:
                # Try multiple selector patterns
                selectors = [
                    f'text=/{sport}/i',
                    f'a:has-text("{sport}")',
                    f'[data-sport*="{sport}"]',
                ]

                for selector in selectors:
                    try:
                        element = page.locator(selector).first
                        if await element.is_visible(timeout=1000):
                            print(f"   Clicking: {sport}")
                            await element.click()
                            await asyncio.sleep(2)
                            break
                    except:
                        continue

            except Exception as e:
                continue

    async def _click_events(self, page: Page):
        """Click on event listings to get detail endpoints."""
        try:
            # Look for clickable events
            event_selectors = [
                '.event',
                '.match',
                '.game',
                '[class*="event"]',
                '[class*="match"]',
                'a[href*="event"]',
            ]

            clicked = 0
            for selector in event_selectors:
                try:
                    elements = page.locator(selector)
                    count = await elements.count()

                    # Click first 2-3 events
                    for i in range(min(3, count)):
                        try:
                            await elements.nth(i).click()
                            clicked += 1
                            print(f"   Clicked event {clicked}")
                            await asyncio.sleep(2)

                            # Go back
                            await page.go_back(wait_until='networkidle')
                            await asyncio.sleep(1)
                        except:
                            continue

                    if clicked >= 3:
                        break
                except:
                    continue

            if clicked == 0:
                print("   ⊘ No events found to click")

        except Exception as e:
            print(f"   Error clicking events: {e}")

    async def _find_prematch(self, page: Page):
        """Find pre-match/upcoming events section."""
        prematch_selectors = [
            'text=/upcoming/i',
            'text=/prematch/i',
            'text=/à venir/i',
            'a:has-text("Upcoming")',
            '[href*="prematch"]',
            '[href*="upcoming"]',
        ]

        for selector in prematch_selectors:
            try:
                element = page.locator(selector).first
                if await element.is_visible(timeout=2000):
                    print(f"   Found prematch section: {selector}")
                    await element.click()
                    await asyncio.sleep(2)
                    return
            except:
                continue

        print("   ⊘ Prematch section not found")

    async def _explore_odds(self, page: Page):
        """Click on odds/markets to trigger odds endpoints."""
        odds_selectors = [
            '.odds',
            '.market',
            '[class*="odds"]',
            '[class*="market"]',
            'button:has-text("Odds")',
        ]

        for selector in odds_selectors:
            try:
                elements = page.locator(selector)
                count = await elements.count()

                if count > 0:
                    await elements.first.click()
                    print(f"   Clicked odds/market")
                    await asyncio.sleep(2)
                    return
            except:
                continue

        print("   ⊘ No odds/markets found to click")

    async def _scroll_page(self, page: Page):
        """Scroll page to trigger lazy-loaded content."""
        try:
            for i in range(3):
                await page.evaluate("window.scrollBy(0, window.innerHeight)")
                await asyncio.sleep(1)
            print("   ✓ Scrolled page")
        except:
            print("   ⊘ Could not scroll")

    def _analyze_findings(self):
        """Analyze and display discovered endpoints."""
        print("\n" + "=" * 80)
        print("DISCOVERY RESULTS")
        print("=" * 80)

        total_requests = len(self.all_requests)
        print(f"\nTotal API requests captured: {total_requests}")

        if total_requests == 0:
            print("\n⚠ WARNING: No API requests were captured!")
            print("\nPossible reasons:")
            print("  1. The website might use different technology (WebSocket, GraphQL)")
            print("  2. The page requires login or cookies")
            print("  3. The endpoints might be obfuscated")
            print("  4. Network requests might be blocked")
            print("\nPlease try manual discovery using DISCOVERY.md")
            return

        # Display findings by category
        for category, requests in self.discovered_endpoints.items():
            if requests:
                print(f"\n{category.upper().replace('_', ' ')} ({len(requests)} endpoints):")
                print("-" * 80)

                # Get unique endpoints
                unique_paths = {}
                for req in requests:
                    path = req['path']
                    if path not in unique_paths:
                        unique_paths[path] = req

                for path, req in unique_paths.items():
                    print(f"  {req['method']} {path}")
                    if req['query']:
                        print(f"      Query params: {list(req['query'].keys())}")

        # Suggest best endpoints
        print("\n" + "=" * 80)
        print("RECOMMENDED ENDPOINTS FOR CONFIG.JSON")
        print("=" * 80)

        recommendations = self._get_recommendations()

        print("\nUpdate your config.json with these values:\n")
        print(json.dumps(recommendations, indent=2))

        # Save detailed report
        self._save_report(recommendations)

    def _get_recommendations(self) -> Dict[str, str]:
        """
        Get recommended endpoints for config.json.

        Returns:
            Dictionary of endpoint recommendations
        """
        recommendations = {}

        # Live events
        if self.discovered_endpoints['live_events']:
            best = self._pick_best_endpoint(self.discovered_endpoints['live_events'])
            recommendations['live_events'] = urlparse(best['url']).path
        else:
            recommendations['live_events'] = "/api/PLACEHOLDER/live/events"

        # Pre-match events
        if self.discovered_endpoints['prematch_events']:
            best = self._pick_best_endpoint(self.discovered_endpoints['prematch_events'])
            recommendations['prematch_events'] = urlparse(best['url']).path
        else:
            recommendations['prematch_events'] = "/api/PLACEHOLDER/events"

        # Event details
        if self.discovered_endpoints['event_details']:
            best = self._pick_best_endpoint(self.discovered_endpoints['event_details'])
            path = urlparse(best['url']).path
            # Replace ID with placeholder
            path = re.sub(r'/\d+', '/{event_id}', path)
            recommendations['event_details'] = path
        else:
            recommendations['event_details'] = "/api/PLACEHOLDER/event/{event_id}"

        # Odds
        if self.discovered_endpoints['odds']:
            best = self._pick_best_endpoint(self.discovered_endpoints['odds'])
            path = urlparse(best['url']).path
            path = re.sub(r'/\d+', '/{event_id}', path)
            recommendations['odds_by_event'] = path
        else:
            recommendations['odds_by_event'] = "/api/PLACEHOLDER/odds/{event_id}"

        # Sports list
        if self.discovered_endpoints['sports_list']:
            best = self._pick_best_endpoint(self.discovered_endpoints['sports_list'])
            recommendations['sports_list'] = urlparse(best['url']).path
        else:
            recommendations['sports_list'] = "/api/PLACEHOLDER/sports"

        return recommendations

    def _pick_best_endpoint(self, endpoints: List[Dict]) -> Dict:
        """Pick the best endpoint from a list (shortest path usually)."""
        return min(endpoints, key=lambda x: len(x['path']))

    def _save_report(self, recommendations: Dict[str, str]):
        """Save detailed discovery report."""
        report = {
            'discovery_date': datetime.now().isoformat(),
            'target_url': self.target_url,
            'total_requests': len(self.all_requests),
            'recommendations': recommendations,
            'all_requests': self.all_requests,
            'categorized_endpoints': {
                k: [req['url'] for req in v]
                for k, v in self.discovered_endpoints.items()
                if v
            }
        }

        report_path = 'endpoint_discovery_report.json'
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        print(f"\n✓ Detailed report saved to: {report_path}")


async def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Discover Espacejeux API endpoints automatically')
    parser.add_argument(
        '--url',
        type=str,
        default='https://miseojeuplus.espacejeux.com/sports/en/',
        help='Target URL to analyze'
    )
    parser.add_argument(
        '--headless',
        action='store_true',
        help='Run browser in headless mode (no GUI)'
    )
    parser.add_argument(
        '--timeout',
        type=int,
        default=30,
        help='Discovery timeout in seconds'
    )
    parser.add_argument(
        '--auto-update',
        action='store_true',
        help='Automatically update config.json with discovered endpoints'
    )

    args = parser.parse_args()

    # Run discovery
    discoverer = EndpointDiscoverer(args.url)
    await discoverer.discover(headless=args.headless, timeout=args.timeout)

    # Auto-update config if requested
    if args.auto_update and discoverer.all_requests:
        print("\n" + "=" * 80)
        print("AUTO-UPDATING CONFIG.JSON")
        print("=" * 80)

        try:
            # Load current config
            with open('config.json', 'r') as f:
                config = json.load(f)

            # Update endpoints
            recommendations = discoverer._get_recommendations()
            config['endpoints'].update(recommendations)

            # Save backup
            backup_path = f'config.json.backup.{datetime.now().strftime("%Y%m%d_%H%M%S")}'
            with open(backup_path, 'w') as f:
                json.dump(config, f, indent=2)
            print(f"✓ Backup saved to: {backup_path}")

            # Save updated config
            with open('config.json', 'w') as f:
                json.dump(config, f, indent=2)
            print("✓ config.json updated with discovered endpoints")

        except Exception as e:
            print(f"⚠ Could not auto-update config.json: {e}")


if __name__ == '__main__':
    asyncio.run(main())
