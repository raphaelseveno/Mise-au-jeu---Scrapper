# Project Refactoring & Cleanup Prompt

## Objective
Clean up the current project to keep only core functionality and refactor the codebase to support scraping multiple sports (not just hockey) from the Espacejeux platform.

---

## Current State Analysis

### Working Components
- ✅ **nhl_scraper.py** - Core scraper class with async HTTP handling
- ✅ **scrape_hockey_odds.py** - Hockey-specific implementation that successfully fetches and displays odds
- ✅ **compare_hockey_odds.py** - Comparison tool for tracking odds changes
- ✅ **config.json** - Configuration file (needs updating)
- ✅ **utils.py** - Utility functions (needs review)

### Files to Remove (Discovery/Testing artifacts)
- ❌ All `*.md` files except README.md (consolidate documentation)
- ❌ `discover_*.py` - Discovery scripts no longer needed
- ❌ `capture_nhl_api.py` - Testing artifact
- ❌ `extract_js_endpoints.py` - No longer needed
- ❌ `find_events_api.py` - Discovery tool
- ❌ `test_*.py` - Old test files
- ❌ `view_nhl_events.py` - Temporary viewing tool
- ❌ All `nhl_*.json` files (API response dumps)
- ❌ `endpoints-extractor/` directory - Discovery tools
- ❌ `main.py` - Appears to be old/unused
- ❌ `scraper.py` - Old scraper implementation
- ❌ `poller.py` - Old polling implementation

### Files to Keep & Refactor
- ✅ **nhl_scraper.py** → Refactor to **espacejeux_scraper.py** (generic)
- ✅ **scrape_hockey_odds.py** → Refactor to **scrape_sports.py** (multi-sport support)
- ✅ **compare_hockey_odds.py** → Refactor to **compare_odds.py** (generic)
- ✅ **config.json** - Update with discovered endpoints
- ✅ **utils.py** - Review and keep only necessary utilities
- ✅ **requirements.txt** - Update dependencies

---

## Refactoring Plan

### 1. Core Architecture

Create a modular structure:

```
espacejeux-scraper/
├── config/
│   ├── config.json                 # Main configuration
│   └── sports_config.json          # Sport-specific node IDs and parameters
├── core/
│   ├── __init__.py
│   ├── scraper.py                  # Base scraper class (refactored from nhl_scraper.py)
│   ├── parser.py                   # Event/odds parsing logic
│   └── comparator.py               # Odds comparison (refactored from compare_hockey_odds.py)
├── sports/
│   ├── __init__.py
│   ├── base_sport.py               # Base sport class with common methods
│   ├── hockey.py                   # Hockey-specific implementation
│   ├── soccer.py                   # Soccer implementation (template)
│   ├── basketball.py               # Basketball implementation (template)
│   └── [other_sports].py           # Expandable
├── utils/
│   ├── __init__.py
│   ├── helpers.py                  # General utilities
│   └── backup.py                   # Backup management
├── data/                           # Data storage
│   ├── backups/                    # Timestamped backups
│   ├── current/                    # Current data
│   └── comparisons/                # Comparison reports
├── logs/                           # Log files
├── scrape_sports.py                # Main CLI entry point
├── compare_odds.py                 # Comparison CLI tool
├── requirements.txt                # Dependencies
└── README.md                       # Consolidated documentation
```

### 2. Sport Configuration Structure

Create `config/sports_config.json`:

```json
{
  "sports": {
    "hockey": {
      "name": "Ice Hockey",
      "node_id": "8",
      "enabled": true,
      "display_name": "Hockey",
      "competitions": {
        "nhl": "574",
        "ahl": "XXX"
      }
    },
    "soccer": {
      "name": "Soccer",
      "node_id": "1",
      "enabled": false,
      "display_name": "Soccer",
      "competitions": {}
    },
    "basketball": {
      "name": "Basketball",
      "node_id": "7",
      "enabled": false,
      "display_name": "Basketball",
      "competitions": {}
    }
  },
  "api": {
    "base_url": "https://content.mojp-sgdigital-jel.com",
    "endpoints": {
      "time_band_events": "/content-service/api/v1/q/time-band-event-list",
      "drilldown_tree": "/content-service/api/v1/q/drilldown-tree"
    }
  },
  "request_params": {
    "maxMarkets": "10",
    "marketSortsIncluded": "--,CS,DC,DN,HH,HL,MH,MR,WH",
    "marketGroupTypesIncluded": "CUSTOM_GROUP,MATCH_WINNER_POINT_HANDICAP,MONEYLINE,ROLLING_SPREAD,ROLLING_TOTAL,STATIC_SPREAD,STATIC_TOTAL",
    "allowedEventSorts": "MTCH",
    "includeChildMarkets": "true",
    "prioritisePrimaryMarkets": "true",
    "includeCommentary": "true",
    "includeMedia": "true",
    "maxTotalItems": "60",
    "maxEventsPerCompetition": "7",
    "maxCompetitionsPerSportPerBand": "3",
    "maxEventsForNextToGo": "5",
    "startTimeOffsetForNextToGo": "600",
    "lang": "en-CA",
    "channel": "M"
  }
}
```

### 3. Generic Scraper Class

Refactor `nhl_scraper.py` to `core/scraper.py`:

**Key Changes:**
- Remove NHL-specific naming and hardcoding
- Accept `sport_node_id` as parameter
- Make methods generic for any sport
- Add method to fetch events by sport node ID
- Keep the working HTTP session management

**Example structure:**
```python
class EspacejeuxScraper:
    def __init__(self, sport_config: dict):
        self.sport_config = sport_config
        self.node_id = sport_config['node_id']
        # ... rest of initialization

    async def fetch_events(self, sport_node_id: str = None):
        """Fetch events for any sport by node ID"""
        node_id = sport_node_id or self.node_id
        # Use the working endpoint with configurable node ID

    async def fetch_sport_tree(self):
        """Fetch navigation tree for sport discovery"""
        # Keep the drilldown-tree logic
```

### 4. Display/Parser Module

Create `core/parser.py` to extract display logic from `scrape_hockey_odds.py`:

**Responsibilities:**
- Parse events from API response
- Parse markets and odds
- Format output for display
- Generic enough to work with any sport

**Key classes:**
```python
class EventParser:
    """Parse events from API responses"""

class OddsDisplay:
    """Display odds in structured format"""

class EventFormatter:
    """Format events for various outputs (console, JSON, CSV)"""
```

### 5. CLI Tool Structure

Refactor `scrape_hockey_odds.py` to `scrape_sports.py`:

**Features:**
- Accept command-line arguments for sport selection
- Support multiple output formats
- Auto-backup functionality
- Support for filtering (date ranges, competitions, etc.)

**Usage examples:**
```bash
# Scrape hockey
python scrape_sports.py --sport hockey

# Scrape all enabled sports
python scrape_sports.py --all

# Scrape with backup
python scrape_sports.py --sport hockey --backup

# Compare with previous run
python scrape_sports.py --sport hockey --compare

# List available sports
python scrape_sports.py --list-sports
```

### 6. Comparison Tool

Refactor `compare_hockey_odds.py` to `compare_odds.py`:

**Make it sport-agnostic:**
- Remove hockey-specific references
- Accept sport type as parameter
- Support comparing different time periods
- Generate sport-specific insights

---

## Implementation Steps

### Phase 1: Cleanup (Remove Artifacts)
1. Delete all discovery/testing files
2. Remove old JSON API dumps
3. Archive old documentation into a single file
4. Clean up data directories

### Phase 2: Create New Structure
1. Create directory structure (core/, sports/, config/, utils/)
2. Create __init__.py files for Python packages
3. Create sports_config.json with known sport node IDs
4. Update config.json with working endpoints

### Phase 3: Refactor Core Components
1. Refactor nhl_scraper.py → core/scraper.py
   - Remove NHL hardcoding
   - Make sport-agnostic
   - Keep working HTTP logic
2. Extract display logic → core/parser.py
3. Refactor comparison tool → core/comparator.py
4. Review and clean utils.py → utils/helpers.py

### Phase 4: Create Sport Modules
1. Create sports/base_sport.py (abstract base class)
2. Create sports/hockey.py (move hockey-specific logic)
3. Create sports/soccer.py (template for expansion)
4. Create sports/basketball.py (template for expansion)

### Phase 5: Build CLI Tools
1. Create scrape_sports.py with argparse
2. Update compare_odds.py to be sport-agnostic
3. Add backup management utility
4. Create helper scripts

### Phase 6: Documentation & Testing
1. Consolidate all .md files into comprehensive README.md
2. Test hockey scraping still works
3. Document how to add new sports
4. Create example usage guide

---

## Key Principles

1. **Don't Break What Works**: The current hockey scraper works - preserve its core logic
2. **Make it Generic**: Remove all sport-specific hardcoding from core components
3. **Easy Expansion**: Adding a new sport should be as simple as:
   - Discovering the node ID
   - Adding config to sports_config.json
   - Optionally creating a sport-specific module for custom parsing
4. **Maintain Backwards Compatibility**: Keep ability to run hockey scraping as before
5. **Clean Separation**: Core scraping logic separate from sport-specific parsing

---

## Sport Node Discovery Guide

To add a new sport, you need to find its node ID:

1. **Method 1: Use the drilldown tree endpoint**
   ```python
   # Fetch the sports tree
   async with EspacejeuxScraper() as scraper:
       tree = await scraper.fetch_drilldown_tree()
       # Inspect tree to find sport node IDs
   ```

2. **Method 2: Browser DevTools**
   - Navigate to the sport on Espacejeux
   - Open DevTools → Network tab
   - Filter by "time-band-event-list"
   - Look at the `drilldownTagIds` parameter
   - That's your sport node ID

3. **Method 3: Create discovery utility**
   ```bash
   python scrape_sports.py --discover-sports
   # Lists all available sports and their node IDs
   ```

---

## Success Criteria

After refactoring, you should be able to:

1. ✅ Run the hockey scraper exactly as before: `python scrape_sports.py --sport hockey`
2. ✅ Add a new sport by just updating sports_config.json
3. ✅ Compare odds across any sport
4. ✅ Have clean, organized codebase with no testing artifacts
5. ✅ Easy to understand project structure
6. ✅ Automatic backups to prevent data loss
7. ✅ Single comprehensive README.md

---

## Notes

- Keep SSL warnings suppression for this specific site
- Maintain the working headers and request configuration
- Preserve the async/await pattern that works
- The API endpoint and parameters are proven to work - don't change them
- Focus on organization and extensibility, not rewriting working code

---

## Questions to Address During Refactoring

1. Are there any utilities in utils.py actually being used?
2. What's in main.py, scraper.py, poller.py - are they needed?
3. Can we auto-discover sports from the API?
4. Should we add data validation/cleaning?
5. Do we need a database or is JSON file storage sufficient?

---

## Final Project Structure Preview

After refactoring:
```
espacejeux-scraper/
├── config/
│   ├── config.json
│   └── sports_config.json
├── core/
│   ├── scraper.py              # Generic scraper (from nhl_scraper.py)
│   ├── parser.py               # Event/odds parsing
│   └── comparator.py           # Comparison logic
├── sports/
│   ├── base_sport.py
│   ├── hockey.py               # ✅ Working
│   ├── soccer.py               # 🔜 Ready to implement
│   └── basketball.py           # 🔜 Ready to implement
├── utils/
│   ├── helpers.py
│   └── backup.py
├── data/
│   ├── backups/
│   └── current/
├── logs/
├── scrape_sports.py            # Main CLI (was scrape_hockey_odds.py)
├── compare_odds.py             # Comparison CLI (was compare_hockey_odds.py)
├── requirements.txt
└── README.md                   # Single comprehensive doc
```

Clean, organized, extensible! 🎯
