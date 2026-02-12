#!/usr/bin/env python3
"""
Discover NHL-specific API endpoints from the page.
"""

import requests
import json
import re
from urllib.parse import urljoin
import warnings

# Suppress SSL warnings
warnings.filterwarnings('ignore', message='Unverified HTTPS request')


def discover_nhl_endpoints():
    """Discover API endpoints used by the NHL page."""

    url = "https://miseojeuplus.espacejeux.com/sports/ice-hockey/nhl"

    print("=" * 80)
    print("NHL API ENDPOINT DISCOVERY")
    print("=" * 80)
    print(f"\nAnalyzing: {url}\n")

    # Create session with SSL disabled
    session = requests.Session()
    session.verify = False

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
    }

    try:
        # Fetch the page
        print("Fetching NHL page...")
        response = session.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        print(f"✓ Status: {response.status_code}")
        print(f"✓ Content length: {len(response.text)} characters\n")

        html = response.text

        # Find all script tags with src
        print("Looking for JavaScript files...")
        js_pattern = r'<script[^>]+src=["\']([^"\']+\.js[^"\']*)["\']'
        js_files = re.findall(js_pattern, html)

        print(f"✓ Found {len(js_files)} JavaScript files\n")

        # Look for specific JS file that might contain endpoints
        app_js = None
        for js_file in js_files:
            if 'app' in js_file.lower() or 'main' in js_file.lower() or 'chunk' in js_file.lower():
                if not js_file.startswith('http'):
                    js_file = urljoin(url, js_file)
                print(f"Found main JS file: {js_file}")

                # Fetch and analyze the main JS file
                print("Analyzing main JavaScript file...")
                try:
                    js_response = session.get(js_file, headers=headers, timeout=30)
                    js_content = js_response.text

                    # Find API endpoints
                    api_patterns = [
                        r'["\']/(api/[^"\']+)',
                        r'["\']/(sportsbook/[^"\']+)',
                        r'["\']/(feed/[^"\']+)',
                        r'baseURL["\']?\s*[:=]\s*["\']([^"\']+)',
                        r'apiUrl["\']?\s*[:=]\s*["\']([^"\']+)',
                        r'endpoint["\']?\s*[:=]\s*["\']([^"\']+)',
                    ]

                    all_endpoints = set()
                    for pattern in api_patterns:
                        matches = re.findall(pattern, js_content, re.IGNORECASE)
                        for match in matches:
                            if isinstance(match, tuple):
                                match = match[0] if match[0] else match[1] if len(match) > 1 else ''
                            if match:
                                all_endpoints.add(match)

                    if all_endpoints:
                        print(f"\n✓ Found {len(all_endpoints)} potential API endpoints:\n")
                        for endpoint in sorted(all_endpoints):
                            print(f"  {endpoint}")

                    # Look for specific patterns that might indicate sports/NHL data
                    nhl_patterns = [
                        r'(ice[-_]?hockey)',
                        r'(nhl)',
                        r'(event)',
                        r'(match)',
                        r'(odds)',
                        r'(market)',
                    ]

                    print("\n\nSearching for NHL/sports-related patterns in JS...")
                    for pattern in nhl_patterns:
                        matches = re.findall(f'{pattern}[^,;\\)\\]}}]*', js_content, re.IGNORECASE)
                        if matches:
                            print(f"\nPattern '{pattern}' found {len(matches)} times")
                            # Show first few unique matches
                            unique_matches = list(set(matches))[:5]
                            for match in unique_matches:
                                if len(match) < 200:  # Only show reasonable length
                                    print(f"  {match[:100]}")

                    break

                except Exception as e:
                    print(f"  Warning: Could not analyze JS file - {e}")
                    continue

        # Also check for inline scripts
        print("\n\nChecking for inline configuration...")
        inline_script_pattern = r'<script[^>]*>(.*?)</script>'
        inline_scripts = re.findall(inline_script_pattern, html, re.DOTALL)

        config_vars = []
        for script in inline_scripts[:10]:  # Check first 10 scripts
            # Look for variable assignments that might contain URLs
            var_patterns = [
                r'var\s+(\w*[Uu]rl\w*)\s*=\s*["\']([^"\']+)',
                r'var\s+(\w*[Aa]pi\w*)\s*=\s*["\']([^"\']+)',
                r'(\w*[Bb]ase\w*)\s*[:=]\s*["\']([^"\']+)',
            ]

            for pattern in var_patterns:
                matches = re.findall(pattern, script)
                for var_name, value in matches:
                    if 'http' in value or '/' in value:
                        config_vars.append((var_name, value))

        if config_vars:
            print("\n✓ Found configuration variables:")
            for var_name, value in config_vars:
                print(f"  {var_name} = {value}")

        print("\n" + "=" * 80)
        print("ANALYSIS COMPLETE")
        print("=" * 80)
        print("\nNext steps:")
        print("1. Open browser DevTools Network tab")
        print("2. Visit: " + url)
        print("3. Look for XHR/Fetch requests to API endpoints")
        print("4. Common patterns to look for:")
        print("   - /api/sportsbook/...")
        print("   - /api/events/...")
        print("   - /feed/...")
        print("   - Requests with 'ice-hockey' or 'nhl' in the path")

    except Exception as e:
        print(f"✗ Error: {e}")
        return None


if __name__ == '__main__':
    discover_nhl_endpoints()
