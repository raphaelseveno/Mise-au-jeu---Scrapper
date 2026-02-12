#!/usr/bin/env python3
"""
Sport Discovery Utility - Discover available sports from Espacejeux API.
"""

import asyncio
import json
from core.scraper import EspacejeuxScraper


async def discover_sports():
    """Discover all available sports from the API."""
    print("=" * 80)
    print("SPORT DISCOVERY UTILITY")
    print("=" * 80)
    print("\nFetching sports navigation tree...\n")

    # Use a minimal config to fetch the tree
    sport_config = {
        'name': 'Discovery',
        'node_id': '2',  # Sports root
        'display_name': 'Discovery'
    }

    api_config = {
        'base_url': 'https://content.mojp-sgdigital-jel.com',
        'endpoints': {
            'time_band_events': '/content-service/api/v1/q/time-band-event-list',
            'drilldown_tree': '/content-service/api/v1/q/drilldown-tree'
        },
        'headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9,fr;q=0.8',
            'Referer': 'https://miseojeuplus.espacejeux.com/',
            'Origin': 'https://miseojeuplus.espacejeux.com'
        },
        'request_params': {}
    }

    async with EspacejeuxScraper(sport_config, api_config) as scraper:
        tree = await scraper.fetch_drilldown_tree()

        if not tree:
            print("❌ Failed to fetch drilldown tree")
            return

        print("✅ Tree fetched successfully\n")

        # Navigate tree to find sports
        sports = {}

        def find_sports(node, path=""):
            """Recursively find all sports nodes."""
            if isinstance(node, dict):
                node_id = node.get('drilldownTagId') or node.get('id')
                name = node.get('name')
                node_type = node.get('refRecordType')

                if node_id and name:
                    sports[str(node_id)] = {
                        'id': str(node_id),
                        'name': name,
                        'type': node_type,
                        'path': path + "/" + name if path else name
                    }

                if 'drilldownNodes' in node and node['drilldownNodes']:
                    for child in node['drilldownNodes']:
                        find_sports(child, path + "/" + name if path else name)
            elif isinstance(node, list):
                for item in node:
                    find_sports(item, path)

        # Start from drilldownNodes
        if 'data' in tree and 'drilldownNodes' in tree['data']:
            find_sports(tree['data']['drilldownNodes'])

        print("=" * 80)
        print(f"DISCOVERED {len(sports)} NODES")
        print("=" * 80)

        # Identify main sports
        sport_keywords = {
            'Hockey': ['hockey', 'nhl'],
            'Soccer': ['soccer', 'football'],
            'Basketball': ['basketball', 'nba'],
            'Baseball': ['baseball', 'mlb'],
            'Football': ['american football', 'nfl'],
            'Tennis': ['tennis'],
            'Golf': ['golf'],
            'MMA': ['mma'],
            'Boxing': ['box']
        }

        print("\n🏆 MAIN SPORTS:\n")
        for sport_key, keywords in sport_keywords.items():
            for node_id, info in sports.items():
                name_lower = info['name'].lower()
                path_parts = info['path'].split('/')
                # Only show top-level sports (2-3 levels deep)
                if any(kw in name_lower for kw in keywords) and len(path_parts) <= 2:
                    print(f"  {sport_key.upper()}")
                    print(f"    ID: {node_id}")
                    print(f"    Name: {info['name']}")
                    print(f"    Path: {info['path']}")
                    print()
                    break

        # Save full results
        output_file = 'sports_discovery_results.json'
        with open(output_file, 'w') as f:
            json.dump({
                'total_nodes': len(sports),
                'all_nodes': sports
            }, f, indent=2)

        print("=" * 80)
        print(f"💾 Full results saved to: {output_file}")
        print("=" * 80)


if __name__ == '__main__':
    asyncio.run(discover_sports())
