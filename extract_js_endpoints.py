#!/usr/bin/env python3
"""
Extract API endpoints from JavaScript files on the NHL page.
"""

import requests
import re
from urllib.parse import urljoin, urlparse
import warnings

warnings.filterwarnings('ignore', message='Unverified HTTPS request')


def extract_endpoints_from_js():
    """Download and analyze JS files for API endpoints."""

    print("=" * 80)
    print("EXTRACTING ENDPOINTS FROM JAVASCRIPT")
    print("=" * 80)

    url = "https://miseojeuplus.espacejeux.com/sports/ice-hockey/nhl"

    session = requests.Session()
    session.verify = False

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    # Fetch main page
    print(f"\nFetching: {url}")
    try:
        response = session.get(url, headers=headers, timeout=30)
        html = response.text
        print(f"✓ Fetched {len(html)} bytes")
    except Exception as e:
        print(f"✗ Error: {e}")
        return

    # Find all JS files
    js_pattern = r'<script[^>]+src=["\']([^"\']+\.js[^"\']*)["\']'
    js_files = re.findall(js_pattern, html)

    print(f"\n✓ Found {len(js_files)} JavaScript files")

    all_endpoints = set()

    # Analyze each JS file
    for i, js_file in enumerate(js_files[:10], 1):  # Limit to first 10
        if not js_file.startswith('http'):
            js_url = urljoin(url, js_file)
        else:
            js_url = js_file

        # Skip external domains we don't care about
        if 'googleapis' in js_url or 'google' in js_url:
            continue

        print(f"\n[{i}] Analyzing: {js_url[:80]}...")

        try:
            js_response = session.get(js_url, headers=headers, timeout=15)
            js_content = js_response.text

            # Pattern 1: API endpoint strings
            patterns = [
                r'["\']/(api/[^"\']+)["\']',
                r'["\']/(content-service/[^"\']+)["\']',
                r'["\']/(sportsbook/[^"\']+)["\']',
                r'["\']/(v\d+/[^"\']+)["\']',
                r'endpoint["\s]*[:=]["\s]*["\']([^"\']+)["\']',
                r'path["\s]*[:=]["\s]*["\']([^"\']+)["\']',
                r'url["\s]*[:=]["\s]*["\']([^"\']+api[^"\']+)["\']',
            ]

            for pattern in patterns:
                matches = re.findall(pattern, js_content, re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        match = match[0]
                    if match and len(match) > 5:  # Filter out tiny matches
                        all_endpoints.add(match)

            # Pattern 2: Look for specific keywords in context
            # Find lines with "event" or "drilldown" or "grouped"
            lines = js_content.split(';')
            for line in lines:
                if any(keyword in line.lower() for keyword in
                       ['event', 'drilldown', 'grouped', 'filtered', 'hierarchy']):
                    # Extract strings from this line
                    strings = re.findall(r'["\']([^"\']{10,100})["\']', line)
                    for s in strings:
                        if '/' in s and any(k in s.lower() for k in ['event', 'api', 'query']):
                            all_endpoints.add(s)

            print(f"  Found {len(all_endpoints)} endpoints so far...")

        except Exception as e:
            print(f"  Warning: Could not fetch - {e}")
            continue

    # Filter and categorize
    print("\n" + "=" * 80)
    print("DISCOVERED ENDPOINTS")
    print("=" * 80)

    categorized = {
        'api_endpoints': [],
        'event_related': [],
        'query_endpoints': [],
        'other': []
    }

    for endpoint in all_endpoints:
        if '/api/' in endpoint or '/content-service/' in endpoint:
            categorized['api_endpoints'].append(endpoint)
            if 'event' in endpoint.lower():
                categorized['event_related'].append(endpoint)
        elif '/q/' in endpoint:
            categorized['query_endpoints'].append(endpoint)
        else:
            categorized['other'].append(endpoint)

    # Display results
    if categorized['event_related']:
        print("\n🎯 EVENT-RELATED ENDPOINTS (Most Promising!):")
        for ep in sorted(categorized['event_related']):
            print(f"  {ep}")

    if categorized['api_endpoints']:
        print("\n📡 API ENDPOINTS:")
        for ep in sorted(categorized['api_endpoints'])[:20]:
            print(f"  {ep}")

    if categorized['query_endpoints']:
        print("\n🔍 QUERY ENDPOINTS:")
        for ep in sorted(categorized['query_endpoints'])[:20]:
            print(f"  {ep}")

    # Save all endpoints
    with open('extracted_endpoints.txt', 'w') as f:
        for endpoint in sorted(all_endpoints):
            f.write(f"{endpoint}\n")

    print(f"\n✓ All {len(all_endpoints)} endpoints saved to: extracted_endpoints.txt")

    # Generate test URLs
    print("\n" + "=" * 80)
    print("SUGGESTED TEST URLS")
    print("=" * 80)

    base = "https://content.mojp-sgdigital-jel.com"
    test_params = "?drilldownTagIds=574&lang=fr-CA&channel=I&eventState=OPEN_EVENT"

    print("\nTry these URLs in your browser:\n")
    for endpoint in categorized['event_related'][:5]:
        if endpoint.startswith('/'):
            print(f"{base}{endpoint}{test_params}")

    for endpoint in categorized['query_endpoints'][:5]:
        if endpoint.startswith('/') and 'event' in endpoint.lower():
            print(f"{base}{endpoint}{test_params}")


if __name__ == '__main__':
    extract_endpoints_from_js()
