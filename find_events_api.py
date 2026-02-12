#!/usr/bin/env python3
"""
Capture ALL API calls to find where events are loaded from.
"""

import asyncio
import json
from playwright.async_api import async_playwright
from urllib.parse import urlparse


async def find_events_api():
    """Monitor all network traffic to find events API."""

    print("=" * 80)
    print("MONITORING ALL NETWORK CALLS FOR NHL PAGE")
    print("=" * 80)

    url = "https://miseojeuplus.espacejeux.com/sports/ice-hockey/nhl"

    all_requests = []
    json_responses = []

    async with async_playwright() as p:
        print("\nLaunching browser (visible mode)...")
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        )

        page = await context.new_page()

        # Monitor ALL requests
        def on_request(request):
            all_requests.append({
                'url': request.url,
                'method': request.method,
                'resource_type': request.resource_type
            })

        # Monitor ALL responses
        async def on_response(response):
            try:
                content_type = response.headers.get('content-type', '')

                if 'application/json' in content_type and response.status == 200:
                    try:
                        body = await response.json()
                        json_responses.append({
                            'url': response.url,
                            'method': response.request.method,
                            'status': response.status,
                            'size': len(json.dumps(body)),
                            'body': body
                        })

                        # Print in real-time
                        url_parsed = urlparse(response.url)
                        print(f"[JSON] {response.request.method} {url_parsed.netloc}{url_parsed.path}")

                    except:
                        pass

            except:
                pass

        page.on('request', on_request)
        page.on('response', on_response)

        try:
            print(f"\nNavigating to: {url}\n")
            print("Watching network traffic...")
            print("-" * 80)

            await page.goto(url, wait_until='networkidle', timeout=90000)

            print("\n-" * 40)
            print("Waiting for additional lazy-loaded content...")
            await asyncio.sleep(8)

            print("Scrolling page...")
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
            await asyncio.sleep(3)

            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await asyncio.sleep(5)

            print("\n-" * 40)
            print(f"\n✓ Captured {len(all_requests)} total requests")
            print(f"✓ Captured {len(json_responses)} JSON responses")

        finally:
            # Keep browser open to manually inspect if needed
            print("\n" + "=" * 80)
            print("Browser will stay open for 15 seconds for manual inspection...")
            print("Press Ctrl+C to close early")
            print("=" * 80)
            try:
                await asyncio.sleep(15)
            except:
                pass

            await browser.close()

    # Analyze all JSON responses
    print("\n" + "=" * 80)
    print("ANALYZING JSON RESPONSES")
    print("=" * 80)

    for i, resp in enumerate(json_responses):
        print(f"\n[{i+1}] {resp['method']} {resp['url'][:100]}")
        print(f"    Size: {resp['size']} bytes")

        # Check body for interesting data
        body = resp['body']
        body_str = json.dumps(body).lower()

        # Look for indicators of event data
        indicators = {
            'teams': body_str.count('team'),
            'events': body_str.count('event'),
            'matches': body_str.count('match'),
            'games': body_str.count('game'),
            'odds': body_str.count('odd'),
            'markets': body_str.count('market'),
            'fixtures': body_str.count('fixture')
        }

        relevant_indicators = {k: v for k, v in indicators.items() if v > 0}
        if relevant_indicators:
            print(f"    Contains: {relevant_indicators}")

            # If this looks like event data, save it
            if any(v > 5 for v in relevant_indicators.values()):
                filename = f"potential_events_api_{i+1}.json"
                with open(filename, 'w') as f:
                    json.dump(resp, f, indent=2)
                print(f"    ✓✓ SAVED (looks like events!) -> {filename}")

    # Save all JSON responses
    with open('all_json_responses.json', 'w') as f:
        json.dump(json_responses, f, indent=2)

    print("\n" + "=" * 80)
    print("✓ All JSON responses saved to: all_json_responses.json")
    print("=" * 80)

    # Summary
    print("\nAPI ENDPOINTS SUMMARY:")
    unique_urls = set(r['url'].split('?')[0] for r in json_responses)
    for url in sorted(unique_urls):
        print(f"  {url}")

    return json_responses


if __name__ == '__main__':
    asyncio.run(find_events_api())
