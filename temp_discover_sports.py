#!/usr/bin/env python3
"""
Temporary script to discover all available sports and their node IDs.
"""

import asyncio
import json
from nhl_scraper import NHLScraper


async def discover_sports():
    """Discover all sports from the drilldown tree."""
    print("=" * 80)
    print("SPORT DISCOVERY TOOL")
    print("=" * 80)
    print("\nFetching sports navigation tree...\n")

    async with NHLScraper() as scraper:
        # Fetch the drilldown tree
        tree = await scraper.fetch_drilldown_tree()

        if not tree:
            print("❌ Failed to fetch drilldown tree")
            return

        print("✅ Tree fetched successfully\n")

        # Navigate to sports section
        if 'data' not in tree or 'drilldownNodes' not in tree['data']:
            print("❌ Unexpected tree structure")
            print(f"Tree keys: {list(tree.keys())}")
            if 'data' in tree:
                print(f"Data keys: {list(tree['data'].keys())}")
            return

        # Find all sports in the tree
        sports = {}

        def find_sports(node, path=""):
            """Recursively find all sports nodes."""
            if isinstance(node, dict):
                # Check if this is a sport node
                node_id = node.get('drilldownTagId') or node.get('id')
                name = node.get('name')
                node_type = node.get('refRecordType')

                if node_id and name:
                    # Store this node
                    sports[str(node_id)] = {
                        'id': str(node_id),
                        'name': name,
                        'type': node_type,
                        'path': path + "/" + name if path else name,
                        'event_count': node.get('openEventCount', 0)
                    }

                # Recurse into drilldownNodes (children)
                if 'drilldownNodes' in node and node['drilldownNodes']:
                    for child in node['drilldownNodes']:
                        find_sports(child, path + "/" + name if path else name)
            elif isinstance(node, list):
                for item in node:
                    find_sports(item, path)

        # Start from drilldownNodes
        find_sports(tree['data']['drilldownNodes'])

        # Display found sports
        print("=" * 80)
        print(f"DISCOVERED {len(sports)} NODES")
        print("=" * 80)

        # Filter likely sports (top level under "Sports" or specific patterns)
        likely_sports = {}
        for node_id, info in sports.items():
            path_parts = info['path'].split('/')
            # Look for nodes that are likely sports
            if len(path_parts) <= 3 or 'sport' in info['name'].lower():
                likely_sports[node_id] = info

        print(f"\n📊 Top-level sport nodes ({len(likely_sports)}):\n")
        for node_id, info in sorted(likely_sports.items(), key=lambda x: x[1]['name']):
            print(f"ID: {node_id:>4} | {info['name']:<40} | Type: {info.get('type', 'N/A')}")
            print(f"       Path: {info['path']}")
            print()

        # Save full results
        with open('sports_discovery_results.json', 'w') as f:
            json.dump({
                'total_nodes': len(sports),
                'likely_sports': likely_sports,
                'all_nodes': sports
            }, f, indent=2)

        print("=" * 80)
        print("💾 Full results saved to: sports_discovery_results.json")
        print("=" * 80)

        # Try to identify specific sports
        print("\n🔍 Identifying specific sports:\n")

        sport_keywords = {
            'hockey': ['hockey', 'nhl', 'ice hockey'],
            'soccer': ['soccer', 'football', 'mls'],
            'basketball': ['basketball', 'nba'],
            'baseball': ['baseball', 'mlb'],
            'american_football': ['american football', 'nfl'],
            'tennis': ['tennis'],
            'golf': ['golf'],
            'boxing': ['boxing', 'mma']
        }

        found_sports = {}
        for sport_key, keywords in sport_keywords.items():
            for node_id, info in sports.items():
                name_lower = info['name'].lower()
                if any(keyword in name_lower for keyword in keywords):
                    if sport_key not in found_sports:
                        found_sports[sport_key] = []
                    found_sports[sport_key].append(info)

        for sport_key, matches in found_sports.items():
            print(f"  {sport_key.upper()}:")
            for match in matches:
                print(f"    ✓ ID {match['id']} - {match['name']} ({match['path']})")

        print()


if __name__ == '__main__':
    asyncio.run(discover_sports())
