#!/usr/bin/env python3
"""
Test the discovered NHL API endpoints.
"""

import requests
import json
from urllib.parse import urlencode
import warnings

# Suppress SSL warnings
warnings.filterwarnings('ignore', message='Unverified HTTPS request')


def test_drilldown_api():
    """Test the drilldown-tree API endpoint."""

    print("=" * 80)
    print("TESTING NHL API ENDPOINTS")
    print("=" * 80)

    # The main API endpoint discovered
    base_url = "https://content.mojp-sgdigital-jel.com"
    endpoint = "/content-service/api/v1/q/drilldown-tree"

    # Parameters from the captured request
    # drilldownNodeIds=2 appears to be for ice hockey
    params = {
        'drilldownNodeIds': '2',  # This might be the ice hockey ID
        'eventState': 'OPEN_EVENT',
        'lang': 'fr-CA',
        'channel': 'I'
    }

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'en-US,en;q=0.9,fr;q=0.8',
        'Referer': 'https://miseojeuplus.espacejeux.com/',
        'Origin': 'https://miseojeuplus.espacejeux.com'
    }

    url = f"{base_url}{endpoint}"

    print(f"\nTesting endpoint: {url}")
    print(f"Parameters: {params}\n")

    try:
        # Test with SSL verification disabled (same issue as before)
        session = requests.Session()
        session.verify = False

        response = session.get(url, params=params, headers=headers, timeout=30)

        print(f"Status Code: {response.status_code}")
        print(f"Content-Type: {response.headers.get('Content-Type', 'N/A')}")
        print(f"Content-Length: {len(response.text)} bytes\n")

        if response.status_code == 200:
            print("✓ SUCCESS! API is accessible\n")

            # Parse JSON
            data = response.json()

            # Save raw response
            with open('nhl_api_response.json', 'w') as f:
                json.dump(data, f, indent=2)
            print("✓ Raw response saved to: nhl_api_response.json\n")

            # Analyze structure
            print("=" * 80)
            print("RESPONSE STRUCTURE ANALYSIS")
            print("=" * 80)

            print("\nTop-level keys:")
            if isinstance(data, dict):
                for key in data.keys():
                    print(f"  - {key}: {type(data[key]).__name__}")

                # Look for events
                if 'events' in data:
                    events = data['events']
                    print(f"\n✓ Found 'events' key with {len(events) if isinstance(events, list) else 'N/A'} events")

                    if isinstance(events, list) and len(events) > 0:
                        print("\nFirst event structure:")
                        first_event = events[0]
                        for key, value in first_event.items():
                            print(f"  - {key}: {type(value).__name__}")

                # Look for other common structures
                for key in ['data', 'results', 'items', 'matches', 'games']:
                    if key in data:
                        print(f"\n✓ Found '{key}' key")
                        value = data[key]
                        if isinstance(value, list):
                            print(f"  Type: list with {len(value)} items")
                        elif isinstance(value, dict):
                            print(f"  Type: dict with keys: {list(value.keys())[:5]}")

            elif isinstance(data, list):
                print(f"Response is a list with {len(data)} items")
                if len(data) > 0:
                    print(f"\nFirst item type: {type(data[0]).__name__}")
                    if isinstance(data[0], dict):
                        print("First item keys:")
                        for key in data[0].keys():
                            print(f"  - {key}")

            # Try to find NHL-specific data
            print("\n" + "=" * 80)
            print("SEARCHING FOR NHL/ICE HOCKEY DATA")
            print("=" * 80)

            json_str = json.dumps(data).lower()
            keywords = ['nhl', 'hockey', 'event', 'match', 'game', 'odd', 'market', 'team']

            print("\nKeyword occurrences:")
            for keyword in keywords:
                count = json_str.count(keyword)
                if count > 0:
                    print(f"  '{keyword}': {count} times")

            # Try different drilldownNodeIds to find NHL
            print("\n" + "=" * 80)
            print("TESTING DIFFERENT NODE IDs")
            print("=" * 80)

            print("\nTrying different drilldownNodeIds to find NHL...")
            for node_id in range(1, 20):
                test_params = params.copy()
                test_params['drilldownNodeIds'] = str(node_id)

                try:
                    test_response = session.get(url, params=test_params, headers=headers, timeout=10)
                    if test_response.status_code == 200:
                        test_data = test_response.json()
                        json_str = json.dumps(test_data).lower()

                        # Check if this node contains NHL data
                        if 'nhl' in json_str:
                            print(f"  ✓ Node {node_id}: Contains NHL data! ({len(test_response.text)} bytes)")

                            # Save this one too
                            with open(f'nhl_api_node_{node_id}.json', 'w') as f:
                                json.dump(test_data, f, indent=2)
                        elif len(test_response.text) > 100:
                            print(f"  - Node {node_id}: Contains data ({len(test_response.text)} bytes)")
                except:
                    pass

        else:
            print(f"✗ FAILED: Status {response.status_code}")
            print(f"Response: {response.text[:500]}")

    except Exception as e:
        print(f"✗ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    test_drilldown_api()
