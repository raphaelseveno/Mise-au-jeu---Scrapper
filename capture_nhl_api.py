#!/usr/bin/env python3
"""
Advanced browser capture for NHL API - waits for actual data to load.
"""

import asyncio
import json
from playwright.async_api import async_playwright
from urllib.parse import urlparse, parse_qs
import re


async def capture_nhl_api_detailed():
    """Capture NHL API calls with detailed request/response data."""

    print("=" * 80)
    print("ADVANCED NHL API CAPTURE")
    print("=" * 80)

    url = "https://miseojeuplus.espacejeux.com/sports/ice-hockey/nhl"

    captured_data = []

    async with async_playwright() as p:
        print("\nLaunching browser...")
        browser = await p.chromium.launch(headless=False)  # Non-headless to see what's happening
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )

        page = await context.new_page()

        # Capture detailed request/response data
        async def handle_response(response):
            """Capture API responses with body."""
            try:
                url_parsed = urlparse(response.url)

                # Focus on content API calls
                if 'content-service' in response.url or 'mojp-sgdigital' in response.url:
                    if response.status == 200:
                        content_type = response.headers.get('content-type', '')

                        if 'application/json' in content_type:
                            try:
                                body = await response.json()

                                # Check if this response contains event-like data
                                body_str = json.dumps(body).lower()
                                has_events = any(word in body_str for word in [
                                    'event', 'match', 'game', 'team', 'odds', 'market'
                                ])

                                if has_events:
                                    # Parse query parameters
                                    query_params = parse_qs(url_parsed.query)

                                    captured_data.append({
                                        'url': response.url,
                                        'path': url_parsed.path,
                                        'method': response.request.method,
                                        'status': response.status,
                                        'query_params': {k: v[0] if len(v) == 1 else v
                                                        for k, v in query_params.items()},
                                        'body_size': len(json.dumps(body)),
                                        'body': body
                                    })

                                    print(f"\n✓ [CAPTURED] {response.request.method} {url_parsed.path}")
                                    print(f"  Query: {dict(query_params)}")
                                    print(f"  Size: {len(json.dumps(body))} bytes")

                            except:
                                pass

            except Exception as e:
                pass

        page.on('response', handle_response)

        try:
            print(f"\nNavigating to: {url}")
            await page.goto(url, wait_until='networkidle', timeout=60000)

            print("\nWaiting for page to fully load...")
            await asyncio.sleep(10)  # Wait longer for all data to load

            # Try clicking on events if visible
            print("\nTrying to interact with page...")
            try:
                # Look for event elements and click them to trigger detail loads
                await page.evaluate("""
                    // Scroll to load lazy content
                    window.scrollTo(0, document.body.scrollHeight / 2);
                """)
                await asyncio.sleep(3)

                await page.evaluate("""
                    window.scrollTo(0, document.body.scrollHeight);
                """)
                await asyncio.sleep(3)

            except:
                pass

            print(f"\n✓ Captured {len(captured_data)} relevant API calls")

        except Exception as e:
            print(f"Warning during page load: {e}")

        finally:
            await browser.close()

    # Analyze captured data
    print("\n" + "=" * 80)
    print("ANALYSIS")
    print("=" * 80)

    if not captured_data:
        print("\n⚠ No event data captured!")
        print("\nThis could mean:")
        print("  1. The page didn't load NHL events")
        print("  2. Events are loaded differently")
        print("  3. Need to wait longer or interact differently")
        return None

    # Group by endpoint
    endpoints = {}
    for item in captured_data:
        path = item['path']
        if path not in endpoints:
            endpoints[path] = []
        endpoints[path].append(item)

    print(f"\n✓ Found {len(endpoints)} unique endpoints:\n")

    for path, calls in endpoints.items():
        print(f"\n{path} ({len(calls)} calls)")

        # Show first call details
        first_call = calls[0]
        print(f"  Method: {first_call['method']}")
        print(f"  Query params: {first_call['query_params']}")
        print(f"  Response size: {first_call['body_size']} bytes")

        # Analyze response structure
        body = first_call['body']
        if isinstance(body, dict):
            if 'data' in body:
                data = body['data']
                if isinstance(data, dict):
                    print(f"  Data keys: {list(data.keys())}")

                    # Look for events
                    for key in data.keys():
                        value = data[key]
                        if isinstance(value, list):
                            print(f"    - {key}: list with {len(value)} items")
                        elif isinstance(value, dict):
                            print(f"    - {key}: dict with {len(value)} keys")

        # Save this endpoint's data
        filename = f"nhl_captured_{path.replace('/', '_')}.json"
        with open(filename, 'w') as f:
            json.dump(calls, f, indent=2)
        print(f"  ✓ Saved to: {filename}")

    # Create summary with working endpoints
    summary = {
        'total_calls': len(captured_data),
        'unique_endpoints': len(endpoints),
        'endpoints': []
    }

    for path, calls in endpoints.items():
        first = calls[0]
        summary['endpoints'].append({
            'path': path,
            'full_url': first['url'],
            'method': first['method'],
            'query_params': first['query_params'],
            'call_count': len(calls)
        })

    with open('nhl_api_working_endpoints.json', 'w') as f:
        json.dump(summary, f, indent=2)

    print("\n" + "=" * 80)
    print("✓ Summary saved to: nhl_api_working_endpoints.json")
    print("=" * 80)

    return summary


if __name__ == '__main__':
    asyncio.run(capture_nhl_api_detailed())
