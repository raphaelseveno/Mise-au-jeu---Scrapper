#!/usr/bin/env python3
"""
Manual API endpoint discovery by fetching and analyzing the page source.
Works around SSL issues by using requests with SSL verification disabled.
"""

import requests
import json
import re
from urllib.parse import urlparse, urljoin
from typing import Set, Dict, List
import warnings

# Suppress SSL warnings
warnings.filterwarnings('ignore', message='Unverified HTTPS request')


def discover_endpoints_from_source(url: str) -> Dict[str, List[str]]:
    """
    Discover API endpoints by analyzing page source and JavaScript files.

    Args:
        url: Target URL

    Returns:
        Dictionary of discovered endpoints
    """
    print(f"Fetching {url}...")

    # Custom session with SSL disabled (for this specific site)
    session = requests.Session()
    session.verify = False

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
    }

    try:
        response = session.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        print(f"✓ Status: {response.status_code}")
        print(f"✓ Content length: {len(response.text)} characters")
    except Exception as e:
        print(f"✗ Error fetching page: {e}")
        return {}

    html = response.text

    # Find all potential API endpoints
    endpoints = {
        'api_urls': set(),
        'js_files': set(),
        'config_objects': []
    }

    # Pattern 1: Direct API URLs in HTML/JS
    api_patterns = [
        r'https?://[^"\'\s]+/api/[^"\'\s]+',
        r'["\']/(api/[^"\'\s]+)',
        r'["\']/(v\d+/[^"\'\s]+)',
        r'endpoint["\']?\s*[:=]\s*["\']([^"\']+)',
        r'url["\']?\s*[:=]\s*["\']([^"\']+/api[^"\']+)',
    ]

    for pattern in api_patterns:
        matches = re.findall(pattern, html, re.IGNORECASE)
        for match in matches:
            if isinstance(match, tuple):
                match = match[0] if match[0] else match[1] if len(match) > 1 else ''
            if match:
                endpoints['api_urls'].add(match)

    # Pattern 2: JavaScript files (they often contain API endpoints)
    js_pattern = r'<script[^>]+src=["\']([^"\']+\.js[^"\']*)["\']'
    js_files = re.findall(js_pattern, html)

    for js_file in js_files:
        if not js_file.startswith('http'):
            js_file = urljoin(url, js_file)
        endpoints['js_files'].add(js_file)

    print(f"\n✓ Found {len(endpoints['api_urls'])} potential API URLs in HTML")
    print(f"✓ Found {len(endpoints['js_files'])} JavaScript files")

    # Analyze first few JS files
    print("\nAnalyzing JavaScript files...")
    analyzed = 0
    for js_url in list(endpoints['js_files'])[:5]:  # Limit to first 5
        try:
            print(f"  Fetching: {js_url[:80]}...")
            js_response = session.get(js_url, headers=headers, timeout=15)
            js_content = js_response.text

            # Find API endpoints in JS
            for pattern in api_patterns:
                matches = re.findall(pattern, js_content, re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        match = match[0] if match[0] else match[1] if len(match) > 1 else ''
                    if match and '/api/' in match.lower():
                        endpoints['api_urls'].add(match)

            analyzed += 1
        except Exception as e:
            print(f"    Warning: Could not fetch JS file - {e}")
            continue

    print(f"✓ Analyzed {analyzed} JavaScript files")
    print(f"✓ Total API endpoints found: {len(endpoints['api_urls'])}")

    return endpoints


def categorize_and_display(endpoints: Dict[str, Set]):
    """Categorize and display discovered endpoints."""
    print("\n" + "=" * 80)
    print("DISCOVERED API ENDPOINTS")
    print("=" * 80)

    api_urls = endpoints.get('api_urls', set())

    if not api_urls:
        print("\n⚠ No API endpoints found in the page source.")
        print("\nThis could mean:")
        print("  1. The site loads data dynamically after page load")
        print("  2. APIs are obfuscated or webpack-bundled")
        print("  3. Different technology stack (GraphQL, WebSocket)")
        print("\nRecommendation: Use browser DevTools manually (see DISCOVERY.md)")
        return None

    categorized = {
        'live': [],
        'prematch': [],
        'events': [],
        'odds': [],
        'sports': [],
        'other': []
    }

    for url in api_urls:
        url_lower = url.lower()

        if 'live' in url_lower or 'inplay' in url_lower:
            categorized['live'].append(url)
        elif 'prematch' in url_lower or 'upcoming' in url_lower:
            categorized['prematch'].append(url)
        elif 'odd' in url_lower or 'market' in url_lower:
            categorized['odds'].append(url)
        elif 'sport' in url_lower and not 'event' in url_lower:
            categorized['sports'].append(url)
        elif 'event' in url_lower or 'match' in url_lower or 'game' in url_lower:
            categorized['events'].append(url)
        else:
            categorized['other'].append(url)

    # Display categorized
    for category, urls in categorized.items():
        if urls:
            print(f"\n{category.upper()}:")
            for url in sorted(set(urls))[:10]:  # Show max 10 per category
                print(f"  {url}")

    # Generate recommendations
    recommendations = generate_recommendations(categorized)

    print("\n" + "=" * 80)
    print("RECOMMENDED CONFIG.JSON ENDPOINTS")
    print("=" * 80)
    print("\n" + json.dumps(recommendations, indent=2))

    return recommendations


def generate_recommendations(categorized: Dict[str, List[str]]) -> Dict[str, str]:
    """Generate endpoint recommendations for config.json."""
    recommendations = {}

    # Helper to extract path from URL
    def extract_path(url):
        if url.startswith('http'):
            return urlparse(url).path
        return url if url.startswith('/') else '/' + url

    # Live events
    if categorized['live']:
        path = extract_path(categorized['live'][0])
        # Remove specific IDs
        path = re.sub(r'/\d+', '/{event_id}', path)
        recommendations['live_events'] = path

    # Prematch events
    if categorized['prematch']:
        path = extract_path(categorized['prematch'][0])
        path = re.sub(r'/\d+', '/{event_id}', path)
        recommendations['prematch_events'] = path
    elif categorized['events']:
        path = extract_path(categorized['events'][0])
        path = re.sub(r'/\d+', '/{event_id}', path)
        recommendations['prematch_events'] = path

    # Event details
    if categorized['events']:
        path = extract_path(categorized['events'][0])
        path = re.sub(r'/\d+', '/{event_id}', path)
        recommendations['event_details'] = path

    # Odds
    if categorized['odds']:
        path = extract_path(categorized['odds'][0])
        path = re.sub(r'/\d+', '/{event_id}', path)
        recommendations['odds_by_event'] = path

    # Sports
    if categorized['sports']:
        path = extract_path(categorized['sports'][0])
        recommendations['sports_list'] = path

    # Fill in placeholders for missing
    defaults = {
        'live_events': '/api/PLACEHOLDER/live/events',
        'prematch_events': '/api/PLACEHOLDER/events',
        'event_details': '/api/PLACEHOLDER/event/{event_id}',
        'odds_by_event': '/api/PLACEHOLDER/odds/{event_id}',
        'sports_list': '/api/PLACEHOLDER/sports'
    }

    for key, default_value in defaults.items():
        if key not in recommendations:
            recommendations[key] = default_value

    return recommendations


def main():
    print("=" * 80)
    print("ESPACEJEUX API ENDPOINT DISCOVERY (Manual Method)")
    print("=" * 80)
    print("\nThis method analyzes the page source and JavaScript files.")
    print("Note: SSL verification is disabled for this specific site.\n")

    url = "https://miseojeuplus.espacejeux.com/sports/en/"

    endpoints = discover_endpoints_from_source(url)

    if endpoints:
        recommendations = categorize_and_display(endpoints)

        # Save report
        if recommendations:
            report = {
                'method': 'manual_source_analysis',
                'url': url,
                'recommendations': recommendations,
                'all_discovered': list(endpoints.get('api_urls', set()))
            }

            with open('endpoint_discovery_manual_report.json', 'w') as f:
                json.dump(report, f, indent=2)

            print(f"\n✓ Report saved to: endpoint_discovery_manual_report.json")

            # Ask about updating config
            print("\n" + "=" * 80)
            print("Would you like to update config.json with these endpoints?")
            print("(This will create a backup of your current config)")
            response = input("Update config.json? (y/N): ")

            if response.lower() == 'y':
                try:
                    with open('config.json', 'r') as f:
                        config = json.load(f)

                    # Backup
                    import datetime
                    backup_name = f"config.json.backup.{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
                    with open(backup_name, 'w') as f:
                        json.dump(config, f, indent=2)
                    print(f"✓ Backup saved: {backup_name}")

                    # Update
                    config['endpoints'].update(recommendations)

                    with open('config.json', 'w') as f:
                        json.dump(config, f, indent=2)
                    print("✓ config.json updated!")

                except Exception as e:
                    print(f"✗ Error updating config: {e}")


if __name__ == '__main__':
    main()
