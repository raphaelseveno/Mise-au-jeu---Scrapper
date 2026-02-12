#!/usr/bin/env python3
"""
Test fetching actual NHL events data.
"""

import requests
import json
import warnings

warnings.filterwarnings('ignore', message='Unverified HTTPS request')


def test_events_endpoints():
    """Test different endpoints to find NHL events."""

    print("=" * 80)
    print("TESTING NHL EVENTS ENDPOINTS")
    print("=" * 80)

    session = requests.Session()
    session.verify = False

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'en-US,en;q=0.9,fr;q=0.8',
        'Referer': 'https://miseojeuplus.espacejeux.com/',
        'Origin': 'https://miseojeuplus.espacejeux.com'
    }

    base_url = "https://content.mojp-sgdigital-jel.com/content-service/api/v1/q"

    # Different endpoints to try
    endpoints_to_test = [
        # Using the NHL node ID (574) we discovered
        {
            'name': 'Event Groups by Node',
            'path': '/event-groups',
            'params': {
                'drilldownTagIds': '574',  # NHL node ID
                'lang': 'fr-CA',
                'channel': 'I',
                'eventState': 'OPEN_EVENT'
            }
        },
        {
            'name': 'Events by Node',
            'path': '/events',
            'params': {
                'drilldownTagIds': '574',
                'lang': 'fr-CA',
                'channel': 'I',
                'eventState': 'OPEN_EVENT'
            }
        },
        {
            'name': 'Featured Events NHL',
            'path': '/featured-event-groups',
            'params': {
                'drilldownTagIds': '574',
                'lang': 'fr-CA',
                'channel': 'I'
            }
        },
        # Try with ice-hockey tag (8)
        {
            'name': 'Events - Ice Hockey',
            'path': '/events',
            'params': {
                'drilldownTagIds': '8',
                'lang': 'fr-CA',
                'channel': 'I',
                'eventState': 'OPEN_EVENT'
            }
        },
        # Try filtered event list
        {
            'name': 'Filtered Events NHL',
            'path': '/filtered-event-list',
            'params': {
                'drilldownTagIds': '574',
                'lang': 'fr-CA',
                'channel': 'I',
                'eventState': 'OPEN_EVENT'
            }
        },
        # Try with content path
        {
            'name': 'Content - NHL',
            'path': '/content',
            'params': {
                'nodeId': '574',
                'lang': 'fr-CA',
                'channel': 'I'
            }
        }
    ]

    successful_endpoints = []

    for endpoint_config in endpoints_to_test:
        name = endpoint_config['name']
        path = endpoint_config['path']
        params = endpoint_config['params']

        url = f"{base_url}{path}"

        print(f"\n{'=' * 80}")
        print(f"Testing: {name}")
        print(f"URL: {url}")
        print(f"Params: {params}")
        print("=" * 80)

        try:
            response = session.get(url, params=params, headers=headers, timeout=30)
            print(f"Status: {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                print(f"✓ SUCCESS - Response size: {len(response.text)} bytes")

                # Analyze response
                if isinstance(data, dict):
                    print(f"Response keys: {list(data.keys())}")

                    # Look for events
                    if 'data' in data:
                        data_content = data['data']
                        if isinstance(data_content, dict):
                            print(f"Data keys: {list(data_content.keys())}")

                            # Check for various event structures
                            for key in ['events', 'eventGroups', 'items', 'matches']:
                                if key in data_content:
                                    items = data_content[key]
                                    if isinstance(items, list):
                                        print(f"✓✓ Found '{key}' with {len(items)} items!")

                                        if len(items) > 0:
                                            print(f"\nFirst item preview:")
                                            first_item = items[0]
                                            if isinstance(first_item, dict):
                                                for k, v in list(first_item.items())[:10]:
                                                    val_str = str(v)[:50]
                                                    print(f"  {k}: {val_str}")

                                            # Save successful response
                                            filename = f"nhl_events_{name.replace(' ', '_').lower()}.json"
                                            with open(filename, 'w') as f:
                                                json.dump(data, f, indent=2)
                                            print(f"\n✓ Saved to: {filename}")

                                            successful_endpoints.append({
                                                'name': name,
                                                'url': url,
                                                'params': params,
                                                'event_count': len(items)
                                            })

                    # Check if data itself is a list
                    if isinstance(data.get('data'), list) and len(data['data']) > 0:
                        print(f"✓✓ Data is a list with {len(data['data'])} items")

                        filename = f"nhl_events_{name.replace(' ', '_').lower()}.json"
                        with open(filename, 'w') as f:
                            json.dump(data, f, indent=2)
                        print(f"✓ Saved to: {filename}")

                        successful_endpoints.append({
                            'name': name,
                            'url': url,
                            'params': params,
                            'event_count': len(data['data'])
                        })

            elif response.status_code == 404:
                print("✗ Not Found (404)")
            else:
                print(f"✗ Failed with status {response.status_code}")
                print(f"Response: {response.text[:200]}")

        except Exception as e:
            print(f"✗ Error: {e}")

    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)

    if successful_endpoints:
        print(f"\n✓ Found {len(successful_endpoints)} working endpoint(s):\n")
        for endpoint in successful_endpoints:
            print(f"  {endpoint['name']}:")
            print(f"    URL: {endpoint['url']}")
            print(f"    Events: {endpoint['event_count']}")
            print()

        # Save summary
        with open('nhl_endpoints_summary.json', 'w') as f:
            json.dump(successful_endpoints, f, indent=2)
        print("✓ Summary saved to: nhl_endpoints_summary.json")

    else:
        print("\n⚠ No working endpoints found.")
        print("\nRecommendation: Use browser DevTools to capture the actual API calls")
        print("when viewing NHL games on the website.")


if __name__ == '__main__':
    test_events_endpoints()
