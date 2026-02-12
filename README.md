# Espacejeux Multi-Sport Odds Scraper

A comprehensive, modular Python scraper for extracting sports betting odds and events from the Espacejeux platform. Supports multiple sports with a clean, extensible architecture.

## 🏆 Supported Sports

- ✅ **Hockey** - NHL, AHL, and international hockey
- ✅ **Soccer** - MLS and international soccer leagues
- ✅ **Basketball** - NBA, WNBA, and international basketball
- ✅ **Baseball** - MLB and international baseball
- ⚪ **Football** - NFL, NCAA (configured, ready to use)
- ⚪ **Tennis** - ATP, WTA, Grand Slam (disabled by default)
- ⚪ **MMA** - UFC and other promotions (disabled by default)
- ⚪ **Golf** - PGA Tour, LIV Golf (disabled by default)

## 📋 Features

- **Multi-Sport Support**: Scrape any configured sport with a single command
- **Automatic Backups**: Timestamped backups with configurable retention
- **Data Comparison**: Track odds changes between scraping runs
- **Sport Discovery**: Utility to discover new sports from the API
- **Modular Architecture**: Easy to extend with new sports
- **Clean Output**: JSON, text reports, and formatted console display
- **Batch Processing**: Scrape all enabled sports at once

## 🚀 Quick Start

### Installation

```bash
# Clone or navigate to the project directory
cd "Scrapper V2"

# Install dependencies
pip install -r requirements.txt
```

### Basic Usage

```bash
# Scrape hockey odds
python3 scrape_sports.py --sport hockey

# Scrape soccer with backup
python3 scrape_sports.py --sport soccer --backup

# Scrape all enabled sports
python3 scrape_sports.py --all

# List available sports
python3 scrape_sports.py --list-sports

# Quiet mode (minimal output)
python3 scrape_sports.py --sport basketball --quiet --backup
```

### Compare Odds

```bash
# Compare two hockey scraping runs
python3 compare_odds.py data/hockey/backups/hockey_OLD.json data/hockey/current/hockey.json

# Works with any sport
python3 compare_odds.py soccer_old.json soccer_new.json
```

### Discover New Sports

```bash
# Find available sports from the API
python3 discover_sports.py
```

## 📁 Project Structure

```
espacejeux-scraper/
├── config/
│   └── sports_config.json          # Sport configurations and API settings
├── core/
│   ├── scraper.py                  # Generic scraper for all sports
│   ├── parser.py                   # Event/market/odds parsing
│   ├── display.py                  # Formatted output
│   └── comparator.py               # Odds comparison logic
├── sports/
│   ├── base_sport.py               # Abstract base class
│   ├── hockey.py                   # Hockey-specific module
│   ├── soccer.py                   # Soccer-specific module
│   ├── basketball.py               # Basketball-specific module
│   └── baseball.py                 # Baseball-specific module
├── utils/
│   ├── helpers.py                  # Utility functions
│   └── backup.py                   # Backup management
├── data/                           # Data storage
│   ├── hockey/
│   │   ├── current/                # Latest scrape
│   │   └── backups/                # Timestamped backups
│   ├── soccer/
│   ├── basketball/
│   └── baseball/
├── scrape_sports.py                # Main CLI tool
├── compare_odds.py                 # Comparison CLI
├── discover_sports.py              # Discovery utility
└── requirements.txt                # Python dependencies
```

## 🔧 Configuration

### Enable/Disable Sports

Edit `config/sports_config.json`:

```json
{
  "sports": {
    "tennis": {
      "enabled": true,  // Change to true to enable
      "node_id": "12",
      ...
    }
  }
}
```

### Add a New Sport

1. **Discover the node ID**:
   ```bash
   python3 discover_sports.py
   ```

2. **Add to config** (`config/sports_config.json`):
   ```json
   {
     "sports": {
       "your_sport": {
         "name": "Your Sport",
         "node_id": "NODE_ID_HERE",
         "enabled": true,
         "display_name": "Your Sport",
         "description": "Description here",
         "competitions": {}
       }
     }
   }
   ```

3. **Create sport module** (`sports/your_sport.py`):
   ```python
   from sports.base_sport import BaseSport

   class YourSport(BaseSport):
       @property
       def sport_key(self) -> str:
           return 'your_sport'
   ```

4. **Add to scraper** (`scrape_sports.py`):
   ```python
   from sports.your_sport import YourSport

   SPORTS = {
       ...
       'your_sport': YourSport
   }
   ```

## 📊 Output Format

### JSON Structure

```json
{
  "generated_at": "2026-02-11T19:27:01.123456",
  "sport": "Hockey",
  "total_events": 27,
  "events_by_band": {
    "TOMORROW": [...],
    "UNALLOCATED": [...]
  },
  "all_events": [...],
  "summary": {
    "total_events": 27,
    "live_events": 0,
    "upcoming_events": 27,
    "total_markets": 189,
    "avg_markets_per_event": 7.0
  }
}
```

### Event Structure

```json
{
  "id": "1098397",
  "name": "France at Switzerland",
  "start_time": "2026-02-12 11:10",
  "day_of_week": "Thursday",
  "status": "ACTIVE",
  "live": false,
  "competition": "International Hockey",
  "markets": [
    {
      "name": "Winner 2 Way",
      "type": "-",
      "status": "ACTIVE",
      "selections": [
        {
          "name": "Switzerland",
          "decimal": 1.04,
          "american": "-2499",
          "status": "ACTIVE"
        }
      ]
    }
  ],
  "market_count": 9,
  "cashout_available": true
}
```

## 🛠️ Command Line Options

### scrape_sports.py

```
--sport SPORT           Sport to scrape (hockey, soccer, basketball, baseball)
--all                   Scrape all enabled sports
--list-sports           List all available sports
--backup                Create timestamped backup
--report                Generate text report file
--quiet                 Minimal output (no event display)
--max-backups N         Max backups to keep per sport (default: 100)
--log-level LEVEL       Logging level (DEBUG, INFO, WARNING, ERROR)
```

### compare_odds.py

```
python3 compare_odds.py <old_file.json> <new_file.json>
```

Output shows:
- New events added
- Events removed (finished games)
- Market structure changes
- Odds changes with percentage differences

## 📦 Data Files

### Current Data
- `data/{sport}/current/{sport}.json` - Latest scrape

### Backups
- `data/{sport}/backups/{sport}_YYYYMMDD_HHMMSS.json` - Timestamped backups
- Automatically managed with configurable retention

### Reports
- `data/{sport}/current/{sport}_report.txt` - Text format report (with --report flag)

## 🔍 Troubleshooting

### No events returned

```bash
# Check if sport is enabled
python3 scrape_sports.py --list-sports

# Enable in config/sports_config.json
"enabled": true
```

### Import errors

```bash
# Ensure you're in the project root directory
cd "Scrapper V2"

# Check Python path
python3 scrape_sports.py --sport hockey
```

### SSL warnings

SSL warnings for the Espacejeux domain are suppressed by design (self-signed certificate).

## 🧪 Testing

```bash
# Test each sport individually
python3 scrape_sports.py --sport hockey --quiet
python3 scrape_sports.py --sport soccer --quiet
python3 scrape_sports.py --sport basketball --quiet

# Test with backup and report
python3 scrape_sports.py --sport hockey --backup --report

# Test comparison
python3 scrape_sports.py --sport hockey --backup
# Wait a few minutes
python3 scrape_sports.py --sport hockey --backup
python3 compare_odds.py data/hockey/backups/hockey_*.json
```

## 📝 Development

### Architecture

The project follows a modular architecture:

1. **Core Layer**: Sport-agnostic scraping, parsing, and display logic
2. **Sport Layer**: Sport-specific implementations (minimal, inherits from base)
3. **Utils Layer**: Backup management, helpers, utilities
4. **CLI Layer**: User-facing command-line tools

### Adding Features

- **New market types**: Extend `core/parser.py`
- **Custom display**: Modify `core/display.py`
- **Sport-specific logic**: Add methods to sport classes in `sports/`
- **New CLI options**: Update `scrape_sports.py`

## 📄 License

This project is for educational and personal use. Respect Espacejeux's terms of service and rate limits.

## 🤝 Contributing

This is a personal project, but suggestions for improvements are welcome:

1. Discover new sports using `discover_sports.py`
2. Add configuration to `config/sports_config.json`
3. Create sport module in `sports/`
4. Test thoroughly
5. Document your changes

## ✨ Version History

### v2.0.0 (2026-02-11)
- **Complete refactoring** from single-sport to multi-sport architecture
- **Modular design** with core, sports, and utils layers
- **8 sports configured** (4 enabled by default)
- **Automatic backups** with retention management
- **Comparison tool** for tracking odds changes
- **Discovery utility** for finding new sports
- **Clean CLI** with intuitive commands

### v1.0.0 (Initial)
- Basic hockey scraper (NHL only)
- Single-file implementation
- Manual backup management

## 📞 Support

For issues or questions:
1. Check this README thoroughly
2. Review `config/sports_config.json` for configuration
3. Use `--log-level DEBUG` for detailed output
4. Check git history for working examples

---

**Made with ⚡ for sports betting enthusiasts**
