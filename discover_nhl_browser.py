#!/usr/bin/env python3
"""
Discover NHL API endpoints using browser automation.
This bypasses SSL issues by using a real browser.
"""

import asyncio
import json
from playwright.async_api import async_playwright
from urllib.parse import urlparse
import re


async def discover_nhl_with_browser():
    """Use Playwright to capture API calls made by the NHL page."""

    print("=" * 80)
    print("NHL API ENDPOINT DISCOVERY (Browser Method)")
    print("=" * 80)
    print("\nThis method uses a real browser to capture API calls.\n")

    url = "https://miseojeuplus.espacejeux.com/sports/ice-hockey/nhl"

    captured_requests = []
    api_endpoints = set()

    async with async_playwright() as p:
        # Launch browser
        print("Launching browser...")
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )

        page = await context.new_page()

        # Set up request interception to capture API calls
        def handle_request(request):
            url_parsed = urlparse(request.url)

            # Capture API-related requests
            if any(keyword in request.url.lower() for keyword in
                   ['api', 'feed', 'sportsbook', 'event', 'odds', 'market']):
                captured_requests.append({
                    'url': request.url,
                    'method': request.method,
                    'resource_type': request.resource_type,
                    'path': url_parsed.path
                })
                print(f"  [API] {request.method} {request.url}")

        def handle_response(response):
            """Capture API responses."""
            url_parsed = urlparse(response.url)

            if any(keyword in response.url.lower() for keyword in
                   ['api', 'feed', 'sportsbook', 'event', 'odds', 'market']):
                if response.status == 200:
                    api_endpoints.add(url_parsed.path)

        page.on('request', handle_request)
        page.on('response', handle_response)

        try:
            print(f"Navigating to: {url}\n")
            print("Capturing API requests...\n")

            # Navigate and wait for network to be idle
            await page.goto(url, wait_until='networkidle', timeout=60000)

            # Wait a bit more to capture any delayed requests
            print("\nWaiting for additional requests...")
            await asyncio.sleep(5)

            # Try scrolling to trigger more data loading
            print("Scrolling to load more data...")
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await asyncio.sleep(2)

        except Exception as e:
            print(f"Warning: {e}")
            print("Proceeding with captured data...\n")

        finally:
            await browser.close()

    # Analyze captured requests
    print("\n" + "=" * 80)
    print("CAPTURED API REQUESTS")
    print("=" * 80)

    if not captured_requests:
        print("\n⚠ No API requests captured!")
        print("\nPossible reasons:")
        print("  1. The page uses a different data loading mechanism")
        print("  2. Data is embedded in the initial HTML")
        print("  3. The page requires authentication")
        return None

    print(f"\n✓ Captured {len(captured_requests)} API-related requests\n")

    # Categorize endpoints
    categorized = {
        'events': [],
        'odds': [],
        'markets': [],
        'sports': [],
        'ice_hockey': [],
        'nhl': [],
        'other': []
    }

    for req in captured_requests:
        path = req['path']
        path_lower = path.lower()

        if 'nhl' in path_lower:
            categorized['nhl'].append(req)
        elif 'ice-hockey' in path_lower or 'icehockey' in path_lower:
            categorized['ice_hockey'].append(req)
        elif 'event' in path_lower or 'match' in path_lower or 'game' in path_lower:
            categorized['events'].append(req)
        elif 'odd' in path_lower:
            categorized['odds'].append(req)
        elif 'market' in path_lower:
            categorized['markets'].append(req)
        elif 'sport' in path_lower:
            categorized['sports'].append(req)
        else:
            categorized['other'].append(req)

    # Display categorized
    for category, requests in categorized.items():
        if requests:
            print(f"\n{category.upper().replace('_', ' ')} ({len(requests)} requests):")
            unique_paths = list(set([r['path'] for r in requests]))
            for path in unique_paths[:10]:  # Show max 10 per category
                # Find example request
                example = next(r for r in requests if r['path'] == path)
                print(f"  [{example['method']}] {path}")

    # Generate recommendations
    print("\n" + "=" * 80)
    print("ENDPOINT RECOMMENDATIONS")
    print("=" * 80)

    recommendations = {}

    # Try to find NHL-specific endpoints
    if categorized['nhl']:
        print("\n✓ Found NHL-specific endpoints!")
        for req in categorized['nhl']:
            print(f"  {req['path']}")
            recommendations['nhl_endpoint'] = req['path']

    if categorized['ice_hockey']:
        print("\n✓ Found Ice Hockey endpoints!")
        for req in categorized['ice_hockey'][:3]:
            print(f"  {req['path']}")

    if categorized['events']:
        # Find generic event endpoint
        event_paths = [r['path'] for r in categorized['events']]
        # Replace IDs with placeholders
        for path in event_paths[:3]:
            generic_path = re.sub(r'/\d+', '/{event_id}', path)
            recommendations['event_details'] = generic_path
            print(f"\nEvent endpoint pattern: {generic_path}")

    if categorized['odds']:
        odds_paths = [r['path'] for r in categorized['odds']]
        for path in odds_paths[:3]:
            generic_path = re.sub(r'/\d+', '/{event_id}', path)
            recommendations['odds_by_event'] = generic_path
            print(f"Odds endpoint pattern: {generic_path}")

    # Save detailed report
    report = {
        'url_analyzed': url,
        'total_requests_captured': len(captured_requests),
        'categorized': {k: [r['path'] for r in v] for k, v in categorized.items() if v},
        'recommendations': recommendations,
        'all_requests': [
            {
                'method': r['method'],
                'url': r['url'],
                'path': r['path']
            }
            for r in captured_requests
        ]
    }

    with open('nhl_discovery_report.json', 'w') as f:
        json.dump(report, f, indent=2)

    print(f"\n✓ Detailed report saved to: nhl_discovery_report.json")

    print("\n" + "=" * 80)
    print("RECOMMENDED CONFIG")
    print("=" * 80)
    if recommendations:
        print("\nAdd these to your config.json endpoints section:")
        print(json.dumps(recommendations, indent=2))
    else:
        print("\n⚠ Could not automatically determine endpoint patterns.")
        print("Check nhl_discovery_report.json for all captured requests.")

    return report


if __name__ == '__main__':
    asyncio.run(discover_nhl_with_browser())
